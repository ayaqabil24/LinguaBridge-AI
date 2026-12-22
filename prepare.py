from pathlib import Path
import csv


def write(name, header, rows):
    path = Path("data", name + ".csv")
    path.parent.mkdir(exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header.split())
        w.writerows(rows)


demo = [
    "عاجل! تم اختراق حسابي ولا أستطيع الدخول إليه",
    "Grazie mille per il servizio eccellente",
    "La livraison est prévue demain matin.",
    "My account has been blocked since Monday.",
    "Muchas gracias por su atención.",
    "Meine Bestellung ist heute angekommen.",
    "?",
]
write("demo", "message", [[x] for x in demo])
examples = """Merci pour la qualité exceptionnelle du produit !|La commande numéro 42 arrivera vendredi.|Je déteste cette application qui plante chaque jour.|Ma carte a subi une fraude ce matin !
Thank you for the wonderful customer support!|The package will arrive on Tuesday.|I am disappointed by your terrible service.|My account is blocked and I cannot work!
شكرا على الخدمة الممتازة والسريعة|سيصل الطلب غدا في الصباح|أنا غاضب جدا من سوء الخدمة|تم اختراق حسابي وضاعت كل أموالي
Danke für die ausgezeichnete und schnelle Hilfe!|Das Paket kommt morgen um zehn Uhr an.|Ich bin sehr enttäuscht von diesem Produkt.|Mein Konto ist gesperrt und ich brauche Hilfe!
Gracias por la excelente atención al cliente.|El paquete llegará el próximo lunes.|Estoy muy decepcionado con el producto.|Han cometido una estafa con mi tarjeta.
Grazie per la consegna veloce e perfetta!|La fattura sarà disponibile domani.|Sono molto deluso dalla scarsa qualità.|Il mio conto è bloccato da ieri!"""
write(
    "evaluation",
    "langue sentiment priorite message",
    [
        (l, s, p, t)
        for l, line in zip("fr en ar de es it".split(), examples.splitlines())
        for s, p, t in zip(
            ["Positif", "Neutre", "Négatif", "Négatif"],
            [
                "Faible",
                "Normale",
                "Normale",
                "Critique" if l in ("fr", "ar", "es") else "Élevée",
            ],
            line.split("|"),
        )
    ],
)
write(
    "limites",
    "message",
    [
        [""],
        ["OK"],
        ["Bonjour, my order is late شكرا !"],
        ["Bonjour & merci à vous 😊 " * 44],
        ["これは日本語の文章です。"],
    ],
)
