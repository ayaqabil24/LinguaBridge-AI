import subprocess, sys, socket, time, httpx, os
from launch import wait
from pathlib import Path


def test_http(tmp_path):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    p = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(port)],
        env=dict(os.environ, LB_DATA=str(tmp_path)),
    )
    try:
        wait(url + "/ready", p)
        pw = (tmp_path / "demo.txt").read_text().split()[1]
        t = httpx.post(
            url + "/api/v1/auth/login", json=dict(username="agent", password=pw)
        ).json()["access_token"]
        r = httpx.post(
            url + "/api/v1/analyse-complete",
            json=dict(text="عاجل! تم اختراق حسابي ولا أستطيع الدخول إليه", target="fr"),
            headers={"Authorization": "Bearer " + t},
            timeout=120,
        )
        assert r.json()["traduction"] and r.json()["code"] == "ar"
    finally:
        p.terminate()
        p.wait()
