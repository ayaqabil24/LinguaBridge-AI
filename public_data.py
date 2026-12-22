"""Fetch public test splits locally. No source text enters Git."""

from pathlib import Path
import urllib.request, hashlib, json
from concurrent.futures import ThreadPoolExecutor

root = Path(".local/public")
languages = dict(
    en="english", fr="french", de="german", es="spanish", it="italian", ar="arabic"
)


def fetch(pair):
    name, url = pair
    dest = root / name
    if not dest.exists():
        with urllib.request.urlopen(url, timeout=120) as f:
            raw = f.read()
        dest.write_bytes(raw)
    return name, dict(source=url, sha256=hashlib.sha256(dest.read_bytes()).hexdigest())


if __name__ == "__main__":
    root.mkdir(exist_ok=True, parents=True)
    urls = {
        l
        + ".jsonl": f"https://huggingface.co/datasets/cardiffnlp/tweet_sentiment_multilingual/resolve/14b13edfbc4046892f6011d114c29c0f83170589/data/{name}/test.jsonl"
        for l, name in languages.items()
    }
    for l, iso in zip(languages, ["eng", "fra", "deu", "spa", "ita", "arb"]):
        side = "src" if l == "en" else "ref"
        urls[l + ".txt"] = (
            f"https://raw.githubusercontent.com/MicrosoftTranslator/NTREX/468c6b69c7f6a75d31d4743d9daba2af566cc18d/NTREX-128/newstest2019-{side}.{iso}.txt"
        )
    with ThreadPoolExecutor(4) as pool:
        manifest = dict(pool.map(fetch, urls.items()))
    target = Path("evaluation/public_sources.json")
    if target.exists() and json.loads(target.read_text()) != manifest:
        raise ValueError("Empreinte inattendue")
    target.write_text(json.dumps(manifest, indent=2))
