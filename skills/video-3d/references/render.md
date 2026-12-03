# Render final

Só depois da prévia aprovada, com som. Render em alta serve para entregar, não para descobrir se a cena ficou boa.

## Precisa mesmo de nuvem?

A prévia (24 amostras, 432x768) já parece boa no celular, porque o redutor de ruído limpa quase tudo. O final ganha nitidez nas bordas, textura do material e luzes sem manchas em movimento. Dá para ver em tela grande, em site e quando a pessoa pausa.

| Uso | Amostras | Tamanho |
|---|---|---|
| Story, teste, aprovação | 24 a 32 | 40% a 60% |
| Reels, TikTok, Shorts | 64 a 128 | 100% |
| Site, anúncio, telão, vidro e luz acesa | 128 a 256 | 100% |

## Onde renderizar

Meça antes de decidir: renderize um quadro final e multiplique.

```
SKILL/scripts/render.sh final VIDEO 64 75        # quadro 75 em qualidade final
```

| Onde | Medido com o exemplo do robô, Full HD | Custo |
|---|---|---|
| Este computador (Mac M1) | prévia a 3 a 5 s por quadro; em alta com 64 amostras, 49 s por quadro, umas 2 horas para 5 segundos | grátis; o computador fica ocupado |
| **Modal, 10 placas L40S** | 5 s por quadro com 192 amostras; 150 quadros em 6 minutos | US$ 0,70 por 5 segundos de vídeo |
| Colab L4 | 16 s por quadro com 256 amostras, quando há vaga | unidades do plano |
| Colab T4 | 67 s por quadro com 192 amostras | grátis ou unidades; quase 3 horas para 5 segundos |

Escolha: até uns 30 minutos no computador, faça nele. Passou disso, Modal. Colab é reserva para quem já paga e não quer outra conta.

## Modal

A pessoa cria a conta, cadastra o cartão (o plano inicial pede, e dá um crédito mensal) e faz o login no terminal dela com `modal token new`. Sugira pôr um limite de gasto no painel. Confira preço e crédito em https://modal.com/pricing, porque mudam.

```
VIDEO=/caminho/completo modal run SKILL/scripts/render_modal.py --conferir --placas 10   # conta, sem gastar
VIDEO=/caminho/completo modal run SKILL/scripts/render_modal.py --quadros 71-74          # teste
VIDEO=/caminho/completo modal run SKILL/scripts/render_modal.py --placas 10              # tudo
VIDEO=/caminho/completo modal run SKILL/scripts/render_modal.py --refazer 60-90          # só um trecho
```

1. Mostre a conta do `--conferir` e espere o ok.
2. Teste com 3 ou 4 quadros dos mais pesados. Compare um deles com a prévia.
3. Mande o resto em segundo plano. Os quadros prontos são pulados, então cair no meio não perde nada.

A primeira execução leva alguns minutos a mais, porque instala o Blender na imagem. A placa só é cobrada enquanto roda.

## Colab

`SKILL/scripts/render_colab.sh VIDEO L4 128`. Precisa do `google-colab-cli` com login. O Colab não mostra vagas nem garante placa: "Service Unavailable" significa sem máquina daquele tipo agora. O script encerra a sessão no fim. **Se o comando for interrompido, rode `colab sessions` e encerre a que sobrar**, porque ela continua gastando.

## Misturar versões

Cada pasta de quadros guarda um resumo da cena. Se a cena mudou, os scripts param e pedem `--refazer`, com a faixa. Os quadros substituídos vão para `final/antes/`.

- Mudou só uma ação: `--refazer` na faixa, com 2 quadros de folga.
- Mudou luz, material, câmera ou número de amostras: refaça tudo, senão aparece um salto.

## Montar e conferir

```
SKILL/scripts/montar.sh VIDEO final VIDEO/NOME.mp4
SKILL/scripts/folha.sh  VIDEO/final VIDEO/folha-final.png
```

Confira: todos os quadros presentes (o script recusa se faltar), duração, -14 LUFS, uma olhada na folha final ao lado da folha da prévia. Placas diferentes podem dar resultado um pouco diferente: se um quadro destoar, refaça só ele.

Guarde `cena.py`, `som.py`, `kit/` e o MP4. As pastas de quadros podem ser apagadas depois da entrega, com o ok da pessoa.

Blender no Modal, exemplo oficial: https://modal.com/docs/examples/blender_video
Manual do Cycles: https://docs.blender.org/manual/en/latest/render/cycles/index.html
