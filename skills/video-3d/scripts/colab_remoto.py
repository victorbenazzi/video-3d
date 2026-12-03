"""Roda dentro da máquina do Colab: instala o Blender e renderiza um lote da cena."""
import os
import subprocess
import sys

URL = "https://download.blender.org/release/Blender5.3/blender-5.3.0-linux-x64.tar.xz"
DIR = "/content/blender"


def sh(cmd):
    p = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for l in p.stdout:
        if any(k in l for k in ("PLACA", "QUADRO", "FIM", "Error", "Traceback")):
            print(l.rstrip(), flush=True)
    if p.wait():
        sys.exit(f"falhou: {cmd[:160]}")


if not os.path.exists(f"{DIR}/blender"):
    sh(f"mkdir -p {DIR} && curl -sSL {URL} | tar -xJ -C {DIR} --strip-components=1")
    sh("apt-get -qq update && apt-get -qq install -y libxi6 libxkbcommon0 libxxf86vm1 libxfixes3 libxrender1 libgl1 libsm6 libegl1 >/dev/null")
    sh("mkdir -p /content/cena && tar -xf /content/cena.tar -C /content/cena")
sh(f"{DIR}/blender -b --factory-startup -P /content/cena/cena.py -- {os.environ['AJUSTE']}")
sh("cd /content/quadros && tar -cf /content/lote.tar [0-9][0-9][0-9][0-9].png && rm [0-9][0-9][0-9][0-9].png")
