"""Somente arquivos já conferidos pelo fluxo entram pelo stdin."""
import hashlib
import os
import json
from pathlib import Path
import subprocess

IMAGE = "python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016"
QA = "196945dfa22ee51aeda17cccff1ed596c4f62ec8b25a7ab73a495d3365bb03b0"
BOOT = """
import json, os, pathlib, runpy, sys
files = json.load(sys.stdin)
assert set(files) == {"clientes.py", "exportacao.py", "help_config.py", "casos.py"}
assert os.getuid() == 10001 and not os.path.exists("/var/run/docker.sock")
assert not os.path.exists("/run/secrets")
assert os.listdir("/sys/class/net") == ["lo"]
assert os.statvfs("/").f_flag & os.ST_RDONLY
for name, body in files.items():
    pathlib.Path(name).write_text(body)
print("UID", os.getuid(), "rede lo, raiz somente leitura, sem socket ou segredos montados", flush=True)
sys.path.insert(0, "/work")
runpy.run_path("casos.py", run_name="__main__")
"""


def executar(code, files):
    socket = Path("/Volumes/Dados/johnathansilvaresende/.forgeia/forgeia-lab/docker.sock")
    if (os.environ.get("DOCKER_CONTEXT") != "colima-forgeia-lab"
            or os.environ.get("DOCKER_CONFIG") != str(Path.cwd()/".local/docker")
            or os.environ.get("DOCKER_HOST") or not socket.is_socket()
            or subprocess.check_output(["docker","context","inspect","colima-forgeia-lab",
                   "--format","{{.Endpoints.docker.Host}}"],text=True).strip() != "unix://"+str(socket)):
        raise ValueError("Motor fora do laboratório")
    oracle = Path("fixtures/qa/casos.py").read_bytes()
    if hashlib.sha256(oracle).hexdigest() != QA:
        raise ValueError("Oráculo QA divergente")
    if code == "HF01":
        extra = Path("fixtures/qa/emergencia.py").read_bytes()
        if hashlib.sha256(extra).hexdigest() != "6f1db61c0deb949b8efefffadfcba9bd1ea50c5ff8cec6c3c6d098a4a84d5378":
            raise ValueError("Oráculo emergencial divergente")
        oracle = oracle.replace(b"resultado = unittest.", extra + b"\nresultado = unittest.")
    command = [
        "docker", "--context", "colima-forgeia-lab", "run", "--pull=never", "--rm", "-i",
        "--network=none", "--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges",
        "--cpus=0.5", "--memory=96m", "--memory-swap=96m", "--pids-limit=24",
        "--tmpfs=/work:rw,noexec,nosuid,nodev,size=2m,mode=1777", "--workdir=/work",
        "--user=10001:10001", IMAGE, "timeout", "-k", "1s", "10s",
        "python", "-I", "-B", "-c", BOOT, code]
    result = subprocess.run(command, input=json.dumps(dict(files, **{"casos.py": oracle.decode()})),
                            text=True, capture_output=True, timeout=30)
    log = result.stdout + result.stderr
    expected = {"D01": 8, "D02": 12, "HF01": 10}[code]
    if (result.returncode not in (0, 1) or f"Ran {expected} tests" not in log
            or (result.returncode == 1 and "FAILED (failures=" not in log)):
        raise RuntimeError("Ensaio inconclusivo\n" + log)
    return dict(aprovado=result.returncode == 0, relatorio=log, imagem=IMAGE,
                oraculo=hashlib.sha256(oracle).hexdigest(), limites=command[7:command.index(IMAGE)])
