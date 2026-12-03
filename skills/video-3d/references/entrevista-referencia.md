# Ler uma referência

Objetivo: transformar gosto em uma ficha de texto que dá para executar. **Nada é renderizado nesta etapa.** Um render de teste por estilo gasta processamento e tokens para responder o que uma conversa responde.

A pessoa pode só anexar, só descrever, ou os dois. Se a imagem e a descrição discordarem, vale a descrição: ela diz o que a pessoa quer, a imagem só aproxima. Aponte a diferença em uma linha.

## Se não vier nada

Pedir "premium", "bonito" ou "nível Pixar" sem exemplo dá resultado genérico, porque cada pessoa imagina uma coisa. Peça uma destas, da mais útil para a menos:

1. Um vídeo ou print de algo que ela gostaria de ter feito.
2. Uma foto de objeto real com o material certo (um brinquedo, um frasco, um eletrônico).
3. Duas palavras opostas para escolher: fosco ou brilhante, claro ou escuro, calmo ou agitado, brinquedo ou joia.

## Imagem

Até três, uma função para cada: personagem, material e luz, clima. Com mais que isso elas brigam entre si. Abra cada uma uma vez e preencha:

| Campo | O que observar | Exemplo |
|---|---|---|
| Forma | geometria básica, proporção, raio das quinas, o que se reconhece só pelo contorno | caixa larga de quinas muito redondas, cabeça e corpo juntos |
| Material | fosco ou brilhante, largura do reflexo, deixa luz passar, textura fina | vinil fosco com reflexo largo e macio |
| Cores | 3 a 5 em hexadecimal, com a proporção | creme 70%, roxo 25%, lima 5% |
| Luz | de que lado vem a principal, sombra dura ou macia, contorno por trás, o que acende | alta à esquerda, sombra muito macia, contorno claro dos dois lados |
| Fundo | liso, degradê ou cenário; tem linha do horizonte | creme infinito, sem horizonte |
| Câmera | altura, distância, perspectiva forte ou achatada, o que está desfocado | na altura dos olhos, fundo levemente desfocado |
| Clima | uma frase com o sentimento | brinquedo caro em uma manhã calma |

Some a linha **"o que faz parecer caro"**: o detalhe que, se sumir, estraga. É ele que você protege no render.

## Vídeo

Prefira o arquivo. Se vier só um link, peça que a pessoa baixe ou grave a tela, ou assista no navegador da sessão se ela pedir.

```
SKILL/scripts/folha_video.sh REF.mp4 ref.png 12               # o vídeo inteiro em uma imagem
SKILL/scripts/folha_video.sh REF.mp4 ref2.png 12 6 2.0 3.0    # um segundo de perto, para ver uma ação
```

Duas folhas bastam: a geral, para cortes, cor e ritmo, e uma de perto na melhor ação, para ver preparação, borrão e sobra. Acrescente à ficha:

- **Ritmo**: duração dos planos e onde está a pausa.
- **Câmera**: o que ela faz em cada plano e por quê.
- **Olhos**: se olham antes de o corpo mexer, quantos quadros antes.
- **Movimento**: quanto amassa, quanto passa do ponto, o que chega atrasado.
- **Texto**: dentro da cena ou por cima, tamanho, quanto tempo fica.
- **Som**: só dá para medir volume e momentos. Pergunte à pessoa o que ela gosta nele.

## Ficha para confirmar

Entregue em até dez linhas, com a tradução para a marca dela: "da referência aproveito a luz e o material; a forma, as cores e o jeito vêm do seu mascote". Pergunte uma coisa só: **o que está errado aqui?** É mais fácil corrigir do que aprovar.

Na rodada completa, salve em `estudio/estilo.md` com o nome do arquivo de cada referência. Da próxima vez leia a ficha, sem reabrir as imagens.

De outra marca aproveite estilo, luz e ritmo. Personagem, logo e nome ficam de fora.
