"""Run each demo from its own project folder."""
import subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parent
for p in sorted(root.glob("0*-*")):
    print("Running",p.name,flush=True)
    subprocess.run([sys.executable,"main.py"],cwd=p,check=True)
