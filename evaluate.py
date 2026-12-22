from app.nlp import *
from sklearn.metrics import classification_report, ConfusionMatrixDisplay
import pandas as pd, matplotlib.pyplot as plt, psutil, json, platform

out = Path("evaluation")
out.mkdir(exist_ok=True)


def timed(fn, *args):
    a = perf_counter()
    r = fn(*args)
    return r, round((perf_counter() - a) * 1000, 2)


stats = {
    "chargement_ms": {fn.__name__: timed(fn)[1] for fn in (detector, mt, sa)},
    "cpu": platform.processor(),
    "ram_Go": round(psutil.virtual_memory().total / 2**30, 1),
}
rows = []
lat = []
data = pd.read_csv("data/evaluation.csv")
start = perf_counter()
for i, (l, s, p, t) in enumerate(data.values):
    dst = list(LANG)[(list(LANG).index(l) + 1) % 6]
    d, a = timed(detect, t)
    tr, b = timed(translate, t, d["code"], dst) if d["supportee"] else (None, None)
    se, c = timed(sentiment, t)
    r = (
        analyze(t, dst)
        if tr
        else dict(**priority(t), apres=dict(classe=None), divergence=None, ms=None)
    )
    rows.append(
        [
            d["code"],
            se["classe"],
            r["priorite"],
            dst,
            tr,
            r["apres"]["classe"],
            r["divergence"],
        ]
    )
    lat.append([a, b, c, r["ms"]])
stats["boucle_s"] = perf_counter() - start
stats["rss_Mio"] = round(psutil.Process().memory_info().rss / 2**20)
df = data.join(
    pd.DataFrame(
        rows,
        columns="langue_pred sentiment_pred priorite_pred cible traduction apres divergence".split(),
    )
)
df.to_csv(out / "evaluation_results.csv", index=False, encoding="utf-8-sig")
times = pd.DataFrame(lat, columns="detection traduction sentiment pipeline".split())
times.to_csv(out / "latency_results.csv", index=False)
stats.update(
    mediane_ms=times.median().to_dict(),
    p95_ms=times.quantile(0.95).to_dict(),
    lot_sequentiel_ms=times.pipeline.sum(),
    changement=df.divergence.mean(),
    conservation=1 - df.divergence.mean(),
)
fig, axes = plt.subplots(1, 3, figsize=(15, 5), layout="constrained")
err = [
    "# Écarts sur données synthétiques",
    "Chaque confusion constitue un faux positif pour la prédiction et un faux négatif pour la référence.",
]
for ax, k in zip(axes, ["langue", "sentiment", "priorite"]):
    pred = df[k + "_pred"]
    stats[k] = classification_report(df[k], pred, output_dict=True, zero_division=0)
    ConfusionMatrixDisplay.from_predictions(
        df[k], pred, ax=ax, colorbar=False, cmap="Purples", xticks_rotation=30
    )
    ax.set(title=k.capitalize(), xlabel="Prédiction", ylabel="Référence")
    for i in df[df[k] != pred].index:
        err.append(f"- {k} · {df.message[i]} — attendu {df[k][i]}, obtenu {pred[i]}")
for i in df[df.divergence == True].index:
    err.append(
        f"- {df.message[i]} → {df.traduction[i]} ({df.sentiment_pred[i]} → {df.apres[i]})"
    )
stats["sentiment_par_langue"] = {
    l: float((g.sentiment == g.sentiment_pred).mean()) for l, g in df.groupby("langue")
}
fig.savefig(out / "confusion_matrices.png", dpi=135)
(out / "evaluation_results.json").write_text(
    json.dumps(stats, indent=2, ensure_ascii=False), encoding="utf8"
)
(out / "error_analysis.md").write_text("\n\n".join(err), encoding="utf8")
