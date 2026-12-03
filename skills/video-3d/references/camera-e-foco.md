# Câmera e foco

## Um motivo para cada movimento

| Movimento | Sensação | Como |
|---|---|---|
| Começa colado e recua | curiosidade, "onde estou?" | trilha em y, de -4,5 a -6,5 |
| Gira devagar em volta | profundidade, apresentação | `M.orbita(graus, raio, altura)`, 10 a 25 graus por plano |
| Aproxima aos poucos | pressão, atenção no rosto | 0,3 a 0,6 unidade em 2 segundos |
| Avança rápido | impacto | 6 a 10 quadros com `entra` |
| Chicote | energia, troca de cena | `M.chicote`, 6 a 8 quadros, troque a cena no meio |
| Abre o quadro | revelação, final | recua com `sai` e segura |

Movimento sem motivo sai. Uma ideia de câmera por plano.

## Como uma câmera de verdade

- **50 mm do começo ao fim.** Trocar a lente no meio muda a perspectiva e parece erro. Para chegar perto, ande com a câmera, sem zoom.
- **Altura perto dos olhos** do protagonista. Um pouco abaixo engrandece, um pouco acima deixa fofo.
- **Nunca totalmente parada**: some `M.viva(f)` à posição, com 0,012 de amplitude. Deve ser sentida, não vista.
- **Reage ao impacto**: treme 2 centésimos no pouso, por uns 8 quadros.
- **Abre antes do pulo.** Confira o ponto mais alto e os braços abertos com `poses`: encostar na borda do quadro é o defeito mais comum.

```python
vx, vz = M.viva(f)
g.camera(o["cam"], (vx, y, 1.7 + vz), alvo=(0, 0, 0.95), foco=(0, -0.55, 0.9 + z))
```

## Foco

- O foco é o dedo do diretor apontando. Na maior parte do tempo fica no **rosto**: passe em `foco` um ponto na frente do rosto, não no centro do corpo, e acompanhe se ele pular.
- `abertura=1.6` com a câmera a 6,5 unidades deixa o fundo levemente desfocado e o personagem inteiro nítido.
- Muito perto, o desfoque cresce sozinho, como foto macro. Se a nuca sumir, suba a abertura para 2,8 ou 4.
- **Tem texto para ler?** Suba a abertura para 4 ou 5,6 naquele plano. Texto desfocado parece defeito.
- Mudar o foco de um objeto para outro (6 a 10 quadros) substitui um corte.

Formatos: em 1080x1350 e 1920x1080 a mesma distância mostra mais do lado e menos da altura. Reveja a posição com `render.sh parado` sempre que mudar `FORMATO`.

Câmera no Blender: https://docs.blender.org/manual/en/latest/render/cameras.html
