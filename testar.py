"""Roda os testes de todos os projetos: python testar.py"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

raiz, falhas = Path(__file__).resolve().parent, []
for pasta in sorted(raiz.glob("[0-9][0-9]-*")):
    print(f"\n== {pasta.name}", flush=True)
    if list(pasta.glob("test_*.py")):
        ok = subprocess.run([sys.executable, "-m", "unittest", "discover"], cwd=pasta).returncode == 0
    elif shutil.which("g++"):
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "teste.exe"
            fontes = [str(f) for f in pasta.glob("test_*.cpp")]
            ok = (subprocess.run(["g++", "-std=c++11", "-Wall", "-Wextra", *fontes, "-o", str(exe)]).returncode == 0
                  and subprocess.run([str(exe)]).returncode == 0)
    else:
        print("g++ não encontrado")
        ok = False
    if not ok:
        falhas.append(pasta.name)
print("\nFALHAS: " + ", ".join(falhas) if falhas else "\nTodos os projetos passaram.")
sys.exit(bool(falhas))
