# Rodada completa

Monta a pasta da marca. O próximo vídeo começa sabendo tudo e pergunta só o que é novo.

## Antes de perguntar

1. Diga quanto dura: uns seis blocos curtos, dá para parar e voltar.
2. Combine a pasta e rode `SKILL/scripts/novo.sh projeto PASTA`. Se já houver `AGENTS.md` ou `CLAUDE.md` de outra coisa, o script não mexe: acrescente a seção de vídeo 3D sem apagar nada.
3. Procure o que já está respondido na pasta e na conversa: site, manual da marca, logo, paleta, outros vídeos. Pergunte só o resto.

## Os blocos

Um bloco por mensagem, até quatro perguntas, sempre com exemplo. **Salve o arquivo ao fim de cada bloco**, antes de passar ao próximo: se a conversa cair, nada se perde.

| Bloco | Pergunte | Salve em |
|---|---|---|
| 1. Marca | o que faz, para quem, como quer ser lembrada; cores em hexadecimal; fonte; o que nunca pode aparecer | `estudio/marca.md` |
| 2. Protagonista | quem ou o que aparece; arquivos oficiais; personalidade em três palavras; como demonstra alegria, susto e dúvida; o que é proibido mudar | `personagens/NOME.md` e os arquivos em `personagens/NOME/` |
| 3. Estilo | até 3 referências em imagem ou vídeo, descrição, ou os dois; o que gosta e o que não gosta em cada uma | `estudio/estilo.md`, imagens em `referencias/` |
| 4. Movimento | energia (calmo, brincalhão, explosivo); duração comum; onde publica; um vídeo cujo ritmo agrade | `estudio/estilo.md` |
| 5. Som e texto | só efeitos, com música ou com voz; idioma e jeito da voz; tem assinatura de trilha; como o texto aparece na tela | `estudio/marca.md` |
| 6. Ferramentas e gasto | o que já usa; quanto aceita gastar por vídeo; quem aprova | `estudio/ferramentas.md` |

No bloco 3 siga `references/entrevista-referencia.md`. No bloco 6 rode `checar.sh` e explique as opções com `references/ferramentas.md`, recomendando uma. Nunca peça senha, token ou número de cartão: o login é feito pela pessoa, no terminal dela.

Ao terminar, preencha `AGENTS.md` (resumo de uma tela, com caminhos) e mostre a ficha completa em uma mensagem para a pessoa corrigir. `CLAUDE.md` fica com uma linha só, apontando para ele: duplicar o conteúdo gastaria tokens em toda conversa e os dois ficariam diferentes com o tempo.

## Diário de aprendizados

`estudio/aprendizados.md` é o que faz o décimo vídeo sair melhor que o primeiro. Atualize no fim de cada vídeo:

- **Registre**: data, vídeo, o que foi corrigido, como ficou resolvido, número que funcionou (cor, ângulo, quadro), tempo e custo reais.
- **Vira regra** só quando a mesma correção aparece pela segunda vez, ou quando a pessoa diz que vale sempre. Um pedido isolado costuma ser gosto daquela cena.
- **Antes de promover a regra**, mostre a frase e peça ok. Depois mova para `estilo.md` ou `marca.md` e tire do diário.
- **Regra que contradiz outra**: a nova vence, apague a antiga.

Mantenha o diário com menos de 60 linhas, juntando o que se repete.
