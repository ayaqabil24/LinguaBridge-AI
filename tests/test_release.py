import os
from pathlib import Path
import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def api(tmp_path, monkeypatch):
    from app import main, store

    monkeypatch.setattr(store, "root", tmp_path)
    monkeypatch.setattr(main, "key", store.init())
    main.limits.clear()
    client = TestClient(main.app)
    secrets = dict(s.split() for s in (tmp_path / "demo.txt").read_text().splitlines())

    def auth(name, password=None):
        r = client.post(
            "/api/v1/auth/login",
            json=dict(username=name, password=password or secrets[name]),
        )
        return (
            {"Authorization": "Bearer " + r.json()["access_token"]}
            if r.status_code == 200
            else r.status_code
        )

    yield client, auth
    main.limits.clear()


v = "/api/v1/"


@pytest.mark.parametrize("role", ["agent", "responsable"])
def test_admin_only(api, role):
    c, auth = api
    h = auth(role)
    assert c.get(v + "users", headers=h).status_code == 403
    assert (
        c.patch(
            v + "users/agent", headers=h, json=dict(active=False, role="admin")
        ).status_code
        == 403
    )
    assert (
        c.put(
            v + "parametres", headers=h, json=dict(retention=False, batch_max=3)
        ).status_code
        == 403
    )


def test_admin_cycle(api):
    c, auth = api
    admin = auth("admin")
    old = auth("agent")

    def change(name, **kw):
        return c.patch(v + "users/" + name, headers=admin, json=kw)

    assert all(
        set(u) == {"username", "active", "role"}
        for u in c.get(v + "users", headers=admin).json()
    )
    assert change("admin", role="agent", active=True).status_code == 409
    assert change("ghost", role="admin", active=True).status_code == 404
    assert change("agent", role="agent", active=False).status_code == 200
    assert auth("agent") == 401
    pwd = os.urandom(15).hex()
    assert (
        change("agent", role="responsable", active=True, password=pwd).status_code
        == 200
    )
    assert c.get(v + "auth/me", headers=old).status_code == 401
    assert auth("agent") == 401
    assert (
        c.get(v + "auth/me", headers=auth("agent", pwd)).json()["role"] == "responsable"
    )


def test_retention(api):
    c, auth = api
    admin = auth("admin")
    h = auth("agent")
    for n in [0, 51]:
        assert (
            c.put(
                v + "parametres", headers=admin, json=dict(retention=False, batch_max=n)
            ).status_code
            == 422
        )
    assert c.put(
        v + "parametres", headers=admin, json=dict(retention=False, batch_max=1)
    ).is_success
    assert c.get(v + "modeles", headers=h).json()["parametres"]["batch_max"] == 1
    assert (
        c.post(v + "analyse-lot", headers=h, json=dict(items=[{}, {}])).status_code
        == 422
    )
    assert (
        c.post(
            v + "analyse-complete",
            headers=h,
            json=dict(text="Thank you for your excellent service!", save=True),
        ).json()["id"]
        is None
    )
    assert c.get(v + "historique", headers=h).json() == []


def test_size(api):
    c, _ = api
    for body in [b"x" * 150001, iter([b"x" * 75000, b"y" * 75001])]:
        r = c.post(v + "auth/login", content=body)
        assert r.status_code == 413 and r.headers["cache-control"] == "no-store"


def test_no_leak(api, caplog):
    c, auth = api
    marker = os.urandom(12).hex()
    r = c.post(
        v + "analyse-complete",
        headers=auth("agent"),
        json={"text": marker, "private": True},
    )
    assert r.status_code == 422 and marker not in r.text + caplog.text
    assert (
        "access-control-allow-origin"
        not in c.get("/health", headers={"origin": "https://example.org"}).headers
    )


def test_isolation(api):
    c, auth = api
    other = auth("responsable")
    h = auth("agent")
    i = c.post(
        v + "analyse-complete",
        headers=other,
        json=dict(text="Grazie mille per la consegna", save=True),
    ).json()["id"]
    for method in [c.get, c.delete]:
        assert method(v + "historique/" + str(i), headers=h).status_code == 404
    assert c.get(v + "statistiques", headers=h).json()["total"] == 0
    assert c.delete(v + "historique/" + str(i), headers=auth("admin")).is_success


def test_legacy_database(tmp_path, monkeypatch):
    from app import store

    monkeypatch.setattr(store, "root", tmp_path)
    with store.db() as db:
        db.execute("create table users(name text primary key,role text,pw text)")
        db.execute("insert into users values('demo','agent','old-hash')")
    store.init()
    store.init()
    with store.db() as db:
        assert db.execute("select * from users").fetchone() == (
            "demo",
            "agent",
            "old-hash",
            1,
            0,
        )
    monkeypatch.setenv("LB_SECRET", "short")
    with pytest.raises(RuntimeError):
        store.init()
