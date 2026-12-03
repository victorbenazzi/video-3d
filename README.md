<p align="center">
  <img src="docs/capa.png" alt="Robô de vinil roxo acenando ao lado do nome video-3d, com um boneco coral pulando sobre as letras e um frasco de vidro ao fundo" width="100%">
</p>

# video-3d

Skill para agentes de IA (Claude Code e compatíveis) que dirige e produz vídeos curtos em 3D. Você conta a ideia, ela entrevista, escreve o roteiro, modela, anima, faz o som e entrega o MP4.

É 3D de verdade, renderizado no Blender a partir de código. Não passa por gerador de vídeo, então o personagem não muda entre um quadro e outro, e dá para corrigir um detalhe sem refazer o resto.

A imagem acima também foi feita com ela.

## Exemplos

| Personagem | Produto | Logo em vidro | Cena modelo |
|:---:|:---:|:---:|:---:|
| <img src="docs/exemplo-robo.gif" width="200" alt="Robô acorda, se assusta, pula e acena"> | <img src="docs/exemplo-frasco.gif" width="200" alt="Tampa cai sobre um frasco de vidro e um cartão aparece"> | <img src="docs/exemplo-logo.gif" width="200" alt="Logo de vidro acende e o nome da marca entra"> | <img src="docs/exemplo-modelo.gif" width="200" alt="Boneco coral pula e olha para o lado"> |
| [Código completo](skills/video-3d/assets/exemplo-bit/cena.py) | vidro, líquido, metal e cartão | SVG com miolo aceso | [Ponto de partida](skills/video-3d/assets/modelos/cena.py) de todo vídeo novo |

O robô é o render final em Full HD, reduzido para caber aqui. Os outros três são prévias, feitas de graça em um Mac M1.

### Pedidos que funcionam

```text
Faz um vídeo 3D de 5 segundos do meu mascote acordando e acenando. O desenho está em mascote.svg
```

```text
Quero meu logo em vidro, aceso por dentro, para abrir os Reels. Referência de estilo em anexo
```

```text
Monta a pasta da minha marca para vídeos 3D. Rodada completa
```

```text
Em 2,3 s o pulo parece lento. Quero mais peso no pouso. Não mude o resto
```

## Como funciona

```mermaid
flowchart LR
    A[Entrevista] --> B[Ficha de estilo]
    B --> C{{Roteiro aprovado}}
    C --> D{{Imagem parada aprovada}}
    D --> E{{Prévia com som aprovada}}
    E --> F[Render final]
    F --> G[MP4]
```

**1. Entrevista, em dois modos**

| | Rodada rápida | Rodada completa |
|---|---|---|
| Para quê | testar uma ideia | montar o estúdio da marca |
| Perguntas | 4, em uma mensagem | 6 blocos curtos |
| Onde fica salvo | só na conversa | `AGENTS.md`, `CLAUDE.md`, marca, estilo, ferramentas e diário de aprendizados |
| Próximo vídeo | começa do zero | pergunta só o que é novo |

**2. Estilo sem gastar render.** Você manda até 3 imagens, um vídeo, uma descrição ou tudo junto. A skill devolve uma ficha em texto (forma, material, luz, câmera, clima) para você corrigir.

**3. Três aprovações.** Roteiro, imagem parada e prévia com som. Mudar uma linha do roteiro é grátis, mudar a forma depois de animada refaz tudo.

**4. Nada pago sem ok.** Placa na nuvem e créditos de áudio só depois de você ver o valor estimado e concordar.

## Requisitos

| | Ferramenta | Para quê | Custo |
|---|---|---|---|
| **Obrigatório** | [Blender 5.3](https://www.blender.org/download/) | modelar, animar e renderizar | grátis |
| **Obrigatório** | [FFmpeg](https://ffmpeg.org) | juntar quadros e som | grátis |
| **Obrigatório** | Python 3 | efeitos sonoros e scripts | grátis |
| Opcional | [Modal](https://modal.com) | render em alta na nuvem | cerca de US$ 0,14 por segundo de vídeo |
| Opcional | Google Colab, pela CLI | reserva do Modal | unidades do plano |
| Opcional | [ElevenLabs](https://elevenlabs.io), pela CLI | voz, efeitos e música | créditos do plano |

Testada em macOS com Apple Silicon. Em Linux deve funcionar definindo `BLENDER=/caminho/do/blender`. No Windows, só por WSL, e ainda não foi testada.

Só com os três obrigatórios já sai um vídeo completo, com som.

## Instalação

O repositório é privado: a conta do GitHub precisa ter acesso a ele. Se o `git` ainda não usa o seu login, rode uma vez:

```bash
gh auth login && gh auth setup-git
```

### Como plugin do Claude Code (recomendado)

```bash
claude plugin marketplace add victorbenazzi/video-3d
claude plugin install video-3d@video-3d
```

Para atualizar depois:

```bash
claude plugin marketplace update video-3d && claude plugin update video-3d@video-3d
```

### Como skill avulsa

Serve para quem quer editar os arquivos. A skill fica ligada à cópia clonada, e um `git pull` atualiza.

```bash
git clone https://github.com/victorbenazzi/video-3d.git ~/video-3d
mkdir -p ~/.claude/skills
ln -s ~/video-3d/skills/video-3d ~/.claude/skills/video-3d
```

Outros agentes que leem o formato [Agent Skills](https://agentskills.io) usam a mesma pasta `skills/video-3d`. Basta copiar ou ligar no diretório de skills deles.

Use uma forma ou a outra. Com as duas, a skill aparece duplicada.

### Conferir

Abra uma sessão nova e peça: "confere se está tudo pronto para fazer vídeo 3D". Ou rode direto, na instalação avulsa:

```bash
~/.claude/skills/video-3d/scripts/checar.sh
```

## Tempo e custo medidos

Vídeo do robô: 5 segundos, 150 quadros.

| Onde | Qualidade | Tempo | Custo |
|---|---|---|---|
| Mac M1 | prévia, 432x768 | 8 minutos | grátis |
| Mac M1 | Full HD, 64 amostras | cerca de 2 horas (estimado por um quadro) | grátis |
| Modal, 10 placas L40S | Full HD, 192 amostras | 6 minutos | US$ 0,70 |
| Colab, T4 | Full HD, 192 amostras | quase 3 horas (estimado por alguns quadros) | unidades do plano |

Medidas de dezembro de 2026. Confira os preços antes de usar.

## O que ela faz e o que não faz

**Faz bem:** personagem de formas simples, mascote, robô, embalagem, frasco, objeto, logo em SVG, texto em relevo e cartões dentro da cena.

**Não faz:** pessoa ou animal realista, pelo, tecido e multidão. Tela de aplicativo que precisa ser lida funciona melhor em 2D. A skill avisa isso antes de começar.

## Estrutura

```text
.claude-plugin/          manifestos do plugin
docs/                    imagens deste README
skills/video-3d/
  SKILL.md               fluxo e regras, o único arquivo lido sempre
  references/            entrevista, direção, modelagem, luz, animação, câmera, som, revisão, render, ferramentas
  scripts/               criar projeto, renderizar, revisar, montar, Modal, Colab, ElevenLabs
  assets/
    kit/                 biblioteca Python: estúdio, peças, movimento e som
    modelos/             arquivos copiados para cada projeto e vídeo novo
    exemplo-bit/         o vídeo do robô, completo
```

Segue a [especificação Agent Skills](https://agentskills.io/specification). Os guias só são lidos na etapa em que são necessários, para gastar poucos tokens.

## Créditos

O método vem de um vídeo real feito com este kit e do artigo [Como fazer um vídeo 3D premium com IA, sem IA de vídeo](https://x.com/ogabezim/status/2128277215653552240), de Gabriel Zim.

O robô Bit é da marca Mundo Bit. Use a técnica, não o personagem.
