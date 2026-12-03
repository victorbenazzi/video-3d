"""Som preso aos marcos da cena. Uso: python3 som.py saida.wav

Efeitos prontos (grátis): clique, bipe, pop, liga, tela, sopro, sopro_forte, susto, abaixa, salta, impacto, feliz, logo
"""
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from kit.sintese import Mesa

m = Mesa(AQUI / "cena.py")
T = m.T
m.efeito("abaixa", T["abaixa"])
m.efeito("salta", T["salta"] - 0.03)
m.efeito("impacto", T["pousa"])
m.efeito("clique", T["olha"])
m.sala()
# depois da sala, voz e música (arquivos em sons/):
# m.arquivo(AQUI / "sons/voz.mp3", 0.5)
# m.musica(AQUI / "sons/trilha.mp3", alinhar=(12.4, T["pousa"]), baixa=[(0.5, 2.8)])   # 12.4 = momento forte da música
m.gravar(sys.argv[1])
