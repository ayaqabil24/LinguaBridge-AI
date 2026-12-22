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


if __name__ == "__main__":
    if "stop" in sys.argv:
        if live():
            flag.touch()
        sys.exit()
    if live():
        sys.exit("Session déjà active")
    for port in (8160, 8560):
        with socket.socket() as s:
            s.bind(("127.0.0.1", port))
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
        if not os.getenv("LB_HEADLESS"):
            webbrowser.open("http://127.0.0.1:8560")
            if "talk" in sys.argv:
                webbrowser.open("http://127.0.0.1:8160/docs")
                os.startfile(root / "GUIDE_SOUTENANCE.md")
        while not flag.exists() and all(p.poll() == None for p in children):
            time.sleep(0.4)
    finally:
        for p in reversed(children):
            if p.poll() == None:
                p.terminate()
            p.wait()
        pid.unlink(missing_ok=True)
