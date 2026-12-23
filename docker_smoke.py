"""Verify the isolated Compose instance. Never print credentials."""

import subprocess, time, requests, json, os


def check(url):
    for _ in range(90):
        try:
            r = requests.get(url, timeout=3)
            if r.ok:
                return r
        except requests.RequestException:
            pass
        time.sleep(1)
    raise TimeoutError(url)


if __name__ == "__main__":
    base = "http://127.0.0.1:" + os.environ["LB_API_PORT"]
    ui = "http://127.0.0.1:" + os.environ["LB_UI_PORT"]
    ready = check(base + "/ready")
    print("ready", ready.status_code, "streamlit", check(ui + "/_stcore/health").text)
    project = os.environ["COMPOSE_PROJECT_NAME"]

    def run(service, *args):
        return subprocess.check_output(
            ["docker", "compose", "-p", project, "exec", "-T", service, *args],
            text=True,
        ).strip()

    assert run("api", "id", "-u") == "10001"
    print(
        "UI to API",
        run(
            "ui",
            "python",
            "-c",
            "import requests,os;print(requests.get(os.environ['LB_API']+'/ready',timeout=5).status_code)",
        ),
    )
    pw = dict(
        line.split() for line in run("api", "cat", "/state/demo.txt").splitlines()
    )["agent"]
    api = base + "/api/v1/"
    auth = requests.post(
        api + "auth/login", json=dict(username="agent", password=pw), timeout=20
    ).json()
    headers = {"Authorization": "Bearer " + auth["access_token"]}
    version = requests.get(api + "modeles", headers=headers, timeout=10).json()[
        "version"
    ]
    assert version == "1.0.0"
    r = requests.post(
        api + "analyse-complete",
        headers=headers,
        json=dict(
            text="Grazie mille per il servizio eccellente", target="fr", save=True
        ),
        timeout=180,
    )
    r.raise_for_status()
    data = r.json()
    assert (
        data["code"] == "it"
        and data["traduction"] != data["original"]
        and data["sentiment"]["classe"] == "Positif"
    )
    print(
        "API",
        version,
        "user 10001",
        "IT-FR",
        data["traduction"],
        data["sentiment"]["classe"],
    )
    if os.getenv("LB_TEST_RESTART") == "1":
        assert project.startswith("lbverify")
        subprocess.run(
            ["docker", "compose", "-p", project, "restart", "api"], check=True
        )
        check(base + "/ready")
        saved = requests.get(
            api + "historique/" + str(data["id"]), headers=headers, timeout=10
        )
        assert saved.json()["original"] == data["original"]
        print("SQLite persistence after API restart OK")
    assert requests.delete(
        api + "historique/" + str(data["id"]), headers=headers, timeout=10
    ).ok
    print("SQLite insert/delete OK")
