"""NOME DO VÍDEO: uma frase com a história. Roteiro em roteiro.md.

Protagonista com ~2 unidades de altura, apoiado em z=0, olhando para -Y.
Troque as peças, os marcos e as curvas; mantenha a estrutura montar / animar / rodar.
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from kit import estudio as E, movimento as M, pecas as P
from kit.movimento import entra, passa, sai, trilha

FPS, N = 30, 90
FORMATO = (1080, 1920)

# marcos em quadros; o som.py lê os mesmos, então mexer aqui mexe na imagem e no som
T = dict(abaixa=18, salta=24, pousa=38, olha=52)


def montar():
    """Cria tudo parado. --parado mostra exatamente isto."""
    E.limpar()
    E.fundo("#EFEAE2")
    o = dict(luz=E.Luzes("claro"), cam=E.camera(pos=(0, -6.5, 1.7), alvo=(0, 0, 0.95), foco=(0, -0.55, 0.9)))
    raiz = o["raiz"] = P.grupo("protagonista", graus=(0, 0, -12))
    P.caixa("corpo", (1.2, 1.0, 1.5), 0.45, E.material("corpo", "#FF6B4A", "vinil"), (0, 0, 0.75), raiz, n=40, estufa=0.04)
    o["olhos"] = P.grupo("olhos", (0, -0.5, 0.95), pai=raiz)
    for s in (-1, 1):
        P.esfera(f"olho_{s}", (0.085, 0.05, 0.12), E.material("olho", "#1A1A22", "ceramica"), (s * 0.24, 0, 0), o["olhos"])
    return o


def animar(f, o, g):
    """Chamado para cada quadro f (0 a N-1, com 2 de sobra nas pontas). Grave tudo o que se mexe com g()."""
    alt = trilha(f, M.estica_pulo(T["abaixa"], T["salta"], T["pousa"])) + M.respira(f) + M.mola(f, T["pousa"] + 11, -0.02)
    z = M.pulo(f, T["salta"], T["pousa"], 0.5)
    vira = trilha(f, [(T["olha"] + 4, -12), (T["olha"] + 14, 8, sai)])           # o corpo segue os olhos 4 quadros depois
    g.pose(o["raiz"], (0, 0, z), (0, 0, vira), alt)

    pisca = trilha(f, [(10, 1), (12, 0.1), (14, 1), (T["pousa"], 1), (T["pousa"] + 2, 0.25), (T["pousa"] + 7, 1)])
    dx = trilha(f, [(T["olha"], 0), (T["olha"] + 3, 0.07, sai), (T["olha"] + 16, 0.02)])
    g(o["olhos"], "location", (dx, -0.5, 0.95))
    g(o["olhos"], "scale", (1, 1, pisca))

    vx, vz = M.viva(f)
    y = trilha(f, [(0, -7.2), (T["olha"], -6.8), (N, -6.2)])                     # aproxima aos poucos: atenção no rosto
    g.camera(o["cam"], (vx, y, 1.7 + vz), (0, 0, 0.95 + 0.25 * z + M.mola(f, T["pousa"], 0.02, 7, 9)), foco=(0, -0.55, 0.9 + z))


E.rodar(montar, animar, N, FPS, FORMATO)
