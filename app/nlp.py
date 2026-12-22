from functools import lru_cache
from time import perf_counter
import re, unicodedata
from pathlib import Path
from threading import RLock
import numpy as np
import sentencepiece as sp
import ctranslate2 as ct
import onnxruntime as ort
from tokenizers import Tokenizer
from lingua import LanguageDetectorBuilder

LANG = dict(
    fr="Français", en="Anglais", ar="Arabe", de="Allemand", es="Espagnol", it="Italien"
)
LABELS = ["Négatif", "Neutre", "Positif"]
lock = RLock()
files = [
    "mt/model.bin",
    "mt/config.json",
    "mt/shared_vocabulary.json",
    "mt/sentencepiece.bpe.model",
    "sa/tokenizer.json",
    "sa/model_quantized.onnx",
]


def ready():
    return all(Path("artifacts", f).is_file() for f in files)


@lru_cache
def detector():
    return LanguageDetectorBuilder.from_all_languages().with_low_accuracy_mode().build()


def detect(t):
    if sum(c.isalpha() for c in t) < 4:
        raise ValueError("Texte trop court")
    scores = detector().compute_language_confidence_values(t)
    if not scores or not scores[0].value:
        raise ValueError("Langue ambiguë")
    top = scores[0]
    code = top.language.iso_code_639_1.name.lower()
    return dict(
        code=code,
        langue=LANG.get(code, top.language.name),
        confiance=top.value,
        ambigu=top.value - scores[1].value < 0.2 or len(t) < 15,
        supportee=code in LANG,
    )


@lru_cache
def mt():
    return ct.Translator(
        "artifacts/mt", device="cpu", compute_type="int8", intra_threads=4
    ), sp.SentencePieceProcessor(model_file="artifacts/mt/sentencepiece.bpe.model")


def translate(t, src, dst):
    if not dst:
        return None
    if src not in LANG or dst not in LANG:
        raise ValueError("Langue non prise en charge")
    if src == dst:
        return t
    model, tok = mt()
    tokens = tok.encode(t, out_type=str)
    if len(tokens) > 450:
        raise ValueError("Scinder le texte en passages plus courts")
    hyp = model.translate_batch(
        [[f"__{src}__", *tokens, "</s>"]],
        target_prefix=[[f"__{dst}__"]],
        beam_size=3,
        max_decoding_length=512,
    )[0].hypotheses[0]
    result = tok.decode(hyp[1:])
    if not result or len(hyp) >= 512:
        raise ValueError("Traduction incomplète")
    return result


@lru_cache
def sa():
    opt = ort.SessionOptions()
    opt.intra_op_num_threads = 4
    return ort.InferenceSession(
        "artifacts/sa/model_quantized.onnx", opt, providers=["CPUExecutionProvider"]
    ), Tokenizer.from_file("artifacts/sa/tokenizer.json")


def sentiment(t):
    start = perf_counter()
    model, tok = sa()
    x = tok.encode(t)
    if len(x.ids) > 512:
        raise ValueError("Texte trop long pour le sentiment")
    logits = model.run(
        None,
        {
            "input_ids": np.array([x.ids], dtype=np.int64),
            "attention_mask": np.array([x.attention_mask], dtype=np.int64),
        },
    )[0][0]
    p = np.exp(logits - logits.max())
    p = p / p.sum()
    return dict(
        classe=LABELS[p.argmax()],
        scores=dict(zip(LABELS, p.tolist())),
        ms=round((perf_counter() - start) * 1000, 2),
    )


def priority(t):
    for level, pattern in [
        (
            "Critique",
            r"fraud\w*|piraté|hacked|gehackt|betrug|truffa|estafa|احتيال|اختراق|سرقة",
        ),
        (
            "Élevée",
            r"urgent\w*|bloqu\w*|blocked|dringend|gesperrt|bloccato|عاجل|محظور|متوقف|bloqueado",
        ),
        ("Faible", r"merci|thank\w*|grazie|gracias|danke|شكر\w*"),
    ]:
        m = re.search(r"(?<!\w)(" + pattern + r")(?!\w)", t, re.I)
        if m:
            return dict(priorite=level, raison="Règle lexicale • " + m[0])
    return dict(priorite="Normale", raison="Aucun indicateur métier détecté")


def analyze(text, target=None, mode="analyse-complete"):
    start = perf_counter()
    t = " ".join(unicodedata.normalize("NFC", text).split())
    r = dict(original=text, cible=target)
    with lock:
        if mode not in ("priorite", "sentiment"):
            r.update(detect(t))
            if mode != "langue/detecter":
                if not r["supportee"]:
                    raise ValueError("Langue non prise en charge • " + r["langue"])
                r["traduction"] = (
                    text if target == r["code"] else translate(t, r["code"], target)
                )
        if mode in ("sentiment", "analyse-complete"):
            r["sentiment"] = sentiment(t)
            if r.get("traduction"):
                r["apres"] = sentiment(r["traduction"])
                r["divergence"] = r["apres"]["classe"] != r["sentiment"]["classe"]
        if mode in ("priorite", "analyse-complete"):
            r.update(priority(t))
    r["ms"] = round((perf_counter() - start) * 1000, 2)
    return r
