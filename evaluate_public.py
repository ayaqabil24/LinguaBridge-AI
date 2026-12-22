from public_data import root, languages
from app.nlp import detect, translate, sentiment, LABELS
import json, csv, random, time, itertools
from pathlib import Path
from sacrebleu.metrics import BLEU, CHRF
from sklearn.metrics import classification_report, confusion_matrix

out = Path("evaluation")
parallel = {
    l: (root / (l + ".txt")).read_text(encoding="utf-8-sig").splitlines()
    for l in languages
}
assert len(set(map(len, parallel.values()))) == 1
idx = random.Random(16).sample(range(len(parallel["en"])), 3)
stats = {"indices_zero_based": idx, "pairs": {}}
bleu = BLEU(tokenize="intl", effective_order=True)
chrf = CHRF()
import sys

path = out / "directions.csv"
resume = "--resume" in sys.argv and path.exists()
if resume:
    with path.open(encoding="utf8") as old:
        for r in csv.DictReader(old):
            assert int(r["n"]) == len(idx)
            stats["pairs"][r["source"] + "-" + r["target"]] = [
                float(r["BLEU"]),
                float(r["chrF"]),
            ]
with path.open("a" if resume else "w", newline="", encoding="utf8") as f:
    w = csv.writer(f)
    if not resume:
        w.writerow(["source", "target", "n", "BLEU", "chrF", "ms", "unchanged"])
    for src, dst in itertools.permutations(languages, 2):
        if src + "-" + dst in stats["pairs"]:
            continue
        t = time.perf_counter()
        originals = [parallel[src][i] for i in idx]
        references = [parallel[dst][i] for i in idx]
        hyp = [translate(txt, src, dst) for txt in originals]
        scores = [
            round(m.corpus_score(hyp, [references]).score, 3) for m in (bleu, chrf)
        ]
        vals = [
            src,
            dst,
            len(idx),
            *scores,
            round(1000 * (time.perf_counter() - t)),
            sum(x == y for x, y in zip(originals, hyp)),
        ]
        w.writerow(vals)
        f.flush()
        print(vals, flush=True)
        stats["pairs"][src + "-" + dst] = scores
if not bleu.__dict__.get("num_refs"):
    for metric in (bleu, chrf):
        metric.corpus_score(["signature"], [["signature"]])
stats["signatures"] = [str(m.get_signature()) for m in (bleu, chrf)]
samples = []
for lang in languages:
    items = [
        json.loads(x) for x in (root / (lang + ".jsonl")).read_bytes().splitlines()
    ]
    rng = random.Random(16)
    for k in range(3):
        for i in rng.sample(
            [i for i, x in enumerate(items) if int(x["label"]) == k], 10
        ):
            t = items[i]["text"]
            try:
                code = detect(t)["code"]
            except ValueError:
                code = "?"
            samples.append([lang, i, code, LABELS[k], sentiment(t)["classe"]])


def report(rows, a, b, labels):
    y = [r[a] for r in rows]
    p = [r[b] for r in rows]
    return dict(
        metrics=classification_report(
            y, p, labels=labels, output_dict=True, zero_division=0
        ),
        accuracy=sum(i == j for i, j in zip(y, p)) / len(y),
        labels=labels,
        matrix=confusion_matrix(
            y,
            [x if x in labels else "?" for x in p],
            labels=labels + (["?"] if a == 0 else []),
        ).tolist(),
    )


stats["language"] = report(samples, 0, 2, list(languages))
stats["sentiment"] = report(samples, 3, 4, LABELS)
stats["per_language"] = {
    l: report([x for x in samples if x[0] == l], 3, 4, LABELS) for l in languages
}
(out / "public_metrics.json").write_text(json.dumps(stats, indent=2))
with (out / "public_predictions.csv").open("w", newline="", encoding="utf8") as f:
    w = csv.writer(f)
    w.writerow(
        ["source", "index", "prediction_langue", "reference", "prediction_sentiment"]
    )
    w.writerows(samples)
