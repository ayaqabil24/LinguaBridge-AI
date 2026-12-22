import streamlit as st, requests, os, html, csv
from pathlib import Path
import plotly.express as px
import pandas as pd
from csvtools import read, export

st.set_page_config(page_title="LinguaBridge AI", page_icon="🌐", layout="wide")
S = st.session_state
base = os.getenv("LB_API", "http://127.0.0.1:8160")
pages = [
    "Accueil",
    "Analyse intelligente",
    "Traduction",
    "Analyse CSV",
    "Comparaison linguistique",
    "Historique",
    "Dashboard",
    "Administration et modèles",
]
st.html("""<style>.block-container{padding-top:3.6rem;max-width:1240px}h1,h2,h3{letter-spacing:-.035em}
[data-testid=stMetric]{background:white;border:1px solid #e4e1f3;border-radius:16px;padding:15px}
.hero{background:radial-gradient(circle at 95% 10%,#7452ed,transparent 53%),#141939;color:white;padding:36px;border-radius:22px;margin-bottom:20px}.hero h1{color:white;font-size:2.45rem}.tag{color:#c6bcff;font-weight:bold;letter-spacing:3px;font-size:12px}.message{font-size:20px;white-space:pre-wrap;overflow-wrap:anywhere;min-height:70px}</style>""")


def api(path, body=None, method=None):
    try:
        res = requests.request(
            method or ("POST" if body is not None else "GET"),
            base + ("/api/v1/" + path if path != "ready" else "/ready"),
            json=body,
            headers={"Authorization": "Bearer " + S.get("token", "")},
            timeout=180,
        )
        if res.status_code == 401 and S.get("token"):
            S.clear()
            st.rerun()
        if not res.ok:
            st.error(res.json().get("detail", "Service indisponible"))
            st.stop()
        return res.json()
    except (requests.RequestException, ValueError):
        st.error("API inaccessible. Vérifiez Demo.cmd puis réessayez.")
        st.stop()


def hero(title, sub):
    st.html(
        f'<div class="hero"><div class="tag">LINGUABRIDGE AI　 /　 EMSI RABAT</div><h1>{title}</h1>{sub}</div>'
    )


def go(p):
    S.page = p


st.sidebar.title("LinguaBridge AI")
st.sidebar.caption("Intelligent Multilingual Communication")
st.sidebar.caption("Aya Qabil  ·  EMSI Rabat")
if "token" not in S:
    hero(
        "Chaque message dans sa langue",
        "Traduction et tri des demandes clients en six langues.",
    )
    with st.columns([2, 1])[0]:
        with st.form("login"):
            st.subheader("Connexion")
            name = st.text_input("Identifiant", value="agent")
            pwd = st.text_input("Mot de passe", type="password")
            if st.form_submit_button("Se connecter", type="primary"):
                S.token = api("auth/login", dict(username=name, password=pwd))[
                    "access_token"
                ]
                st.rerun()
    st.stop()
user = api("auth/me")
models = api("modeles")
prefs = models["parametres"]
if not prefs["retention"]:
    st.info("Conservation désactivée pour tous les comptes.")
langs = models["langues"]
page = st.sidebar.radio("Espace de travail", pages, key="page")
st.sidebar.divider()
st.sidebar.write(user["name"] + " · " + user["role"])
if st.sidebar.button("Déconnexion"):
    S.clear()
    st.rerun()


def target(optional=False):
    return st.selectbox(
        "Langue cible",
        ([None] if optional else []) + list(langs),
        index=int(optional),
        format_func=lambda x: langs.get(x, "Sans traduction"),
    )


def table(rows):
    df = pd.json_normalize(rows)
    st.dataframe(df, hide_index=True)
    st.download_button("Exporter en CSV", export(df), "analyses.csv", "text/csv")


def result(r):
    a, b, c, d = st.columns(4)
    a.metric("Langue", r["langue"] + " · " + r["code"])
    b.metric("Score Lingua", f"{r['confiance']:.1%}")
    c.metric("Priorité", r.get("priorite", "—"))
    d.metric("Traitement", f"{r['ms']:.0f} ms")
    if r["ambigu"]:
        st.warning("Langue incertaine. Ajoutez du contexte.")
    if "raison" in r:
        st.caption(r["raison"] + "  ·  Priorité heuristique indépendante du sentiment.")
    for col, (label, text, sent) in zip(
        st.columns(2 if r.get("traduction") else 1),
        [
            ("Original", r["original"], r.get("sentiment")),
            (
                "Traduction · " + langs.get(r.get("cible"), ""),
                r.get("traduction"),
                r.get("apres"),
            ),
        ],
    ):
        with col.container(border=True):
            st.subheader(label)
            st.html('<div class="message" dir="auto">' + html.escape(text) + "</div>")
            if sent:
                st.write(f"**{sent['classe']}** · {sent['ms']} ms")
                st.plotly_chart(
                    px.bar(
                        x=list(sent["scores"].values()),
                        y=list(sent["scores"]),
                        orientation="h",
                        range_x=[0, 1],
                        color_discrete_sequence=["#7452ed"],
                    ).update_layout(
                        height=165,
                        margin=dict(t=5, b=0, l=0, r=10),
                        xaxis_tickformat=".0%",
                        xaxis_title=None,
                        yaxis_title=None,
                    ),
                    key=label,
                )
            with st.expander("Copier le texte"):
                st.code(text, language=None)
    if "divergence" in r:
        if r["divergence"]:
            st.warning(
                "Le sentiment change après traduction. Vérifiez la nuance sur le texte source."
            )
        else:
            st.success("Même classe de sentiment dans les deux versions.")
    st.caption(
        "Traduction automatique à vérifier. Les scores du modèle de sentiment entraîné sur des tweets ne garantissent pas le sens, surtout en cas d’ironie ou de langues mélangées."
    )
    st.download_button(
        "Télécharger le résultat", export(pd.json_normalize([r])), "message.csv"
    )


if page == pages[0]:
    api("ready")
    hero(
        "Comprendre et orienter les demandes",
        "Repérez les réclamations urgentes, quelle que soit la langue du client.",
    )
    st.success("API disponible  ·  Modèles locaux présents  ·  6 langues")
    for col, i, desc in zip(
        st.columns(3),
        [1, 3, 6],
        [
            "Traduire un message et expliquer sa priorité.",
            f"Traiter jusqu’à {prefs['batch_max']} demandes par fichier.",
            "Suivre les volumes et le temps de traitement.",
        ],
    ):
        with col.container(border=True):
            st.caption(f"0{[1, 3, 6].index(i) + 1}   /   OUTILS")
            st.write(desc)
            st.button(pages[i], on_click=go, args=(pages[i],))
    st.info(
        "La conservation est désactivée par défaut. Le dashboard utilise les analyses enregistrées."
    )
else:
    st.title(page)
if page in pages[1:3] + [pages[4]]:
    with st.form(page):
        text = st.text_area(
            "Message client",
            value=S.get("last", {}).get("original", ""),
            max_chars=1200,
            height=115,
        )
        dst = target(page == pages[1])
        save = (
            st.checkbox(
                "Enregistrer le texte et les résultats", disabled=not prefs["retention"]
            )
            and prefs["retention"]
            if page != pages[2]
            else False
        )
        if st.form_submit_button(
            "Traduire" if page == pages[2] else "Analyser", type="primary"
        ):
            S.pop("last", None)
            with st.spinner("Traitement local…"):
                S.last = api(
                    "traduction" if page == pages[2] else "analyse-complete",
                    dict(text=text, target=dst, save=save),
                )
    if S.get("last") and (page == pages[2] or "sentiment" in S.last):
        result(S.last)
elif page == pages[3]:
    st.download_button(
        "Exemple multilingue", Path("data/demo.csv").read_bytes(), "demo.csv"
    )
    f = st.file_uploader(f"CSV UTF-8 · {prefs['batch_max']} lignes maximum", type="csv")
    if f:
        try:
            df = read(f.getvalue())
        except (ValueError, csv.Error):
            st.error("CSV invalide. Vérifiez UTF-8, en-têtes et limite de 50 lignes.")
            st.stop()
        st.dataframe(df.head())
        col = st.selectbox("Colonne", df.columns)
        dst = target(True)
        if len(df) > prefs["batch_max"]:
            st.error(f"Limite administrateur : {prefs['batch_max']} lignes")
            st.stop()
        save = (
            st.checkbox("Enregistrer les analyses", disabled=not prefs["retention"])
            and prefs["retention"]
        )
        if st.button("Traiter le fichier"):
            bar = st.progress(0)
            rows = []
            for i, t in enumerate(df[col]):
                row = api(
                    "analyse-lot", {"items": [dict(text=t, target=dst, save=save)]}
                )[0]
                rows.append({"ligne": i + 2, **row})
                bar.progress((i + 1) / len(df))
            S.batch = (f.file_id, rows)
        if S.get("batch", (None,))[0] == f.file_id:
            rows = S.batch[1]
            st.write(
                "Lignes en erreur",
                [(r["ligne"], r["erreur"]) for r in rows if "erreur" in r],
            )
            table(rows)
elif page == pages[5]:
    rows = api("historique")
    q = st.text_input("Rechercher").casefold()
    rows = [
        r
        for r in rows
        if q in (r["original"] + " " + (r["traduction"] or "")).casefold()
    ]
    for col, k in zip(st.columns(4), ["langue", "sentiment", "priorite", "date"]):

        def val(x):
            return (
                x[k]["classe"]
                if k == "sentiment"
                else str(x[k])[:10]
                if k == "date"
                else x[k]
            )

        choice = col.selectbox(k, ["Tous"] + sorted(set(map(val, rows))))
        if choice != "Tous":
            rows = [x for x in rows if val(x) == choice]
    if rows:
        table(rows)
        idx = st.selectbox("Dossier", [x["id"] for x in rows])
        r = api(f"historique/{idx}")
        result(r)
        if user["role"] == "admin" or user["name"] == r["owner"]:
            if st.checkbox(
                "Confirmer la suppression du dossier " + str(idx)
            ) and st.button("Supprimer"):
                api(f"historique/{idx}", method="DELETE")
                st.rerun()
    else:
        st.info("Aucune analyse enregistrée pour ces critères.")
elif page == pages[6]:
    d = api("statistiques")
    for col, label, val in zip(
        st.columns(4),
        ["Messages", "Langues", "Urgents", "Médiane"],
        [
            d["total"],
            len(d["langues"]),
            d["urgents"],
            f"{d['mediane']:.0f} ms" if d["total"] else "—",
        ],
    ):
        col.metric(label, val)
    st.caption(
        "Erreurs HTTP depuis le démarrage %.1f %% · Moyenne %s · Divergence %s"
        % (
            100 * d["erreurs_http"],
            str(round(d["moyenne"])) + " ms" if d["total"] else "—",
            f"{d['divergence']:.1%}" if d["divergence"] != None else "—",
        )
    )
    if not d["total"]:
        st.info("Enregistrez une analyse pour afficher les tendances.")
    else:
        for group in [["langues", "sentiments"], ["priorites", "jours"]]:
            for col, k in zip(st.columns(2), group):
                x = sorted(d[k])
                col.plotly_chart(
                    px.bar(
                        x=x,
                        y=[d[k][i] for i in x],
                        title=k.capitalize(),
                        color_discrete_sequence=["#704ae2"],
                    ).update_layout(
                        xaxis_title=None, yaxis_title="Messages", height=300
                    ),
                    key=k,
                )
elif page == pages[7]:
    a, b = st.tabs(["Service", "Accès"])
    with a:
        st.json(api("ready") | models)
    with b:
        if user["role"] == "admin":
            with st.form("new", clear_on_submit=True):
                name = st.text_input("Nouvel identifiant")
                pw = st.text_input(
                    "Mot de passe · 10 caractères minimum", type="password"
                )
                role = st.selectbox("Rôle", ["agent", "responsable", "admin"])
                if st.form_submit_button("Créer le compte"):
                    api("users", dict(username=name, password=pw, role=role))
                    st.success("Compte créé")
            st.subheader("Gestion des accès")
            accounts = {u["username"]: u for u in api("users")}
            who = st.selectbox("Compte", list(accounts))
            row = accounts[who]
            roles = ["agent", "responsable", "admin"]
            with st.form("change" + who, clear_on_submit=True):
                newrole = st.selectbox(
                    "Nouveau rôle",
                    roles,
                    index=roles.index(row["role"]),
                    disabled=who == user["name"],
                )
                active = st.checkbox(
                    "Compte actif", value=row["active"], disabled=who == user["name"]
                )
                password = st.text_input(
                    "Nouveau mot de passe facultatif", type="password"
                )
                st.caption("Toute modification invalide les sessions de ce compte.")
                if st.form_submit_button("Appliquer les droits"):
                    api(
                        "users/" + who,
                        dict(role=newrole, active=active, password=password or None),
                        method="PATCH",
                    )
                    st.rerun()
            st.subheader("Paramètres de traitement")
            with st.form("settings"):
                retention = st.checkbox(
                    "Autoriser la conservation sur demande", prefs["retention"]
                )
                cap = st.number_input("Lignes par lot", 1, 50, prefs["batch_max"])
                if st.form_submit_button("Enregistrer les paramètres"):
                    api(
                        "parametres",
                        dict(retention=retention, batch_max=cap),
                        method="PUT",
                    )
                    st.rerun()
        else:
            st.info("Création réservée aux administrateurs.")
