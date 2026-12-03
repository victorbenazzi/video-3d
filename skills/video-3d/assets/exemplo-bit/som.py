"""Som do exemplo, só com efeitos sintetizados. Uso: python3 som.py saida.wav"""
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from kit.sintese import Mesa, ruido, sino

m = Mesa(AQUI / "cena.py")
T = m.T
m.efeito("bipe", T["pisca1"], 0.9)
m.efeito("bipe", T["pisca2"], 1.1)
m.efeito("liga", T["liga"])
m.efeito("tela", T["olho"])
m.efeito("sopro", T["sobe"])
m.efeito("clique", T["pisca"])
m.efeito("clique", T["nota"])
m.efeito("sopro", T["vira"], 0.9)
m.efeito("susto", T["susto"])
m.efeito("abaixa", T["abaixa"])
m.efeito("salta", T["salta"] - 0.03)
m.efeito("impacto", T["pousa"])
m.efeito("feliz", T["feliz"])
m.efeito("sopro", T["acena"])
t, i = T["acena"] + 7 / m.fps, 0
while t < T["solta"] - 0.15:  # um sopro por ida e volta do braço
    m.por(t, 0.2, ruido(0.2, 900 if i % 2 else 1300, 1700 if i % 2 else 900, sino), 0.13, 0.25 if i % 2 else -0.05)
    t, i = t + 0.5 / 2.3, i + 1
m.sala()
m.gravar(sys.argv[1])
