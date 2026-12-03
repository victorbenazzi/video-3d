#!/usr/bin/env python3
"""Controle de quadros: o que falta, o que ficou velho, e os números da cena.

python3 quadros.py VIDEO info                     -> N FPS LARGURA ALTURA
python3 quadros.py VIDEO falta PASTA [--quadros 60-90] [--refazer 60-90]
Pasta guarda versao.txt, um resumo da cena: se ela mudou, não mistura quadros novos com velhos sem ordem explícita.
"""
import hashlib
import re
import sys
from pathlib import Path


def info(video):
    src = (Path(video) / "cena.py").read_text()
    fps, n = map(int, re.search(r"^FPS, N = (\d+), (\d+)", src, re.M).groups())
    w, h = map(int, re.search(r"^FORMATO = \((\d+), (\d+)\)", src, re.M).groups())
    return n, fps, w, h


def versao(video, ajuste=""):
    v, s = Path(video), hashlib.sha1(ajuste.encode())
    for p in [v / "cena.py", *sorted((v / "kit").glob("*.py")), *sorted(p for p in (v / "arquivos").rglob("*") if p.is_file())]:
        s.update(p.read_bytes())
    return s.hexdigest()[:12]


def faixa(txt, n):
    if not txt:
        return list(range(1, n + 1))
    if "," in txt:
        return [int(q) for q in txt.split(",")]
    a, _, b = txt.partition("-")
    return list(range(int(a), int(b or a) + 1))


def falta(video, pasta, quadros="", refazer="", ajuste=""):
    """Lista de quadros a renderizar. Os refeitos vão para PASTA/antes, porque podem ter custado dinheiro."""
    n, pasta = info(video)[0], Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    marca, atual = pasta / "versao.txt", versao(video, ajuste)
    prontos = list(pasta.glob("[0-9]" * 4 + ".png"))
    if prontos and not refazer and marca.exists() and marca.read_text().strip() != atual:
        sys.exit(f"A cena ou o ajuste mudou depois dos {len(prontos)} quadros de {pasta}.\n"
                 f"Use --refazer 1-{n} para tudo, ou --refazer 60-90 se só esse trecho mudou.")
    if refazer:
        (pasta / "antes").mkdir(exist_ok=True)
        for q in faixa(refazer, n):
            p = pasta / f"{q:04d}.png"
            if p.exists():
                p.replace(pasta / "antes" / p.name)
    marca.write_text(atual)
    return [q for q in faixa(refazer or quadros, n) if not (pasta / f"{q:04d}.png").exists()]


if __name__ == "__main__":
    video, acao, *resto = sys.argv[1:]
    if acao == "info":
        print(*info(video))
    else:
        op = dict(zip(resto[1::2], resto[2::2]))
        print(",".join(map(str, falta(video, resto[0], op.get("--quadros", ""), op.get("--refazer", ""), op.get("--ajuste", "")))))
