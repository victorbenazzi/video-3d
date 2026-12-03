"""Movimento: curvas, mola, pulo e câmera. Tudo é função do quadro f; nada aqui depende do Blender."""
import math

FPS = 30


# ------------------------------------------------------------------ curvas: valor de 0 a 1 em função de 0 a 1
def suave(u):
    """Acelera e freia."""
    return u * u * (3 - 2 * u)


def sai(u):
    """Começa rápido e freia: reação, chegada."""
    return 1 - (1 - u) ** 3


def entra(u):
    """Começa devagar e dispara: salto, queda."""
    return u ** 2.2


def passa(u):
    """Passa um pouco do ponto e volta: encaixe de cartão, de logo, de peça."""
    return 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2


def trilha(f, pts):
    """Linha do tempo de um valor: [(quadro, valor), (quadro, valor, curva até ele), ...]. Sem curva usa suave."""
    if f <= pts[0][0]:
        return pts[0][1]
    for a, b in zip(pts, pts[1:]):
        if f <= b[0]:
            u = (f - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 1.0
            return a[1] + (b[1] - a[1]) * (b[2] if len(b) > 2 else suave)(u)
    return pts[-1][1]


def escolhe(f, lista):
    """Valor em degraus: [(quadro, desenho), ...]. Para rosto, texto, qualquer coisa que troca sem transição."""
    return [v for q, v in lista if f >= q][-1]


# ------------------------------------------------------------------ peso
def mola(f, f0, amp, hz=3.2, queda=6.0):
    """Sobra amortecida a partir de f0: some ao valor depois de toda chegada forte."""
    t = (f - f0) / FPS
    return 0.0 if t < 0 else amp * math.exp(-queda * t) * math.sin(2 * math.pi * hz * t)


def pulo(f, salta, pousa, altura):
    """Altura numa parábola, como a gravidade faz."""
    u = (f - salta) / (pousa - salta)
    return 4 * altura * u * (1 - u) if 0 < u < 1 else 0.0


def estica_pulo(abaixa, salta, pousa, forca=1.0):
    """Trechos de altura do corpo num pulo: abaixa, dispara, estica no ar, amassa no pouso e acomoda.
    Junte com os seus numa trilha: trilha(f, [...antes...] + estica_pulo(65, 71, 85))."""
    k = lambda v: 1 + (v - 1) * forca
    return [(abaixa, 1.0), (salta - 2, k(0.80), sai), (salta + 1, k(1.16), entra), (salta + 7, 1.0),
            (pousa - 1, k(1.09)), (pousa + 2, k(0.78), sai), (pousa + 7, k(1.06)), (pousa + 11, 1.0)]


def vaivem(f, ini, fim, hz=2.3, entrada=5, saida=12):
    """Oscila de -1 a 1 entre ini e fim, entrando e saindo aos poucos: aceno, balanço, dança."""
    env = trilha(f, [(ini, 0), (ini + entrada, 1), (fim - saida, 1), (fim, 0)])
    return env * math.sin(2 * math.pi * hz * (f - ini) / FPS)


def respira(f, amp=0.012, periodo=1.5):
    """Vida em quem está parado. Some à altura do corpo."""
    return amp * math.sin(2 * math.pi * f / FPS / periodo)


def aceleracao(fn, f, h=0.5):
    """Segunda derivada de fn(f), por segundo ao quadrado."""
    return (fn(f - h) - 2 * fn(f) + fn(f + h)) * (FPS / h) ** 2


def pendurado(alvo, forca, n, hz=3.4, amortece=0.17, pad=2, passos=8):
    """Peça solta (antena, orelha, rabo, corrente): mola simulada que chega atrasada e passa do ponto.
    alvo(f) = posição de repouso; forca(f) = empurrão do corpo. Devolve {quadro: valor}."""
    k, c, dt = (2 * math.pi * hz) ** 2, 2 * amortece * 2 * math.pi * hz, 1 / FPS / passos
    x, v, res = alvo(-pad), 0.0, {}
    for i in range(-pad * passos, (n + pad) * passos + 1):
        f = i / passos
        if i % passos == 0:
            res[i // passos] = x
        v += (-k * (x - alvo(f)) - c * v + forca(f)) * dt
        x += v * dt
    return res


# ------------------------------------------------------------------ câmera
def viva(f, amp=0.012, semente=0.0):
    """Deriva mínima (x, z): a câmera nunca fica totalmente parada. Some à posição, não ao alvo."""
    t = f / FPS + semente
    return (amp * (math.sin(0.9 * t) + 0.5 * math.sin(2.1 * t + 1.3)), amp * (math.sin(0.7 * t + 2.0) + 0.5 * math.sin(1.7 * t)))


def orbita(graus, raio, altura, centro=(0, 0)):
    """Posição em volta do centro; 0 graus é de frente. Anime os graus com trilha()."""
    a = math.radians(graus)
    return (centro[0] + raio * math.sin(a), centro[1] - raio * math.cos(a), altura)


def chicote(f, f0, de, para, dur=7):
    """Troca muito rápida de posição ou alvo (tuplas). O borrão do render esconde o corte: troque a cena no meio, em f0 + dur/2."""
    u = trilha(f, [(f0, 0.0), (f0 + dur, 1.0)])
    return tuple(a + (b - a) * u for a, b in zip(de, para))
