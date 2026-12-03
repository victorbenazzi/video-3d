# Luz, material e cor

Leia junto com a modelagem, antes da imagem parada.

## Luz

`E.Luzes("claro")` e `E.Luzes("escuro")` montam o estúdio completo:

- **Principal**: grande e macia, alta, de um lado. Desenha a forma.
- **Preenchimento**: fraca, do outro lado, só para a sombra não ficar preta. Perto de um décimo da principal.
- **Contornos**: duas por trás, separam o protagonista do fundo.
- **Luz do fundo** (só no claro): deixa o fundo um pouco mais claro que o chão.

Regras para ajustar:

- Sombra dura demais: aumente o tamanho da luz, não mexa na força.
- Imagem chapada: diminua o preenchimento.
- Protagonista sumindo no fundo: contorno mais forte, ou fundo com outro valor de claro e escuro.
- Reflexo retangular estranho em vidro ou metal: é a luz refletida. Gire a peça alguns graus ou mude a luz de lugar.
- Noite não é luz mais fraca, é luz com outra cor. `luz.nivel(g, v, tom="#D6CEF4")` escurece puxando para a cor da marca. Sem tingir, o creme escuro vira marrom; tingindo demais, vira filtro azul.

## Material

| Tipo em `E.material` | Parece | Bom para |
|---|---|---|
| `vinil` | boneco colecionável, reflexo largo e macio | personagem; é o padrão |
| `borracha` | fosco com leve brilho | braços, pés, botões, pneus |
| `plastico` | brilhante, limpo | logo, texto, peças pequenas |
| `ceramica` | muito lisa, reflexo nítido | olhos, louça, porcelana |
| `metal` | reflete o estúdio | tampa, anel; a cor hexadecimal é a do reflexo |
| `fosco` | papel, parede | fundo, painel apagado |

Mais: `E.vidro` (grosso, distorce), `E.vidro_fino` (película na frente de tela, sem ruído), `E.degrade` (miolo aceso), `E.luminoso` (LEDs que mudam de cor um a um).

Todo plástico do mundo real tem textura fina. O kit já põe nos tipos `vinil` e `borracha`; sem ela o objeto parece digital.

## Cor da marca

- `E.cor("#8B7CFF")` converte certo. Não passe RGB de 0 a 255 nem o hexadecimal dividido por 255: sai lavado.
- O render usa Khronos PBR Neutral, que preserva a cor. AgX e Filmic são bonitos em paisagem e erram a cor de marca.
- Mesmo assim a luz quente muda um pouco o tom. Compare com o oficial e corrija no material: no Bit, `#8B7CFF` pediu `#8E7DFF`.
- Branco estourado é defeito. Se sumiu a sombra de um objeto branco, baixe a luz do fundo ou use `#F4F4F6` em vez de branco puro.

## Luz própria (LED, tela, logo aceso)

- Força 2 a 2,5 para pontos pequenos brancos ou claros.
- Superfície grande com cor saturada: 1 a 1,5. Acima disso a cor lava, laranja vira rosa claro. Testado.
- O halo vem do `brilho` em `E.rodar`. Para logo aceso com força baixa, use `brilho=0.5, limiar=0.7`.
- Ponha uma `E.luz_ponto` da mesma cor perto, para o corpo receber o reflexo. É o que convence que aquilo acende.
- Ao apagar, deixe no máximo um resto de 1,5% por um quadro. Mais que isso vira rastro cinza.

## Vidro

Vidro só parece vidro com algo para refletir e distorcer.

- Fundo quase preto com um halo da cor da marca atrás: `E.luz_area` atrás do objeto, virada para o fundo.
- Parede grossa e borda arredondada. A distorção da borda é o efeito.
- Em fundo claro e liso parece plástico. Se o fundo precisar ser claro, ponha líquido colorido dentro ou objetos atrás.

**Logo de vidro aceso**, receita testada com SVG de duas formas:

```python
E.fundo("#0C0A14", aspereza=0.8)
P.svg("casca", logo, 1.7, 0.42, 0.09, E.vidro("vidro", "#FFF6F0"), pai=raiz)
miolo = E.degrade("miolo", ["#FF5A3C", "#FFC24A"])
P.svg("miolo", logo, 1.7, 0.10, 0.02, miolo, pai=raiz, encolhe=0.08)
E.luz_area("halo", (0, 1.2, 1.4), (0, 4.5, 1.6), (1.6, 1.6), 260, E.cor("#FF6A3A")[:3])
aceso = E.entrada(miolo, "Strength")     # anime: falha, acende, estabiliza em 1,2
```

O degradê é por forma do SVG, não pelo logo inteiro. Para atravessar o logo, use uma cor por forma.

## Fundo

`E.fundo(hex)` faz chão e parede sem linha de horizonte. Se der para ver uma faixa de outra cor no chão escuro, baixe os contornos ou a câmera.

Com `--transparente` a sombra fica preservada e a cor do fundo pode ser trocada depois, sem refazer o 3D. O brilho em volta das luzes não sai nesse modo, e luz que o fundo refletiria no personagem também não. Vidro incolor deixa ver o fundo novo, mas líquido e vidro colorido perdem a cor: nesses casos renderize já com o fundo certo. Bom para personagem e objeto opaco em fundo liso, ruim para logo aceso.
