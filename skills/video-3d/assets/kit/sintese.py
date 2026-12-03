"""Som: efeitos sintetizados em Python puro (grátis) e arquivos prontos, presos aos marcos da cena.

python3 kit/sintese.py musica.mp3   mostra os momentos em que a música mais cresce, para alinhar com o impacto
"""
import array
import math
import random
import re
import subprocess
import sys
import wave
from pathlib import Path

SR = 48000


# ------------------------------------------------------------------ geradores
def tom(f0, f1, dur, queda, harm=(1.0,), ataque=0.004):
    """Nota que desliza de f0 a f1 Hz e some."""
    fase = [0.0]

    def fn(t):
        fase[0] += 2 * math.pi * f0 * (f1 / f0) ** (t / dur) / SR
        env = min(1, t / ataque) * math.exp(-queda * t) * min(1, (dur - t) / 0.01)
        return env * sum(a * math.sin(fase[0] * (k + 1)) for k, a in enumerate(harm))
    return fn


def ruido(dur, c0, c1, forma, rnd=random.Random(7)):
    """Sopro ou atrito: ruído filtrado que varre de c0 a c1 Hz."""
    st = [0.0, 0.0]

    def fn(t):
        u = t / dur
        g = 2 * math.sin(math.pi * min(0.2, c0 * (c1 / c0) ** u / SR))
        st[0] += g * st[1]
        st[1] += g * (rnd.uniform(-1, 1) - st[0] - 0.9 * st[1])
        return st[1] * forma(u)
    return fn


sino = lambda u: math.sin(math.pi * min(1, u)) ** 2   # cresce e some
soco = lambda u: (1 - u) ** 3                         # começa no máximo

# nome: lista de (atraso, duração, gerador, ganho)
EFEITOS = dict(
    clique=lambda: [(0, 0.035, tom(2600, 2100, 0.035, 90), 0.16)],
    bipe=lambda: [(0, 0.09, tom(1250, 1180, 0.09, 30, (1, 0.35, 0.2)), 0.22)],
    pop=lambda: [(0, 0.11, tom(420, 1150, 0.11, 22, (1, 0.2), 0.002), 0.34)],
    liga=lambda: [(0, 0.5, tom(1480, 1480, 0.5, 8, (1, 0.25, 0.12)), 0.26), (0.05, 0.5, tom(2217, 2217, 0.5, 8, (1, 0.15)), 0.18)],
    tela=lambda: [(0, 0.36, tom(190, 760, 0.36, 4, (1, 0.5, 0.25, 0.12), 0.03), 0.17)],
    sopro=lambda: [(0, 0.26, ruido(0.26, 500, 1300, sino), 0.22)],
    sopro_forte=lambda: [(0, 0.4, ruido(0.4, 500, 2600, sino), 0.30)],
    susto=lambda: [(0, 0.2, tom(700, 1500, 0.2, 13, (1, 0.5, 0.25)), 0.30)],
    abaixa=lambda: [(0, 0.2, tom(330, 170, 0.2, 7, (1, 0.3), 0.02), 0.22)],
    salta=lambda: [(0, 0.36, tom(230, 820, 0.36, 5, (1, 0.35, 0.1), 0.015), 0.24), (0, 0.4, ruido(0.4, 500, 2600, sino), 0.30)],
    impacto=lambda: [(0, 0.3, tom(150, 52, 0.3, 13, (1, 0.35), 0.002), 0.85), (0, 0.1, ruido(0.1, 2200, 400, soco), 0.55),
                     (0.07, 0.22, tom(190, 330, 0.22, 12, (1, 0.25), 0.01), 0.16)],
    feliz=lambda: [(i * 0.065, 0.7, tom(f, f, 0.7, 6.5, (1, 0.3, 0.12)), 0.21) for i, f in enumerate((784, 988, 1175, 1568))],
    logo=lambda: [(0, 1.6, tom(98, 98, 1.6, 2.2, (1, 0.4, 0.15), 0.01), 0.5)]
    + [(0.03 * i, 1.5, tom(f, f, 1.5, 2.6, (1, 0.22, 0.08), 0.01), 0.17) for i, f in enumerate((392, 587, 784, 1175))],
)


def ler(arquivo):
    """Qualquer áudio em estéreo de 48 kHz, de -1 a 1, alternando esquerda e direita."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arquivo), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True)
    if p.returncode:
        sys.exit(f"não consegui ler {arquivo}: {p.stderr.decode().strip()}")
    a = array.array("f")
    a.frombytes(p.stdout)
    return a


def momentos(arquivo, quantos=5, janela=0.05):
    """Instantes (segundo, força) em que o volume mais cresce: candidatos a impacto, virada e batida final."""
    a, n = ler(arquivo), int(SR * janela) * 2
    v = [math.sqrt(sum(x * x for x in a[i:i + n:7]) / (n / 7)) for i in range(0, len(a) - n, n)]
    meio = int(0.4 / janela)
    sobe = [sum(v[i:i + meio]) / meio - sum(v[max(0, i - meio):i]) / meio + 0.5 * (v[i] - v[i - 1]) for i in range(1, max(1, len(v) - meio))]
    out = []
    for s, i in sorted(((s, i + 1) for i, s in enumerate(sobe)), reverse=True):
        if all(abs(i * janela - t) > 0.4 for t, _ in out):
            out.append((round(i * janela, 2), round(s, 3)))
        if len(out) == quantos:
            break
    return out


# ------------------------------------------------------------------ mesa de som
class Mesa:
    """Lê T, FPS e N direto da cena: mudou o movimento, o som acompanha. Todos os tempos são em segundos."""

    def __init__(self, cena):
        src = Path(cena).read_text()
        self.fps, self.n = map(int, re.search(r"^FPS, N = (\d+), (\d+)", src, re.M).groups())
        self.T = {k: int(v) / self.fps for k, v in re.findall(r"(\w+)=(\d+)", re.search(r"^T = dict\((.*?)\)", src, re.S | re.M).group(1))}
        self.dur = self.n / self.fps
        self.l = [0.0] * int(SR * self.dur)
        self.r = self.l[:]

    def por(self, t0, dur, fn, ganho, pan=0.0):
        """pan: -1 esquerda, 0 centro, 1 direita."""
        i0, gl, gr = int(t0 * SR), ganho * min(1, 1 - pan), ganho * min(1, 1 + pan)
        for i in range(int(dur * SR)):
            v = fn(i / SR)
            if 0 <= i0 + i < len(self.l):
                self.l[i0 + i] += gl * v
                self.r[i0 + i] += gr * v

    def efeito(self, nome, t0, ganho=1.0, pan=0.0):
        for atraso, dur, fn, g in EFEITOS[nome]():
            self.por(t0 + atraso, dur, fn, g * ganho, pan)

    def sala(self, ganho=1.0):
        """Ecos curtos que dão corpo aos efeitos. Chame antes de pôr voz e música, que já vêm com o próprio ambiente."""
        for d, g in ((0.031, 0.16), (0.053, 0.11), (0.089, 0.07)):
            k = int(d * SR)
            for c in (self.l, self.r):
                for i in range(len(c) - 1, k - 1, -1):
                    c[i] += g * ganho * c[i - k]

    def arquivo(self, nome, t0, ganho=1.0, corta=0.0, entrada=0.005, saida=0.03, baixa=(), para=0.3):
        """Toca um arquivo em t0. corta pula o começo dele. baixa=[(ini, fim)] reduz o volume para `para` nesses trechos do vídeo."""
        a = ler(nome)[int(corta * SR) * 2:]
        i0, n = int(t0 * SR), len(a) // 2
        fim = min(n, len(self.l) - i0)

        def nivel(t):
            v = 1.0
            for ini, f in baixa:  # 0,15 s de rampa dos dois lados
                v = min(v, 1 - (1 - para) * max(0.0, min(1.0, (t - ini) / 0.15 + 1, (f - t) / 0.15 + 1)))
            return v
        k = 1.0
        for i in range(max(0, -i0), fim):
            if baixa and i % 64 == 0:
                k = nivel((i0 + i) / SR)
            g = ganho * k * min(1, i / SR / entrada, (fim - i) / SR / saida)
            self.l[i0 + i] += g * a[2 * i]
            self.r[i0 + i] += g * a[2 * i + 1]

    def musica(self, nome, alinhar, ganho=0.35, **k):
        """alinhar=(segundo da música, segundo do vídeo): a explosão da trilha cai junto com a da tela. Sobras são cortadas."""
        m, v = alinhar
        self.arquivo(nome, max(0.0, v - m), ganho, corta=max(0.0, m - v), **{"entrada": 0.05, "saida": 0.4, **k})

    def gravar(self, saida):
        pico = max(1e-6, max(map(abs, self.l)), max(map(abs, self.r)))
        fim = int(0.12 * SR)
        n, out = len(self.l), array.array("h")
        for i in range(n):
            g = 0.9 / pico * min(1, (n - i) / fim) * 32767
            out.append(int(self.l[i] * g))
            out.append(int(self.r[i] * g))
        with wave.open(str(saida), "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(out.tobytes())
        print(f"som: {self.dur:.2f}s em {saida}")


if __name__ == "__main__":
    for t, f in momentos(sys.argv[1]):
        print(f"{t:7.2f}s  força {f}")
