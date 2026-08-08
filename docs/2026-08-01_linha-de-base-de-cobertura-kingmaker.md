# Linha de base de cobertura apos a remocao de Kingmaker

Data: 2026-08-08 (removido em 2026-08-01, ver `base/relatorio_kingmaker.md`)
Arquivo a alterar: `pipeline/base/_cobertura.json` (AINDA NAO ALTERADO -- ver secao "Pendente")
Spec da queda: `specs/2026-08-01-remover-kingmaker.md`

## O que aconteceu

O passo `pipeline/remover_kingmaker.py` (build.sh 7h) removeu **125** registros de
Kingmaker por `source.book` (lista fechada de tres livros), a UNICA excecao ao
principio 4 do README. O portao 4 (`pipeline/portoes.py:901`, catraca de cobertura)
le isso como regressao e fica vermelho com **9** ocorrencias -- exatamente a queda
por kind, sem sobra:

| kind | antes (linha de base atual, 20083) | depois (19958) | delta |
|---|---:|---:|---:|
| `feat` | 6239 | 6208 | -31 |
| `spell` | 1638 | 1628 | -10 |
| `background` | 521 | 514 | -7 |
| `equipment` | 6033 | 6010 | -23 |
| `weapon` | 1038 | 1032 | -6 |
| `trait` | 551 | 520 | -31 |
| `skill` | 33 | 17 | -16 |
| `ritual` | 151 | 150 | -1 |
| **total** | **20083** | **19958** | **-125** |

31+10+7+23+6+31+16+1 = 125, e 20083 - 19958 = 125. A queda fecha com o numero de
remocoes, sem sobra: nenhum registro sumiu por outro motivo. Por isso a queda e
aceitavel -- e o resultado esperado do passo, nao perda de dado.

Pelo mesmo motivo, o portao 11 (`campo critico ausente vs build anterior`) fica
vermelho com **1** ocorrencia: `weapon.damage: 985 -> 979` (as 6 armas de
Kingmaker removidas carregavam o campo).

De `base/relatorio_kingmaker.md`, por livro: `Kingmaker Adventure Path 80`,
`Kingmaker Companion Guide 41`, `Pathfinder Kingmaker 4` -- soma 125. Prosa
removida de `base/text/*.json`: **125** entradas em **8** arquivos (um por
`kind` alcancado). Citacoes orfas (semantica do portao 3): **0** antes, **0**
depois -- a remocao nao deixou referencia pendurada.

## Estado dos portoes apos a remocao, antes de gravar

Rodada limpa (`python3 pipeline/portoes.py --fase final`), 2026-08-08:

```
portao 1  OK  | portao 5  OK  | portao 9   OK
portao 2  OK  | portao 6  OK  | portao 10  OK
portao 3  OK  | portao 7  n/a | portao 11  FALHA  campo critico ausente vs build anterior: 1
portao 4  FALHA  cobertura caindo vs build anterior: 9
portao 8  OK
```

Os UNICOS vermelhos sao as duas catracas (4 e 11) -- confirmado, e e a
pre-condicao exigida antes de qualquer `--aceitar-queda` (motivo no documento
irmao, `docs/2026-08-01_linha-de-base-de-cobertura-fusao-42.md`, secao "Defeito
de desenho da flag").

## Pendente

**A linha de base NAO foi refixada nesta rodada.** `pipeline/base/_cobertura.json`
continua no numero anterior (20083, gravado em 2026-08-01 pela fusao de 42
duplicatas) -- este documento so mede e prova que a queda de 19958 e legitima e
fecha exatamente com a remocao de Kingmaker, para instruir quem for rodar
`python3 pipeline/portoes.py --fase final --gravar-cobertura --aceitar-queda`
depois. Essa gravacao esta fora do escopo desta sessao (regra operacional: nao
gravar cobertura enquanto o repo esta sendo medido por outro processo) e fica
para a proxima rodada que tocar a linha de base -- possivelmente junto com a
fusao 42->45 do TODO 121, que tambem move o total e ainda nao tem baseline
proprio.

Enquanto isso nao acontece, portoes 4 e 11 continuam vermelhos de proposito
(catracas esperando re-baseline) e nao bloqueiam nada alem de si mesmos --
nenhum dos outros 9 portoes aplicaveis depende deles.
