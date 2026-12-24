"""Roda os testes de todos os projetos em paralelo: python testar.py"""
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def executar(comando, pasta):
    p = subprocess.run(comando, cwd=pasta, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.returncode == 0, p.stdout.decode("utf-8", "replace")


def testar(pasta):
    if list(pasta.glob("test_*.py")):
        return executar([sys.executable, "-m", "unittest", "discover"], pasta)
    if not shutil.which("g++"):
        return False, "g++ não encontrado"
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "teste.exe"
        fontes = [str(f) for f in pasta.glob("test_*.cpp")]
        ok, saida = executar(["g++", "-std=c++11", "-Wall", "-Wextra", *fontes, "-o", str(exe)], pasta)
        if not ok:
            return False, saida
        passou, resultado = executar([str(exe)], pasta)
        return passou, saida + resultado


if __name__ == "__main__":
    pastas = sorted(Path(__file__).resolve().parent.glob("[0-9][0-9]-*"))
    falhas = []
    with ThreadPoolExecutor(max_workers=4) as executor:
        for pasta, (ok, saida) in zip(pastas, executor.map(testar, pastas)):
            print(f"\n== {pasta.name}: {'ok' if ok else 'FALHOU'}\n{saida.strip()}", flush=True)
            if not ok:
                falhas.append(pasta.name)
    print("\nFALHAS: " + ", ".join(falhas) if falhas else f"\nTodos os {len(pastas)} projetos passaram.")
    sys.exit(bool(falhas))
