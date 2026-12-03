# Modelagem

Leia antes de criar o protagonista. O resultado desta etapa é **uma** imagem parada, colocada ao lado da referência oficial.

## Método

1. **Meça o original.** Com desenho ou pixel art, defina a conversão (no Bit, 1 pixel = 0,1 unidade) e tire proporção e cor dali. Com foto, use a altura do objeto como 2 unidades e calcule o resto. Olho humano aceita material diferente, não aceita proporção errada.
2. **Forma grande primeiro.** Corpo, depois membros, depois detalhe. Se a silhueta não é reconhecível sem cor, detalhe nenhum salva.
3. **Pivô na articulação.** Todo membro que se mexe fica dentro de um `P.grupo()` posicionado no ombro, no quadril, na dobradiça. Criar depois obriga a refazer a animação.
4. **Afaste da perfeição.** Quina arredondada em tudo, faces levemente estufadas (`estufa`), giro de 12 a 15 graus para mostrar a lateral. Cubo perfeito de frente parece ícone.

Convenção: altura perto de 2 unidades, chão em z=0, frente para -Y. Luzes e câmera padrão contam com isso.

## Qual peça usar

| Quero | Use | Observação |
|---|---|---|
| Corpo de robô, caixa, botão, dado | `P.caixa(..., raio, estufa=0.04)` | raio de 15% a 35% do menor lado |
| Braço, perna, pé | `P.caixa` com raio quase igual à metade do menor lado | vira cápsula |
| Cabeça, olho, bolha, fruta | `P.esfera(nome, (rx, ry, rz))` | ovo é só raio diferente |
| Garrafa, copo, pote, vela, tampa, roda | `P.torno(nome, P.arredondar(perfil, 0.05))` | perfil é uma lista de (raio, altura); para vidro, desenhe o lado de fora e volte por dentro, com espessura |
| Placa, tela, etiqueta | `P.placa(nome, P.retangulo(w, h, r), y0, y1)` | |
| Moldura, fio, alça, sorriso | `P.tubo(nome, pontos, raio, fechado=)` | |
| Logo | `P.svg(nome, arquivo, largura)` | curvas exatas do arquivo; `mat=None` mantém as cores |
| Nome da marca | `P.texto(nome, frase, fonte, largura)` | passe o .ttf ou .otf da marca |
| Tela, comentário, card | `P.cartao(nome, png, largura)` | imagem feita em HTML, ver `references/ferramentas.md` |
| Rosto de LED, placar | `P.PainelLed(...)` | acende ponto a ponto |
| Tela embutida no corpo | `P.furar` + `P.placa` + `P.visor` | ver `assets/exemplo-bit/cena.py` |
| Braço que cresce | `P.esticavel(obj, quanto, raio)` | alonga só o miolo, as pontas não deformam |

Faltou uma peça? Monte com `bpy.data.meshes.new` e `from_pydata` dentro da cena do vídeo. Se servir para outros, aí sim entra em `kit/pecas.py`.

## SVG de logo

Antes de importar, confira: textos e traços convertidos em contornos, sem imagem embutida, sem máscara. Se vier vazio ou faltando pedaço, é isso. Só existe PNG? Peça o vetor; traçar por cima muda as curvas da marca.

## Erros que já aconteceram

| Sintoma | Causa | Solução |
|---|---|---|
| Superfície treme ou o render fica lento na animação | corte booleano recalculado a cada quadro | `P.furar` grava o corte na malha |
| Peça de apoio rasga o corpo quando balança | a base girava junto com a haste | base presa no corpo, só a haste no grupo que balança |
| Braço deforma na ponta ao esticar | escala no objeto inteiro | `P.esticavel` |
| Logo engordou | o bisel cresceu para fora | já corrigido no kit: o bisel cresce para dentro; diminua `bisel` se a forma for fina |
| Pontinha ou dobra em canto vivo de logo ou letra | bisel grande demais para o ângulo do canto | reduza `bisel` pela metade e olhe o canto de perto |
| Dois olhos viraram uma mancha | pontos de luz encostados | deixe uma coluna apagada entre eles |

## Limite deste kit

Formas simples e duras. Pelo exige fios finos, muito densos e penteados na mesma direção (o personagem do artigo que inspirou a skill tem mais de 2 milhões), com curvas e Geometry Nodes: https://docs.blender.org/api/current/bpy.types.Curves.html. Não foi testado aqui. Se a pessoa quiser mesmo assim, avise que é pesquisa e proponha vinil como plano B.
