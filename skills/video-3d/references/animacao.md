# Animação

Leia antes de escrever `animar()`. É a etapa que mais muda o resultado.

## Como se escreve

Tudo é função do quadro `f`. Não existe keyframe solto: para cada quadro a cena calcula onde cada coisa está e o `g()` grava. Vantagens: mudar um marco em `T` desloca a ação inteira, o som acompanha, e dá para combinar movimentos somando.

```python
alt = trilha(f, M.estica_pulo(T["abaixa"], T["salta"], T["pousa"])) + M.respira(f) + M.mola(f, T["pousa"] + 11, -0.02)
g.pose(o["raiz"], (0, 0, M.pulo(f, T["salta"], T["pousa"], 0.5)), (rx, ry, rz), alt)
```

`g.pose(obj, pos, graus, estica)` move, gira e estica conservando o volume. `g(alvo, "atributo", valor)` serve para o resto: energia de luz, entrada de material, valor de shape key.

## Ordem das partes

1. **Olhos** primeiro, em 1 a 3 quadros.
2. **Corpo** 4 quadros depois.
3. **Braços** 1 a 3 quadros depois do corpo.
4. **O que é solto** (antena, orelha, rabo, corrente) por último, chegando atrasado e passando do ponto. `M.pendurado` simula isso sozinho a partir do movimento do corpo.

Partes que chegam no mesmo quadro denunciam o computador.

## Curvas

| Curva | Use para |
|---|---|
| `suave` (padrão da `trilha`) | deslocamento comum, câmera |
| `sai` | reação e chegada: começa rápido e freia |
| `entra` | salto e queda: começa devagar e dispara |
| `passa` | encaixe: passa do ponto e volta |

Velocidade constante só para coisa mecânica. Se algo parece flutuar, falta `entra` na queda ou falta amassar no fim.

## Peso

- **Preparação** no sentido contrário: abaixa antes de subir, recua antes de avançar.
- **Amassa e estica** com volume constante: se a altura cai 20%, a largura cresce. `g.pose(..., estica=0.8)` já faz.
- **Pulo em parábola** (`M.pulo`). Altura com curva de ida e volta parece elevador.
- **Pouso**: amassa em 2 quadros, volta em 5, sobra pequena. A câmera treme um pouco: `M.mola(f, T["pousa"], 0.02, 7, 9)` somado à altura do alvo.
- **Sobra** depois de toda chegada forte: `M.mola`.

Valores que funcionaram: encolhe a 0,80 antes do salto, estica a 1,16 ao sair, amassa a 0,78 no pouso, sobra de 2%. Para produto sério, um terço disso (`forca=0.35` em `estica_pulo`).

## Vida em quem está parado

Nada congela. `M.respira` no corpo, piscada a cada 2 ou 3 segundos, câmera com `M.viva`. Depois do momento forte, quase parado por meio segundo: é quando a piscada ganha força.

## Trocas escondidas

Trocar de rosto, de material ou de cena no meio de um giro ou de um `M.chicote`: o borrão cobre. Para rosto de LED ou texto, use `M.escolhe`, que troca em degrau.

Esconder um objeto: anime a escala até 0,001, não até zero, ou leve para fora do quadro.

## Cartões e textos em cena

- Ficam **dentro** do 3D, recebendo luz, foco e borrão. Colados por cima do vídeo pronto, denunciam.
- Alguns na frente, outros atrás do protagonista, sem atravessar o corpo.
- Entram escalonados, 2 a 4 quadros entre um e outro, nunca todos juntos.
- Para ler, precisam ficar quase parados e de frente por pelo menos 1 segundo.

## Borrão de movimento

Câmera real borra o que passa rápido. Sem isso o 3D parece sequência de fotos.

- 30 quadros por segundo, obturador em **0,55**: o borrão dura pouco mais de metade do quadro. Já é o padrão de `E.rodar`.
- É calculado no render para tudo: câmera, personagem e cartões. Não aplique borrão depois, no editor.
- O kit grava 2 quadros antes e 2 depois do vídeo para o borrão das pontas sair certo.
- Borrão sozinho não dá peso. Ele precisa de um movimento que acelera e freia.
- Detalhe pequeno muito rápido some no borrão. Se a ação precisa ser lida (o rosto no susto), dê 3 quadros quase parados antes.
- Ação de desenho animado pode pedir menos (0,35). Acima de 0,7 fica mole.

Manual do Cycles: https://docs.blender.org/manual/en/latest/render/cycles/render_settings/motion_blur.html

## Como conferir gastando pouco

1. `render.sh poses VIDEO` com um quadro por linha do roteiro. Confira pose e silhueta.
2. `render.sh previa VIDEO` e `folha.sh` com 12 quadros do vídeo todo.
3. Na ação principal, uma segunda folha só dela: `folha.sh VIDEO/previa acao.png 12 6 60-95`.

Imagem parada não mostra ritmo. Quem julga ritmo é a pessoa, vendo a prévia em movimento e com som.
