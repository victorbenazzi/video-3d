# Exemplo: robozinho que acorda

5 segundos, 1080x1920, 150 quadros. Entregue com render no Modal (192 amostras, 10 placas L40S, 6 minutos, US$ 0,70).

Para ver funcionando, copie e renderize alguns quadros:

```
mkdir -p /tmp/bit && cp -R SKILL/assets/exemplo-bit/*.py SKILL/assets/kit /tmp/bit/
SKILL/scripts/render.sh poses /tmp/bit 12,40,60,78,87,120
```

O que aprender nele:

- **Medida oficial**: o desenho original tem 20x20 pixels; `PX = 0.1` converte, e toda proporção sai daí.
- **Atuação**: `nota` (olho vira) vem 3 quadros antes de `vira` (corpo). O rosto muda em degraus, com `M.escolhe`.
- **Peso**: `corpo()` soma trilha, respiração, sobra e aceno. O pulo usa `estica_pulo` e `pulo`.
- **Atraso**: a antena é uma mola simulada, empurrada pela aceleração do corpo. Ninguém animou à mão.
- **Luz que conta história**: o estúdio acende junto com os olhos, puxando para a cor da marca no escuro.
- **Som**: `som.py` lê os marcos da cena. Só efeitos sintetizados.

Correções que o vídeo recebeu: começo parado demais (luz pisca já no quadro 8), reflexo duro no vidro durante o salto (inclinação para trás de 7 para 2,5 graus), braços encostando na borda no pouso (descem antes), rastro cinza nos olhos (resto de brilho de 1,5%), noite marrom (luz tingida de violeta claro).

O Bit é um personagem do Victor Benazzi, autor da skill: use a técnica, não o desenho.
