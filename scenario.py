from playwright.sync_api import sync_playwright
from pathlib import Path
import csv, time, os

out = Path("screenshots")
out.mkdir(exist_ok=True)
msgs = [x[0] for x in list(csv.reader(open("data/demo.csv", encoding="utf-8-sig")))[1:]]
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True)
    page = b.new_page(viewport={"width": 1440, "height": 1040})
    page.set_default_timeout(60000)

    def snap(k):
        page.wait_for_timeout(1400)
        if page.locator('[data-testid="stException"]').count():
            raise ValueError(
                page.locator('[data-testid="stException"]').inner_text()[:400]
            )
        page.screenshot(path=out / (k + ".png"))
        print(k, flush=True)

    def click(t):
        page.get_by_text(t, exact=True).first.click()
        page.wait_for_timeout(1200)

    page.goto("http://127.0.0.1:8560")
    page.locator("input[type=password]").fill(
        Path(os.environ["LB_DATA"], "demo.txt").read_text().split()[1]
    )
    click("Se connecter")
    page.get_by_text("Espace de travail").first.wait_for()
    snap("accueil")
    click("Dashboard")
    snap("debut")
    click("Analyse intelligente")
    for i, k in enumerate(["arabe", "italien"]):
        page.locator("textarea").first.fill(msgs[i])
        if not i:
            click("Enregistrer le texte et les résultats")
        click("Analyser")
        page.get_by_text("Télécharger le résultat", exact=True).wait_for(timeout=120000)
        page.wait_for_timeout(1800)
        page.mouse.move(1100, 840)
        page.mouse.wheel(0, 350)
        snap(k)
        if not i:
            click("Comparaison linguistique")
            snap("comparaison")
            click("Analyse intelligente")
    click("Analyse CSV")
    page.locator("input[type=file]").set_input_files("data/demo.csv")
    click("Enregistrer les analyses")
    click("Traiter le fichier")
    page.get_by_text("Exporter en CSV", exact=True).wait_for(timeout=180000)
    snap("lot")
    click("Historique")
    snap("historique")
    click("Dashboard")
    snap("dashboard")
    click("Administration et modèles")
    snap("modeles")
    page.goto("http://127.0.0.1:8160/docs")
    page.locator(".opblock").first.wait_for()
    snap("swagger")
    b.close()
