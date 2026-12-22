from pathlib import Path
import hashlib, urllib.request, json, shutil

models = {
    "mt": (
        "jncraton/m2m100_418M-ct2-int8",
        "7c1b2620a4e58dacecbd8bf89cfd6da7eb9eb7b0",
        "config.json shared_vocabulary.json sentencepiece.bpe.model model.bin",
    ),
    "sa": (
        "onnx-community/twitter-xlm-roberta-base-sentiment-ONNX",
        "3112e85dea04f0019bf01282916588e3c9dd9bc8",
        "config.json tokenizer.json onnx/model_quantized.onnx",
    ),
}
lock = Path("models.lock.json")
expected = json.loads(lock.read_text()) if lock.exists() else {}
out = {}
for key, (repo, rev, files) in models.items():
    for file in files.split():
        p = Path("artifacts", key, Path(file).name)
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists():
            print("Downloading", file, flush=True)
            tmp = p.with_suffix(".part")
            with (
                urllib.request.urlopen(
                    f"https://huggingface.co/{repo}/resolve/{rev}/{file}", timeout=120
                ) as response,
                tmp.open("wb") as f,
            ):
                shutil.copyfileobj(response, f)
            tmp.replace(p)
        with p.open("rb") as f:
            sha = hashlib.file_digest(f, "sha256").hexdigest()
        if expected and sha != expected[p.name + key]["sha256"]:
            raise ValueError(p)
        out[p.name + key] = dict(
            repo=repo, revision=rev, file=file, sha256=sha, bytes=p.stat().st_size
        )
lock.write_text(json.dumps(out, indent=2))
