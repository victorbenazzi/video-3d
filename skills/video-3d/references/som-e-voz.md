# Som e voz

Som é metade da sensação de peso. Três camadas, use só o que a cena pede: **efeitos** (sempre), **música** (quando há ritmo de montagem), **voz** (quando há algo a explicar).

## Qual caminho

| Preciso de | Use | Custo |
|---|---|---|
| Bipe, pop, sopro, salto, impacto, notas alegres, acorde de logo | efeitos sintetizados do kit | grátis |
| Som do mundo real (vidro, tecido, porta, passos, líquido) ou mais riqueza | ElevenLabs, efeitos | créditos |
| Narração ou fala do personagem | ElevenLabs, voz | créditos, cerca de 1 por caractere |
| Trilha feita sob medida, sem letra | ElevenLabs, música | créditos |
| Trilha pronta e licenciada para publicar e anunciar | Epidemic Sound ou outra biblioteca | assinatura |
| Áudio em alta do Instagram ou TikTok | dentro do próprio aplicativo, na hora de postar | grátis; entregue o vídeo só com efeitos |

Comece pelo sintetizado. Se a pessoa achar simples demais, troque um efeito por vez. Trilha só com licença que cubra o uso dela (perfil pessoal, empresa e anúncio são licenças diferentes).

## Um som para cada ação

Cada cartão, pulo, piscada importante e texto tem um som curto, no mesmo quadro. Ação muda parece defeito; som sem ação na tela confunde.

```python
m = Mesa(AQUI / "cena.py"); T = m.T      # marcos da cena, em segundos
m.efeito("impacto", T["pousa"])          # nome, quando, ganho=1, pan=0
m.sala()                                 # ecos curtos, só nos efeitos
m.arquivo(AQUI / "sons/voz.mp3", 0.5)    # arquivo pronto
m.musica(AQUI / "sons/trilha.mp3", alinhar=(12.4, T["pousa"]), baixa=[(0.5, 2.8)])
```

Detalhes que melhoram: o sopro começa 1 quadro antes do salto; coisas repetidas alternam de tom (aceno, cartões entrando); objeto à direita da tela com `pan=0.3`; silêncio antes do impacto.

Efeitos prontos: clique, bipe, pop, liga, tela, sopro, sopro_forte, susto, abaixa, salta, impacto, feliz, logo. Para criar outro: `m.por(t, duração, tom(hz_inicial, hz_final, duração, queda, harmônicos), ganho)` e `ruido(...)`.

## Música alinhada ao impacto

1. `python3 VIDEO/kit/sintese.py trilha.mp3` lista os instantes em que a música mais cresce.
2. Escolha com a pessoa e passe em `alinhar=(segundo_da_música, segundo_do_vídeo)`.
3. Termine em uma batida, junto com o último elemento da tela. Trilha que some aos poucos depois que o vídeo acabou parece corte malfeito. Se a batida não bate com o fim, mude a duração do vídeo em alguns quadros: é mais fácil que mudar a música.
4. Sob a voz, abaixe a trilha com `baixa=[(início, fim)]`.

## ElevenLabs

Precisa da CLI com login feito pela pessoa (`elevenlabs auth login`, no terminal dela). Se a sessão tiver o conector da ElevenLabs, ele também serve; salve os arquivos em `sons/`.

Todo comando sem `--gerar` apenas confere o pedido. Diga quantos caracteres ou segundos, quanto resta (`saldo`), peça ok e só então acrescente `--gerar`.

```
SKILL/scripts/eleven.sh saldo                        # créditos que restam
SKILL/scripts/eleven.sh vozes pt                     # vozes da conta
SKILL/scripts/eleven.sh biblioteca pt                # vozes públicas no idioma
SKILL/scripts/eleven.sh efeito VIDEO/sons/pop.mp3 0.6 "single soft bubble pop UI notification, short, clean, dry"
SKILL/scripts/eleven.sh voz    VIDEO/sons/voz.mp3 ID_DA_VOZ VIDEO/fala.txt 1.05
SKILL/scripts/eleven.sh musica VIDEO/sons/trilha.mp3 12 "warm minimal electronic, soft build, one strong hit at 6 seconds, ends on a beat"
```

**Efeito**: pedido em inglês, curto, dizendo o que é, o tamanho e o ambiente: `single`, `short`, `dry`, `no reverb`, `close`. Um som por pedido. Duração de 0,5 a 30 segundos. Gere um, ouça, e só então peça outro. O começo do arquivo costuma ter um vazio: corte com `corta=0.05` para o som cair no quadro certo.

**Voz**: aprove o texto antes, porque é ele que custa. Escreva como se fala, números por extenso, sigla como se pronuncia. O script grava `voz.json` com o instante de cada palavra: use esses tempos para os marcos de `T`, assim texto e gesto entram junto com a palavra. Com narração, a voz manda no tempo: grave antes de animar. Fala em português cabe em 2,5 a 3 palavras por segundo.

**Personagem que fala sem boca**: balance o corpo 1 a 2% nas sílabas fortes e dê uma piscada no fim da frase.

Voz de pessoa real só com autorização dela.

Referências: https://elevenlabs.io/sound-effects e https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert

## Volume final

`montar.sh` normaliza em **-14 LUFS** com pico de -1,5 dB, o padrão de redes sociais, sem achatar os impactos.

Você mede, não escuta. Peça para a pessoa ouvir no celular e com fone, e pergunte três coisas: algum som irrita, algum está fora da hora, falta algum.
