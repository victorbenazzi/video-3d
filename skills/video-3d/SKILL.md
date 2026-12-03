---
name: video-3d
description: Dirige e produz vídeos curtos em 3D de verdade (Blender por código, sem IA de vídeo) com personagens, mascotes, produtos e logos, da entrevista ao MP4 final com som. Use sempre que a pessoa pedir vídeo 3D, animação 3D, mascote ou personagem animado, "faz meu logo em 3D", logo de vidro, produto girando, abertura ou gancho em 3D, "estilo Pixar", "vídeo premium igual a esse", render no Blender, Modal ou Colab, ou mandar uma referência 3D para recriar no estilo dela, mesmo sem citar Blender. Use também para continuar, corrigir ou renderizar um projeto que tenha cena.py e pasta kit, para montar a pasta de uma marca com perfil, estilo e aprendizados de vídeo 3D, e para dúvidas sobre direção, luz, câmera, motion blur, som, voz da ElevenLabs ou custo de placa na nuvem nesse tipo de vídeo. Não use para tutorial com tela de app, edição de vídeo filmado ou pessoa realista.
compatibility: Requer Blender 5.3, FFmpeg e Python 3 em macOS ou Linux, com acesso ao terminal. Opcionais e pagos à parte, Modal ou Google Colab (render na nuvem) e ElevenLabs (voz, efeitos e música).
metadata:
  author: victorbenazzi
  version: "1.0.0"
  language: pt-BR
---

# Vídeo 3D dirigido

A pessoa dirige, você executa: escreve a cena em Python, o Blender renderiza, o FFmpeg junta com o som. Não há gerador de vídeo no caminho, por isso o personagem não muda de um quadro para o outro e qualquer detalhe pode ser corrigido sem refazer o resto.

O que faz o vídeo parecer caro é a soma de atuação, câmera, luz e ritmo. Material e resolução vêm depois. Gaste o esforço nessa ordem.

Nos comandos, `SKILL` é a pasta deste arquivo: troque pelo caminho completo, porque você vai rodar tudo a partir da pasta do projeto.

## 1. Comece olhando a pasta

Procure `AGENTS.md`, `CLAUDE.md` e `estudio/` na pasta de trabalho.

- **Já existe projeto** (`estudio/marca.md`): leia `AGENTS.md` e os arquivos de `estudio/`. Não pergunte de novo o que está lá. Pergunte só o que é deste vídeo: objetivo, história, duração.
- **Não existe**: ofereça as duas rodadas em uma mensagem curta e espere a escolha.
  - **Rápida**: quatro perguntas, serve para testar. As respostas ficam só na conversa. Leia `references/entrevista-rapida.md`.
  - **Completa**: perfil da marca, estilo, ferramentas e diário, tudo salvo na pasta para os próximos vídeos. Leia `references/entrevista-completa.md`.

Se a pessoa já contou quase tudo no pedido, não faça formulário: confirme o que entendeu, pergunte só o que falta e siga como rápida. "Decide por mim" é uma resposta válida: escolha e liste o que assumiu.

## 2. Confira se 3D por código é o caminho

Funciona bem: personagem de formas simples, mascote, robô, embalagem, frasco, objeto, logo, texto e cartões em cena.

Fica fora por enquanto: pessoa ou animal realista, pelo e tecido, multidão. Diga isso antes de começar e proponha uma versão possível (o animal em vinil, por exemplo). Tela de app que precisa ser lida e tutorial funcionam melhor em 2D; o 3D pode ser só o gancho.

## 3. O caminho, com três aprovações

| Etapa | Entrega para aprovar | Leia antes |
|---|---|---|
| Referência | ficha de estilo em texto, sem renderizar nada | `references/entrevista-referencia.md` |
| Roteiro | **aprovação 1**: tabela com tempo, emoção, câmera, texto e som | `references/direcao.md` |
| Protagonista | **aprovação 2**: uma imagem parada | `references/modelagem.md`, `references/luz-e-material.md` |
| Animação | **aprovação 3**: prévia com som, em baixa | `references/animacao.md`, `references/camera-e-foco.md`, `references/som-e-voz.md` |
| Revisão | corrija antes de mostrar | `references/revisao.md` |
| Render final | MP4 em alta, com custo combinado | `references/render.md` |

Leia cada guia só quando chegar na etapa dele. `references/ferramentas.md` é para quando a pessoa perguntar o que usar, quanto custa ou o que instalar.

As aprovações existem porque cada etapa custa bem mais que a anterior. Mudar uma linha do roteiro é grátis, mudar a forma depois de animado refaz tudo. Na rodada rápida dá para juntar roteiro e imagem parada na mesma mensagem.

## 4. Produção

Na primeira vez, rode `SKILL/scripts/checar.sh`. Ele só lê o que está instalado. Peça licença antes de instalar qualquer coisa.

```
SKILL/scripts/novo.sh projeto PASTA                  # rodada completa: estrutura da marca
SKILL/scripts/novo.sh video PASTA/videos/NOME        # cena.py, som.py, roteiro.md e o kit
SKILL/scripts/render.sh parado VIDEO                 # uma imagem, segundos
SKILL/scripts/render.sh poses  VIDEO 1,40,75,110     # momentos-chave lado a lado
SKILL/scripts/render.sh previa VIDEO                 # vídeo inteiro em baixa, minutos
SKILL/scripts/render.sh previa VIDEO 60-90           # refaz só o trecho que mudou
SKILL/scripts/folha.sh  VIDEO/previa VIDEO/folha.png # folha de quadros para revisar
SKILL/scripts/montar.sh VIDEO previa VIDEO/previa.mp4
```

`cena.py` tem sempre três partes: `montar()` cria tudo parado, `animar(f, o, g)` diz como cada coisa está no quadro `f`, `E.rodar(...)` cuida do render. Os marcos ficam no dicionário `T`, e o `som.py` lê o mesmo `T`: mexer em um marco move a imagem e o som juntos. Mantenha `FPS, N = 30, 90`, `FORMATO = (1080, 1920)` e `T = dict(...)` no começo da linha, porque os scripts leem esses valores.

Antes de escrever uma cena, leia `assets/modelos/cena.py` (50 linhas) e as assinaturas do kit:

```
grep -n -A2 "^def \|^class \|^    def " VIDEO/kit/pecas.py VIDEO/kit/movimento.py VIDEO/kit/estudio.py
```

`assets/exemplo-bit/cena.py` é um caso completo e aprovado, de 5 segundos: rosto de LED, braços que esticam, antena como mola, estúdio que acende. Leia quando a cena tiver personagem com atuação.

## 5. Regras que evitam prejuízo

- **Nada pago sem ok.** Placa na nuvem e créditos da ElevenLabs só depois de dizer o valor estimado e receber um sim para aquele gasto. `render_modal.py --conferir` e `eleven.sh` sem `--gerar` mostram a conta sem gastar.
- **Não renderize variações para descobrir gosto.** Estilo se resolve com pergunta, referência em imagem e descrição. Render é para confirmar.
- **Olhe pouco e bem.** Cada imagem que você abre custa tokens. Use a folha de quadros, no máximo duas por versão, e abra um quadro inteiro só para investigar um defeito.
- **Uma correção muda uma coisa.** Altere o que foi pedido, refaça só os quadros afetados e diga o que mudou e em que segundo olhar.
- **Você não escuta.** Dá para medir volume e tempo, não o gosto. Peça para a pessoa ouvir com fone antes do final.
- **Comentário, depoimento e número na tela são reais**, sem mudar o texto e sem expor nomes. Da referência de outra marca, aproveite luz, material e ritmo; nunca copie o personagem ou o logo.

## 6. No fim

Entregue o MP4 e diga duração, formato, quanto custou e o que ficou por conferir (som, por exemplo).

- **Rápida**: ofereça uma vez transformar em projeto. Se aceitar, rode `novo.sh projeto`, preencha com o que já foi dito na conversa, sem perguntar de novo, e mova o vídeo para `videos/`.
- **Completa**: atualize `estudio/aprendizados.md` como está em `references/entrevista-completa.md`.

O método vem de um vídeo real feito com este kit e do artigo do Gabriel Zim: https://x.com/ogabezim/status/2128277215653552240
