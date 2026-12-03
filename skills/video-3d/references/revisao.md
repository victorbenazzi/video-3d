# Revisão

## Antes de mostrar qualquer coisa

Abra a folha de quadros e procure. Corrija primeiro, mostre depois: cada defeito óbvio que a pessoa precisa apontar custa uma rodada inteira.

- Objeto atravessando outro (braço no corpo, cartão no personagem, pé no chão).
- Algo encostando ou cortado na borda do quadro, principalmente no ponto mais alto do pulo.
- Texto cortado, desfocado, letras encostando, erro de digitação.
- Quadro vazio ou escuro demais, sobretudo o primeiro, que vira miniatura.
- Branco estourado, sem sombra nem relevo.
- Cor diferente da marca, comparada com o arquivo oficial.
- Tremor: peça que pula de lugar entre dois quadros vizinhos.
- Rastro em luz que apagou.
- Começo parado por mais de meio segundo.
- Final sem respiro: segure pelo menos 15 quadros no último estado.

Como olhar gastando pouco: uma folha de 12 quadros do vídeo todo, uma de 12 quadros só da ação principal. Quadro inteiro, só para investigar um defeito visto na folha. Tremor e corte se acham melhor por medida do que por imagem:

```
ffmpeg -framerate 30 -i VIDEO/previa/%04d.png -vf "tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-" -f null - 2>/dev/null | grep YAVG
```

Um pico isolado em um quadro que não é impacto nem corte merece ser aberto.

## Como pedir correção

Ensine este formato na primeira entrega. Ele evita a frase que não dá para executar ("não gostei"):

> Em **[segundo]**, **[o que vejo]**. Quero **[resultado]**. Referência: **[print, se tiver]**. Não mude o resto.

Um pedido por linha. Print com uma seta vale mais que um parágrafo.

Se vier vago, traduza em vez de devolver a pergunta aberta: "Entendi que o pulo está lento. Vou encurtar o tempo no ar de 14 para 11 quadros e amassar mais no pouso. É isso?"

| A pessoa diz | Costuma ser |
|---|---|
| "está robótico" | partes chegando juntas, falta preparação ou sobra |
| "está flutuando" | queda sem `entra`, pouso sem amassar |
| "parece computador" | quina viva, sem textura fina, câmera parada, luz chapada |
| "parece barato" | fundo com horizonte, sombra dura, cores demais |
| "está parado" | começo sem evento, pausas longas demais |
| "está confuso" | duas ações ao mesmo tempo, câmera e personagem disputando |
| "não é a nossa cor" | compare em hexadecimal e ajuste o material, não a luz |

## Ao corrigir

1. Mude só o pedido. Se a correção obriga a mexer em outra coisa, avise antes.
2. Refaça só o trecho: `render.sh previa VIDEO 60-90`. Se mudou luz, material ou câmera geral, é tudo.
3. Inclua 2 quadros a mais de cada lado do trecho, por causa do borrão.
4. Mostre dizendo o que mudou e em que segundo olhar.

Depois de três rodadas na mesma cena, pare e volte ao roteiro: o problema costuma estar na ideia do plano, não no ajuste.

Na rodada completa, anote a correção em `estudio/aprendizados.md`.
