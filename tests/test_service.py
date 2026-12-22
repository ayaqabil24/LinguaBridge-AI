import tempfile, os, time
from pathlib import Path
import pytest, jwt
from fastapi.testclient import TestClient

tmp = tempfile.TemporaryDirectory()
os.environ["LB_DATA"] = tmp.name
from app.main import app, key, limits, nlp, store
from frontend.csvtools import read, export

c = TestClient(app)
base = "/api/v1/"


def token(name):
    pw = dict(
        row.split() for row in (store.root / "demo.txt").read_text().splitlines()
    )[name]
    return {
        "Authorization": "Bearer "
        + c.post(base + "auth/login", json=dict(username=name, password=pw)).json()[
            "access_token"
        ]
    }


h = token("agent")
msg = dict(text="Grazie mille per il servizio eccellente", target="fr")


def post(route="analyse-complete", body=msg):
    return c.post(base + route, json=body, headers=h)


@pytest.mark.parametrize(
    "route",
    ["langue/detecter", "traduction", "sentiment", "priorite", "analyse-complete"],
)
def test_models(route):
    r = post(route)
    assert r.status_code == 200 and r.headers["X-Request-ID"]
    if route == "analyse-complete":
        d = r.json()
        assert (
            d["code"] == "it"
            and d["traduction"] != msg["text"]
            and d["sentiment"]["classe"] == "Positif"
        )
        assert sum(d["apres"]["scores"].values()) == pytest.approx(1)


@pytest.mark.parametrize(
    "url",
    [
        "/health",
        "/ready",
        "/openapi.json",
        "/docs",
        base + "auth/me",
        base + "modeles",
        base + "statistiques",
    ],
)
def test_routes(url):
    assert c.get(url, headers=h).is_success


@pytest.mark.parametrize(
    "body",
    [
        {},
        dict(text=""),
        dict(text=" " * 10),
        dict(text="a" * 1201),
        dict(text="ok"),
        dict(text="これは日本語の文章です。"),
        dict(msg, target="zz"),
    ],
)
def test_invalid(body):
    assert post(body=body).status_code == 422


def test_auth():
    assert c.get(base + "historique").status_code in (401, 403)
    expired = jwt.encode(
        {"sub": "admin", "exp": int(time.time()) - 5}, key, algorithm="HS256"
    )
    assert (
        c.get(
            base + "auth/me", headers={"Authorization": "Bearer " + expired}
        ).status_code
        == 401
    )
    assert (
        c.post(
            base + "auth/login", json=dict(username="agent", password="x" * 17)
        ).status_code
        == 401
    )


def test_permissions():
    a = token("admin")
    b = token("responsable")
    acc = dict(username="testacct", role="agent", password=os.urandom(12).hex())
    assert c.post(base + "users", headers=h, json=acc).status_code == 403
    assert c.post(base + "users", headers=a, json=acc).status_code == 201
    item = post(body=dict(msg, save=True, target=None)).json()
    url = base + "historique/" + str(item["id"])
    assert c.get(url, headers=b).json()["original"] == msg["text"]
    assert c.delete(url, headers=b).status_code == 404
    assert c.get(base + "statistiques", headers=h).json()["total"] == 1
    assert c.delete(url, headers=h).status_code == 200
    assert not c.get(base + "historique", headers=h).json()


def test_batch():
    r = post(
        "analyse-lot",
        dict(
            items=[
                dict(msg, target="it"),
                {},
                dict(text="عاجل! تم اختراق حسابي ولا أستطيع الدخول إليه"),
            ]
        ),
    ).json()
    assert (
        r[0]["traduction"] == msg["text"]
        and "erreur" in r[1]
        and r[2]["priorite"] == "Critique"
    )


def test_absent(monkeypatch):
    monkeypatch.chdir(tmp.name)
    nlp.mt.cache_clear()
    assert c.get("/ready").status_code == 503 and post().status_code == 503


@pytest.mark.parametrize("raw", [b"", b"\xff", b"a,a\n1,2", b"a\n" * 52, b"x\x00"])
def test_csv_error(raw):
    with pytest.raises(ValueError):
        read(raw)


def test_export():
    assert b"'=1" in export(read(b"message\n=1"))


def test_rules():
    assert nlp.priority("Je suis vraiment triste")["priorite"] == "Normale"
    assert nlp.priority("urgente")["priorite"] == "Élevée"


def test_mixed():
    assert nlp.analyze("Bonjour,   my order is late شكرا !", None, "langue/detecter")[
        "code"
    ]


def test_limit():
    limits.clear()
    for i in range(13):
        r = c.post(base + "auth/login", json={})
    assert r.status_code == 429
    limits.clear()
