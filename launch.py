import os, sys, socket, time, webbrowser, subprocess, urllib.request, psutil
from pathlib import Path

root = Path(__file__).resolve().parent
state = root / ".local"
state.mkdir(exist_ok=True)
flag = state / "stop"
pid = state / "pid"


def live():
    try:
        proc = psutil.Process(int(pid.read_text()))
        return Path(proc.cwd()) == root and any(
            Path(s).name == "launch.py" for s in proc.cmdline()
        )
    except (OSError, ValueError, psutil.Error):
        return False


def wait(url, process):
    for _ in range(120):
        if process.poll() != None:
            raise RuntimeError(url)
        try:
            with urllib.request.urlopen(url, timeout=1):
                return
        except OSError:
            time.sleep(0.5)
    raise TimeoutError(url)


def open_demo(talk):
    if os.getenv("LB_HEADLESS"):
        return
    if talk:
        webbrowser.open("http://127.0.0.1:8160/docs")
        os.startfile(root / "GUIDE_SOUTENANCE.md")
    webbrowser.open("http://127.0.0.1:8560")


if __name__ == "__main__":
    if "stop" in sys.argv:
        if live():
            flag.touch()
            for _ in range(60):
                if not pid.exists():
                    break
                time.sleep(0.25)
            else:
                sys.exit("Arrêt non confirmé. Vérifiez la fenêtre de lancement.")
        print("Aucune session LinguaBridge active.")
        sys.exit()
    if live():
        print("Session déjà active sur http://127.0.0.1:8560")
        open_demo("talk" in sys.argv)
        sys.exit()
    for port in (8160, 8560):
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", port))
            except OSError:
                sys.exit(f"Port {port} indisponible. Aucun processus tiers arrêté.")
    flag.unlink(missing_ok=True)
    pid.write_text(str(os.getpid()))
    children = []
    try:
        for cmd, url in [
            (
                "uvicorn app.main:app --port 8160 --no-proxy-headers --no-access-log",
                "http://127.0.0.1:8160/ready",
            ),
            (
                "streamlit run frontend/Home.py --server.port 8560",
                "http://127.0.0.1:8560/_stcore/health",
            ),
        ]:
            children.append(subprocess.Popen([sys.executable, "-m", *cmd.split()]))
            wait(url, children[-1])
        print("http://127.0.0.1:8560   http://127.0.0.1:8160/docs", flush=True)
        print(
            "Comptes :",
            os.getenv("LB_DATA", str(Path.home() / "AppData/Local/LinguaBridgeAI"))
            + "/demo.txt",
            flush=True,
        )
        open_demo("talk" in sys.argv)
        while not flag.exists() and all(p.poll() == None for p in children):
            time.sleep(0.4)
        if not flag.exists():
            sys.exit("Un service LinguaBridge s’est arrêté prématurément.")
    finally:
        for p in reversed(children):
            if p.poll() == None:
                p.terminate()
            p.wait()
        pid.unlink(missing_ok=True)
