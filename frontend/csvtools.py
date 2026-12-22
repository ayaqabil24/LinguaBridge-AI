import io, csv, pandas as pd


def read(raw):
    if len(raw) > 1000000 or b"\0" in raw:
        raise ValueError("Fichier trop volumineux ou binaire")
    text = raw.decode("utf-8-sig")
    reader = csv.reader(
        io.StringIO(text),
        delimiter=";" if ";" in text.split("\n")[0] else ",",
        strict=True,
    )
    header = next(reader, [])
    if (
        not header
        or not all(x.strip() for x in header)
        or len(set(header)) != len(header)
        or len(header) > 30
    ):
        raise ValueError("En-tête invalide")
    rows = []
    for line in reader:
        if len(rows) >= 50:
            raise ValueError("Maximum 50 lignes")
        rows.append(line if len(line) == len(header) else [""] * len(header))
    if not rows:
        raise ValueError("Aucune ligne")
    return pd.DataFrame(rows, columns=header)


def export(df):
    def safe(x):
        return (
            "'" + x
            if isinstance(x, str) and x.lstrip().startswith(("=", "+", "-", "@"))
            else x
        )

    return df.map(safe).to_csv(index=False).encode("utf-8-sig")
