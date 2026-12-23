"""Send a small, explicit, ordinary-file context even from OneDrive."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

def build():
    base=Path(__file__).resolve().parent
    with TemporaryDirectory(prefix='linguabridge-build-') as folder:
        for pattern in ('Dockerfile','requirements.txt','.streamlit/config.toml','app/*.py','frontend/*.py','data/demo.csv'):
            for source in base.glob(pattern):
                dest=Path(folder)/source.relative_to(base)
                dest.parent.mkdir(exist_ok=True,parents=True)
                dest.write_bytes(source.read_bytes())
        subprocess.run(['docker','build','-t','linguabridge-local:rc',folder],check=True)
if __name__=='__main__':
    build()
