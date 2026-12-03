# Ferramentas: qual usar e por quê

Recomende uma por necessidade, com motivo e custo. Situação: **testada** (usada em um vídeo entregue com este kit), **do artigo** (usada pelo Gabriel Zim no vídeo que inspirou a skill), **não testada**.

Preços são de dezembro de 2026. Confira antes de prometer.

## Kit mínimo, grátis

| Ferramenta | Para quê | Situação |
|---|---|---|
| Blender 5.3 | modelar, animar e renderizar por Python, sem abrir a interface | testada |
| FFmpeg | juntar quadros e som, medir volume | testada |
| Python 3 | efeitos sonoros e scripts | testada |

Com isso já sai vídeo completo com som. Tudo abaixo é opcional.

Mac: Blender em https://www.blender.org/download/ e `brew install ffmpeg`. Linux e Windows (com WSL): devem funcionar definindo `BLENDER=/caminho`, mas não foram testados.

## Por necessidade

| Preciso de | Recomendo | Motivo | Custo | Situação |
|---|---|---|---|---|
| Render rápido em alta | Modal | paga por segundo, 10 placas ao mesmo tempo, sem máquina ligada esquecida | cerca de US$ 0,14 por segundo de vídeo; o plano inicial dá crédito mensal | testada |
| Render com conta Google que já pago | Colab, pela CLI | aproveita as unidades do plano | unidades; sem garantia de vaga | testada, reserva |
| Placa grátis para estudar | Kaggle | cerca de 30 horas por semana | grátis, lenta | não testada |
| Placa barata por hora | RunPod, Vast.ai | RTX 4090 por US$ 0,35 a 0,90 a hora | precisa lembrar de desligar | não testada |
| Efeitos do mundo real, voz, música | ElevenLabs | tudo na mesma conta, voz natural em português, tempo de cada palavra | créditos do plano | voz testada em outros vídeos; efeitos, do artigo |
| Trilha licenciada | Epidemic Sound | cobre redes e anúncio conforme o plano | assinatura | do artigo |
| Cartão, comentário ou tela dentro do 3D | HTML transformado em PNG com Playwright | texto nítido, fonte da marca, fácil de corrigir | grátis | do artigo; o `P.cartao` do kit foi testado com PNG |
| Legenda, montagem 2D, corte com vídeo filmado | Remotion, HyperFrames ou CapCut | o 3D entra como um trecho | varia | fora desta skill |

## Cartões e textos

Duas formas, escolha pelo conteúdo:

- **Nome da marca ou palavra forte**: `P.texto`, em relevo, com o arquivo da fonte.
- **Frase, comentário, interface**: HTML para PNG e `P.cartao`. Renderize no dobro do tamanho que vai aparecer.

```python
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport=dict(width=800, height=360), device_scale_factor=2)
    pg.goto("file:///caminho/card.html"); pg.locator("#card").screenshot(path="arquivos/card.png"); b.close()
```

Deixe o PNG retangular, sem sombra e sem canto arredondado: o cartão 3D já tem os dois. Sem Playwright, qualquer captura de tela em boa resolução serve.

## E os geradores de vídeo por IA?

São outra coisa. Bons para textura orgânica, pessoas e cenário realista, com pouco controle: o personagem muda entre tomadas e corrigir um detalhe é gerar de novo. Aqui é o contrário: formas simples, controle total, correção pontual. Se o pedido é realista, diga que o gerador atende melhor.

## Segurança

Login, cartão e token são sempre da pessoa, no terminal ou no site. Não peça para colar chave na conversa e não grave chave em arquivo do projeto. `estudio/ferramentas.md` guarda só o nome do serviço, se está pronto e o limite de gasto combinado.

## Mais links

Playwright: https://playwright.dev/python · FFmpeg: https://ffmpeg.org · Epidemic Sound: https://epidemicsound.com · Preços do Modal: https://modal.com/pricing
