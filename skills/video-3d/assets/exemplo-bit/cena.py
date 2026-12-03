"""Exemplo completo: um robozinho de vinil acorda, percebe a câmera, se assusta, pula e acena. 5 s a 30 fps.

Ordem de cada ação: olhos primeiro, corpo 4 quadros depois, antena por último (ela é simulada como mola).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import estudio as E, movimento as M, pecas as P
from kit.movimento import entra, sai, trilha

FPS, N = 30, 150
FORMATO = (1080, 1920)

# marcos em quadros; o som.py lê os mesmos
T = dict(pisca1=8, pisca2=15, liga=22, olho=32, aberto=37, sobe=36, pisca=45, nota=51, vira=54, susto=64,
         abaixa=65, salta=71, pousa=85, feliz=92, acena=95, solta=142)

PX = 0.1  # 1 pixel do desenho oficial 20x20 = 0,1 unidade
LW, LD, LH, ESTUFA, LZ = 14 * PX, 1.08, 12 * PX, 0.045, 0.2 + 6 * PX  # corpo


# ------------------------------------------------------------------ cena
def montar():
    E.limpar()
    E.fundo("#F2ECDF")
    o = dict(luz=E.Luzes("claro"), cam=E.camera(pos=(0, -6.5, 1.7), alvo=(0.06, 0, 1.0), foco=(0, -0.55, 0.85)))
    borracha, moldura = E.material("borracha", "#2A2840", "borracha"), E.material("moldura", "#6455D6", "plastico", aspereza=0.3, verniz=0.3, verniz_aspereza=0.1)
    raiz = o["raiz"] = P.grupo("bit", graus=(0, 0, -15))

    # corpo com a tela embutida
    corpo = P.caixa("corpo", (LW, LD, LH), 0.2, E.material("vinil", "#8E7DFF", "vinil"), (0, 0, LZ), raiz, n=56, estufa=ESTUFA)
    fy = P.frente((LW, LD, LH), ESTUFA)
    sw, sh, sr, py = 10 * PX + 0.04, 6 * PX + 0.04, 0.12, -LD / 2 + 0.06
    P.furar(corpo, P.placa("corte", P.retangulo(sw, sh, sr), -1.0, -LD / 2 + 0.07, None, (0, 0, LZ), raiz))
    P.placa("painel", P.retangulo(sw, sh, sr), py, py + 0.03, E.material("painel", "#05040C", "fosco", aspereza=0.5), (0, 0, LZ), raiz)
    P.tubo("moldura", [(x, fy(x, z) + 0.003, z) for x, z in P.retangulo(sw + 0.012, sh + 0.012, sr, 14)], 0.021, moldura, (0, 0, LZ), raiz, fechado=True)
    o["rosto"] = P.PainelLed("led", 10, 6, PX, E.luminoso(), dict(branco=("#FFFFFF", 2.4), lima=("#C6F24E", 2.2), rosa=("#FF8FB1", 2.0)),
                             (0, py - 0.012, LZ), raiz, sem={(0, 0), (9, 0), (0, 5), (9, 5)})
    o["rosto"].mostrar(None, olhos([1, 2, 3]))
    P.visor("vidro", sw, sh, fy, E.vidro_fino(), (0, 0, LZ), raiz)

    # pés e braços, com o pivô no ombro
    for s in (-1, 1):
        P.caixa(f"pe_{s}", (0.3, 0.5, 0.24), 0.085, borracha, (s * 0.35, -0.06, 0.12), raiz, n=18, estufa=0.01)
        ombro = o["ombro", s] = P.grupo(f"ombro_{s}", (s * (LW / 2 + ESTUFA + 0.075), -0.08, LZ + 0.08), (0, -8 * s, 0), raiz)
        o["estica", s] = P.esticavel(P.caixa(f"braco_{s}", (0.21, 0.3, 0.44), 0.1, borracha, (0, 0, -0.12), ombro, n=18, estufa=0.008), 0.22, 0.1)

    # antena: a base fica presa no corpo, só a haste e a cruz balançam
    topo = (0, 0, LZ + LH / 2 + ESTUFA - 0.02)
    P.caixa("base_antena", (0.28, 0.28, 0.07), 0.033, moldura, (0, 0, topo[2] + 0.015), raiz, n=14)
    ant = o["antena"] = P.grupo("antena", topo, (-3, 6, 0), raiz)
    P.caixa("haste", (0.11, 0.11, 0.26), 0.05, E.material("haste", "#15142B", "plastico", aspereza=0.25, verniz_aspereza=0.1), (0, 0, 0.11), ant, n=12)
    lima = E.material("antena", "#BDE83C", "plastico", "#C6F24E", 0.2, aspereza=0.3, verniz=0.35, verniz_aspereza=0.1)
    for i, t in enumerate(((0.4, 0.2, 0.115), (0.2, 0.4, 0.115), (0.2, 0.2, 0.31))):
        P.caixa(f"cruz_{i}", t, 0.03, lima, (0, 0, 0.365), ant, n=14)
    o["aceso"], o["brilho"] = E.entrada(lima, "Emission Strength"), E.luz_ponto("brilho_antena", (0, -0.1, 0.62), 2.0, E.cor("#C6F24E"), pai=ant)
    o["balanco"] = antena()
    return o


# ------------------------------------------------------------------ rosto
def olhos(linhas, dx=0, largo=False, k=1.0):
    return {(x + dx, y): ("branco", k) for x in ((1, 2, 3, 6, 7, 8) if largo else (2, 3, 6, 7)) for y in linhas}


FELIZ = {p: ("lima", 1.0) for p in [(1, 3), (2, 2), (3, 3), (6, 3), (7, 2), (8, 3)]}
ROSTOS = [
    (-99, {}),
    (T["olho"] - 5, olhos([3], -1, k=0.35)), (T["olho"] - 3, {}),                       # primeira tentativa de ligar
    (T["olho"], olhos([3], -1)), (T["olho"] + 3, olhos([2, 3], -1)), (T["aberto"], olhos([1, 2, 3], -1)),
    (T["pisca"], olhos([3], -1)), (T["pisca"] + 2, olhos([1, 2, 3], -1)),
    (T["nota"] - 1, olhos([1, 2, 3])), (T["nota"], olhos([1, 2, 3], 1)),                # olha para a câmera antes de virar
    (T["vira"] + 5, olhos([1, 2, 3])),
    (T["susto"], olhos([1, 2, 3], largo=True)),
    (T["pousa"], olhos([3], largo=True)), (T["pousa"] + 4, olhos([1, 2, 3])),           # aperta os olhos no impacto
    (T["feliz"], FELIZ), (T["feliz"] + 4, {**FELIZ, (1, 4): ("rosa", 1.0), (8, 4): ("rosa", 1.0)}),
]


# ------------------------------------------------------------------ corpo
def aceno(f):
    return M.vaivem(f, T["acena"] + 7, T["solta"] + 4)


def corpo(f):
    """Altura do pulo, altura relativa do corpo e rotação em graus."""
    dorme = trilha(f, [(T["sobe"], 1), (T["sobe"] + 9, 0)])
    alt = trilha(f, [(T["sobe"] - 4, 0.93), (T["sobe"], 0.905), (T["sobe"] + 6, 1.05, sai), (T["sobe"] + 13, 1.0)]
                 + M.estica_pulo(T["abaixa"], T["salta"], T["pousa"]))
    alt += dorme * M.respira(f) + M.mola(f, T["pousa"] + 11, -0.022) + M.mola(f, T["sobe"] + 13, -0.018)
    alt += 0.011 * aceno(f - 4) ** 2 + trilha(f, [(T["acena"], 0), (T["acena"] + 12, 1)]) * M.respira(f, 0.005, 1.2)
    rx = trilha(f, [(T["sobe"] - 1, 5.5), (T["sobe"] + 6, -3, sai), (T["sobe"] + 13, 0), (T["susto"], 0), (T["salta"] - 2, 5, sai),
                    (T["salta"] + 4, -2.5), (T["pousa"], -1), (T["pousa"] + 3, 4, sai), (T["pousa"] + 10, 0)])
    ry = trilha(f, [(0, 2.0), (T["sobe"], 2.0), (T["sobe"] + 8, 0), (T["acena"] - 2, 0), (T["acena"] + 6, -3.2, sai)]) + 2.2 * aceno(f - 3)
    rz = trilha(f, [(T["vira"] - 3, -33), (T["vira"], -35), (T["vira"] + 7, -13, sai), (T["vira"] + 12, -15)]) + 1.6 * aceno(f - 5)
    return M.pulo(f, T["salta"], T["pousa"], 0.52), alt, rx, ry, rz


def bracos(f):
    """Ângulo (graus, -8 é para baixo) e quanto estica cada braço."""
    juntos = [(T["sobe"], -3), (T["sobe"] + 6, -24, sai), (T["sobe"] + 13, -8), (T["abaixa"], -8), (T["salta"], 14, sai),
              (T["salta"] + 6, -118, sai), (T["pousa"] - 4, -126), (T["pousa"] + 3, -18)]
    esq = trilha(f, juntos + [(T["pousa"] + 8, -30, sai), (T["pousa"] + 15, -8)]) + 4 * aceno(f - 4)
    dir_ = trilha(f, juntos + [(T["acena"] - 3, 10), (T["acena"] + 6, -166, sai), (T["acena"] + 10, -150)]) + 21 * aceno(f)
    voo = trilha(f, [(T["salta"], 0), (T["salta"] + 5, 0.55, sai), (T["pousa"], 0.45), (T["pousa"] + 4, 0)])
    return {-1: (esq, voo), 1: (dir_, max(voo, trilha(f, [(T["acena"], 0), (T["acena"] + 6, 1.12, sai), (T["acena"] + 11, 1.0)])))}


def antena():
    """Dobrada enquanto dorme, levanta quando liga, e o corpo a empurra o tempo todo."""
    de_pe = lambda f: trilha(f, [(T["liga"], 0), (T["liga"] + 3, 1)])
    ac = lambda f, i: M.aceleracao(lambda q: corpo(q)[i], f)
    sobe = lambda f: max(-60, min(60, ac(f, 0) + 0.9 * ac(f, 1))) * 14
    x = M.pendurado(lambda f: 13 - 16 * de_pe(f), lambda f: -0.8 * ac(f, 2) + 0.7 * sobe(f), N)
    y = M.pendurado(lambda f: 27 - 21 * de_pe(f), lambda f: -0.8 * ac(f, 3) + 0.12 * ac(f, 4) + sobe(f), N)
    return x, y


# ------------------------------------------------------------------ um quadro
def animar(f, o, g):
    z, alt, *rot = corpo(f)
    g.pose(o["raiz"], (0, 0, z), rot, alt)
    for s, (ang, est) in bracos(f).items():
        g.pose(o["ombro", s], graus=(0, ang * s, 0))
        g(o["estica", s], "value", est)
    g.pose(o["antena"], graus=(o["balanco"][0][f], o["balanco"][1][f], 0))

    # antena falha duas vezes e liga; o estúdio acende junto com os olhos
    b = trilha(f, [(T["pisca1"] - 1, 0), (T["pisca1"], 5), (T["pisca1"] + 3, 0.2), (T["pisca2"] - 1, 0.1), (T["pisca2"], 6), (T["pisca2"] + 2, 0.4),
                   (T["liga"] - 1, 0.3), (T["liga"] + 1, 11), (T["liga"] + 8, 6), (T["sobe"] + 4, 5), (T["sobe"] + 18, 1), (T["susto"], 1),
                   (T["susto"] + 2, 4), (T["susto"] + 14, 1), (T["feliz"], 1), (T["feliz"] + 3, 3), (T["feliz"] + 14, 1)])
    g(o["aceso"], "default_value", 0.2 * b)
    g(o["brilho"].data, "energy", 2.0 * b)
    o["luz"].nivel(g, trilha(f, [(T["olho"], 0.2), (T["sobe"] + 2, 0.34), (T["sobe"] + 14, 1.0)]), tom="#D6CEF4")
    o["rosto"].mostrar(g, M.escolhe(f, ROSTOS), M.escolhe(f - 1, ROSTOS))

    # câmera: chega perto por curiosidade, abre para o pulo caber, aproxima de novo no aceno
    cy = trilha(f, [(-2, -6.75), (T["susto"], -6.35), (T["salta"] + 6, -6.75), (T["pousa"] + 8, -6.6), (N + 2, -6.3)])
    cz = trilha(f, [(-2, 1.55), (T["susto"], 1.66), (N + 2, 1.72)])
    az = trilha(f, [(0, 0.95), (T["abaixa"] + 4, 1.0), (T["salta"] + 8, 1.16), (T["pousa"] + 2, 0.99), (T["pousa"] + 12, 1.02)])
    g.camera(o["cam"], (0, cy, cz), (0.06, 0, az + M.mola(f, T["pousa"], 0.022, 7, 9)), foco=(0, -0.55, 0.85 + 0.6 * z))


E.rodar(montar, animar, N, FPS, FORMATO)
