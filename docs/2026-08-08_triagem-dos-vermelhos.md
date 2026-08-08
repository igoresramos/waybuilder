# Triagem dos vermelhos -- unittest + portoes (pipeline/motor)

Data: 2026-08-08. Segunda metade da medicao de `docs/2026-08-08_placar-verificacao.md`
(que e leitura, nao editada aqui). Escopo: os 9 unittest + 4 portoes vermelhos
catalogados como V1-V9, V21-V24. As 11 sondas de navegador (V10-V20) nao sao
minhas -- ja tem dono e causa conhecida (dependencia ausente).

Nenhum `git` que muda estado foi rodado. `pipeline/build.sh` nao foi rodado.
`portoes.py --gravar-cobertura` nao foi rodado -- todo `portoes.py` desta
sessao rodou em modo leitura (sem a flag).

---

## Cluster (a) -- o que `base/app/index.json` desatualizado era de verdade

Confirmado: `pipeline/emitir_app.py` (passo 9 do build) le SO
`pipeline/base/index.json` + `pipeline/base/text/*.json` e escreve SO em
`pipeline/base/app/` (gitignored inteiro, so `_manifesto.json` versionado).
Nao toca linha de base, nao toca `verificar.sh`, nao toca portoes. E um passo
isolado, seguro de rodar sozinho.

Antes de rodar: `pipeline/base/index.json` estava limpo no git (`git status`
sem diff), 19.961 registros -- o build corrente, pos-remocao do Kingmaker,
sem nada pendente. `base/app/index.json` tinha mtime 2026-08-01 15:32
(anterior ao commit `6ee31b2` que removeu o Kingmaker) e 20.086 registros.

Rodei `python3 pipeline/emitir_app.py` isoladamente. Saida: **19.961
registros em 58 kinds**, batendo exato com `base/index.json`. Confirma a
hipotese do placar: era artefato de build local, gerado antes da remocao do
Kingmaker e nunca regerado. **Nao era bug de producao nem teste apodrecido --
era cache local obsoleto**, e o passo isolado documentado no header do proprio
script resolveu sem tocar codigo, dado versionado ou linha de base.

Efeito: V1, V2, V7, V8, V9 ficaram verdes. **V3 NAO ficou verde** -- ver
veredito individual abaixo; o placar linkou V3 a este cluster por engano (o
numero medido no artefato desatualizado e IDENTICO ao do artefato fresco,
o que mostra que a causa de V3 e outra, nao a staleness).

---

## Tabela de vermelhos

| id | mecanismo | arquivo | teste/portao | veredito | evidencia (arquivo:linha) | acao tomada |
|---|---|---|---|---|---|---|
| V1 | unittest pipeline | `pipeline/testes/test_emitir_app.py` | `test_nao_perde_registro` (linha 70) | resolvido (cluster a) | `emitir_app.py` regerado isoladamente -> 19.961 = 19.961 registros, mesmo `set` de ids | rodei `python3 pipeline/emitir_app.py`; ficou verde, nada a consertar em codigo |
| V2 | unittest pipeline | `pipeline/testes/test_emitir_app.py` | `test_cada_kind_tem_a_propria_fatia` (linha 104) | resolvido (cluster a) | mesmo regen; contagem por kind do app bate com manifesto/build | idem V1 |
| V3 | unittest pipeline | `pipeline/testes/test_emitir_app.py` | `test_o_nucleo_cabe_no_orcamento` (linha 62, orcamento `ORCAMENTO_NUCLEO` linha 31 = 555.745 B) | **indefinido** (nao e cluster a) | Rodei o teste APOS regenerar o app fresco (pos-Kingmaker, 19.961 registros): `555798 not less than or equal to 555745`. Numero identico ao que o placar mediu sobre o artefato STALE -- prova que a causa nao e staleness. `docs/2026-08-01_custo-das-saidas-orcamento-e-mechanized.md:1-129` documenta que o teto de 0,53 MB foi **revogado por decisao do Igor** em `specs/2026-07-28-ui-pathbuilder.md:161` ("o importante e funcionar", base passa a viajar inteira -- hoje o app baixa 1,20 MB, 2,16x o "orcamento"), mas apresenta 3 saidas (A: trocar por ratchet sobre a carga real: recomendada; B: subir o numero; C: cortar campo) sem que nenhuma tenha sido escolhida -- o proprio doc fecha com "o teste fica vermelho ate a decisao" | **nao editei o teste**. Corrigir exigiria eu escolher A/B/C em nome do Igor (decisao de projeto, nao mecanica) -- fora do meu mandato nesta tarefa. Fica vermelho, ver secao final |
| V4 | unittest pipeline | `pipeline/testes/test_portoes.py` | `test_mechanized_e_derivado_de_grants` (linha 139) | **bug** | `docs/2026-08-01_custo-das-saidas-orcamento-e-mechanized.md:133-237` rastreia as 12 divergencias a 3 causas de codigo, com arquivo:linha cada: (1) 4 registros -- `pipeline/derivar_parcelas_de_dano.py:150-155` soma em `grants` sem atualizar `mechanized`; (2) 6 registros -- `pipeline/fundir_duplicata_de_nome.py:202-208` herda `grants` do vencedor mas nao recalcula `mechanized`; (3) 2 registros -- `pipeline/derivar_estatisticas_de_ator.py:90` nasce com `mechanized: True` e `grants: []` literal. Reconfirmei a contagem (12) com `python3 -m unittest ... test_mechanized_e_derivado_de_grants -v` nesta sessao | documentado, nao consertado (regra da tarefa: bug nao se conserta na triagem). Menor conserto plausivel: opcao B do doc (aposentar `mechanized`, ja redundante com `grants_completos`+`requires_parseado`, que existem em 20.083/20.083 registros) |
| V5 | unittest pipeline | `pipeline/testes/test_portoes.py` | `test_ausencia_conhecida_do_censo_esta_declarada_com_motivo` (linha 230) | **indefinido** | Portao 9 (`pipeline/portoes.py:676`) reporta 7 categorias com ausencia nova: `background, equipment, feat, ritual, skill, spell, trait` -- exatamente as 7 chaves de `pipeline/base/_kingmaker_ausencias.json` (mtime 2026-08-01 17:49, emitido por `remover_kingmaker.py`, passo 7h do build). `specs/2026-08-01-remover-kingmaker.md` secao 6 descreve esse fragmento como precisando ser fundido **por uniao, por uma pessoa**, em `pipeline/censo_ausencias.json` -- que hoje so tem 4 categorias decididas (`class-feature, feat, heritage, action`; conferido lendo o JSON). A fusao nunca aconteceu | **nao mesclei o fragmento eu mesmo**: a propria spec diz que a fusao exige curadoria humana (aceitar cada ausencia item a item), nao e mecanico. Evidencia que falta: Igor revisar `_kingmaker_ausencias.json` e decidir aceitar (ou nao) os 127 itens, fundindo por uniao em `censo_ausencias.json` como o doc descreve |
| V6 | unittest pipeline | `pipeline/testes/test_reconciliar.py` | `test_nada_foi_deletado_na_fusao` (linha 139-140) | **bug** | `pipeline/fundir_graus_legados.py:86-87` grava `historico` como `{"absorveu": r["id"], "por": "grau-legado-nao-fundido"}` -- sem `nome_legado`/`id_legado`. O padrao estabelecido pelos OUTROS dois caminhos de fusao e diferente: `pipeline/fundir_renomeados.py:171-176` e `:236-237` gravam `{"nome_legado", "livro_legado", "id_legado", "chave"}`. `pipeline/aplicar_aliases_em_requires.py:42-56` (mapa de alias, consumidor a jusante) trata `historico[].id_legado` como "o vinculo mais forte". `specs/2026-07-30-grau-legado-nao-fundido.md` (a spec deste caminho novo) nao menciona `nome_legado`/`id_legado` em nenhum lugar -- ninguem decidiu que este caminho ficaria fora do padrao, o script simplesmente nao escreve os campos | documentado, nao consertado. Menor conserto plausivel: em `fundir_graus_legados.py:86-87`, trocar para `{"nome_legado": r.get("name"), "livro_legado": (r.get("source") or {}).get("book"), "id_legado": r["id"], "absorveu": r["id"], "por": "grau-legado-nao-fundido"}`, espelhando `fundir_renomeados.py:171-176` |
| V7 | unittest motor | `motor/testes/test_payload_do_app.py` | `test_o_payload_tem_todos_os_registros` (linha 50) | resolvido (cluster a) | apos regen, `python3 -m unittest discover -s motor/testes -t .` -> 98/98 OK | idem V1 |
| V8 | unittest motor | `motor/testes/test_payload_do_app.py` | `test_candidatos_sao_os_mesmos` (`slot='skill_feat'`, linha 74) | resolvido (cluster a) | idem V7 | idem V1 |
| V9 | unittest motor | `motor/testes/test_payload_do_app.py` | `test_candidatos_sao_os_mesmos` (`slot='general_feat'`, linha 74) | resolvido (cluster a) | idem V7 | idem V1 |
| V21 | portao 4 | `pipeline/portoes.py` | `portao_4_cobertura` (linha 300), baseline `pipeline/base/_cobertura.json` | **apodrecido** (bloqueado) | Re-rodei `python3 pipeline/portoes.py --fase final` (leitura, sem `--gravar-cobertura`): `feat 6239->6210, spell 1638->1628, background 521->514, equipment 6033->6011, weapon 1038->1032, trait 551->520, skill 33->17, ritual 151->150, total 20083->19961` -- deltas batem com a remocao do Kingmaker (`feat 31, trait 31, equipment 23, skill 16, spell 10, background 7, weapon 6, ritual 1`, `specs/2026-08-01-remover-kingmaker.md`, commit `6ee31b2`). A queda e a decidida e documentada; o teto/baseline (`_cobertura.json`) e que ficou para tras | **nao consertado**: regra dura da tarefa proibe `--gravar-cobertura` (bug ativo item 147, `portoes.py:814-826`, mistura a baseline de TODOS os portoes num run so). Fica vermelho ate o bug 147 ser corrigido e a baseline regravada por quem tem autorizacao |
| V22 | portao 8 | `pipeline/portoes.py` | `portao_8_artefato_citado` (linha 498) | **bug** | `git log --all -- docs/2026-08-01_linha-de-base-de-cobertura-kingmaker.md pipeline/testes/test_remover_kingmaker.py` retorna **zero commits** para os dois caminhos -- nunca foram criados (nao e caso de terem sumido depois de existir). `specs/2026-08-01-remover-kingmaker.md:509` cita o doc de baseline como entregavel (b) e `:574` cita o teste como criterio de prontidao (item 2, secao 9) -- os dois fazem parte do "como se prova que funciona" da propria spec | documentado, nao consertado (entregavel de spec, fora do escopo desta triagem e specs/** e area de outro agente). Menor conserto plausivel: criar os dois artefatos como a spec descreve (teste que confirma 0 registros com `source.book` contendo "kingmaker" e 0 prosa orfa; doc espelhando `docs/2026-08-01_linha-de-base-de-cobertura-fusao-42.md`), OU registrar a decisao de nao fazer em `pipeline/artefatos_perdidos.json` -- decisao do Igor, nao minha |
| V23 | portao 9 | `pipeline/portoes.py` | `portao_9_censo` (linha 676) | **indefinido** | mesma causa de V5 -- o unittest V5 e wrapper direto deste portao (mesma contagem, 7 categorias) | mesma acao de V5: nada, aguarda curadoria do Igor sobre `_kingmaker_ausencias.json` |
| V24 | portao 11 | `pipeline/portoes.py` | `portao_11_campo_critico` (linha 853), baseline em `pipeline/base/_cobertura*.json` | **apodrecido** (bloqueado) | Re-rodei `portoes.py --fase final` (leitura): `weapon.damage: 985 -> 979` (6 armas perderam o campo). Bate exato com a queda de `weapon` em V21 (1038->1032, as 6 armas do Kingmaker removidas tinham `damage`) -- mesma janela de commit, mesma decisao documentada | **nao consertado**: mesmo bloqueio de V21 (regravar baseline proibido pela regra dura / bug 147). Fica vermelho pelo mesmo motivo |

---

## Placar antes/depois (meu escopo: 9 unittest + 4 portoes)

| mecanismo | antes | depois | verdes a mais |
|---|---|---|---|
| unittest pipeline (`python3 -m unittest discover -s pipeline/testes -t .`) | 94/100 passaram (4 expected failures inclusos), **6 FALHANDO** | 96/100 (4 expected failures inclusos), **4 FALHANDO** | **+2** (V1, V2) |
| unittest motor (`python3 -m unittest discover -s motor/testes -t .`) | 95/98 passaram, **3 FALHANDO** | **98/98 OK, 0 FALHANDO** | **+3** (V7, V8, V9) |
| portoes (`python3 portoes.py --fase final`, leitura) | 6/11 passaram, 1 n/a, **4 FALHA** | 6/11 passaram, 1 n/a, **4 FALHA** (mesmos: 4, 8, 9, 11) | 0 |

**Total: 13 vermelhos no meu escopo -> 5 ficaram verdes (V1, V2, V7, V8, V9), 8
continuam vermelhos** (V3, V4, V5, V6, V21, V22, V23, V24).

Efeito colateral esperado: `pipeline/base/app/*` foi regerado (gitignored,
sem impacto no git) e `pipeline/base/relatorio_portoes_final.md` foi
reescrito de novo pela releitura em modo leitura do portoes.py (mesmo
arquivo que a medicao original ja tinha marcado como modificado -- nao
revertido, por regra da tarefa).

---

## Os 3 candidatos pedidos, resumo

1. **`test_nada_foi_deletado_na_fusao`** (V6) -- **BUG**. `fundir_graus_legados.py:86-87`
   grava `historico` sem `nome_legado`/`id_legado`, quebrando o padrao que o
   resto do sistema usa (`fundir_renomeados.py`) e que um consumidor a jusante
   (`aplicar_aliases_em_requires.py`) trata como vinculo forte. A spec do
   merge novo (`2026-07-30-grau-legado-nao-fundido.md`) nao decide tirar os
   campos -- so nao os menciona.

2. **Portao 8** (V22) -- **BUG**. `docs/2026-08-01_linha-de-base-de-cobertura-kingmaker.md`
   e `pipeline/testes/test_remover_kingmaker.py` sao entregaveis DECLARADOS
   na propria spec de remocao do Kingmaker (linhas 509 e 574) e `git log --all`
   confirma que nunca foram criados -- nao e perda, e trabalho da spec que
   ficou pela metade.

3. **`test_mechanized_e_derivado_de_grants`** (V4) -- **BUG**. 12 registros
   dessincronizados por 3 causas de codigo distintas, todas rastreadas a
   arquivo:linha em `docs/2026-08-01_custo-das-saidas-orcamento-e-mechanized.md`.
   Nenhum commit ou doc decide aceitar a divergencia -- pelo contrario, o
   proprio doc recomenda aposentar o campo (opcao B) e deixa o teste vermelho
   "ate a decisao".

**Cluster (a) era**: artefato de build LOCAL (`pipeline/base/app/index.json`)
gerado antes do commit que removeu o Kingmaker e nunca regerado depois.
Confirmado rodando `pipeline/emitir_app.py` isolado (nao e o build completo,
nao toca linha de base) -- 19.961 registros bateram exato com `base/index.json`,
e derrubou 5 dos 6 testes ligados a ele (V1, V2, V7, V8, V9). **V6** (o
6o vermelho de `test_reconciliar.py`, ligado por proximidade mas nao pela
mesma causa) e o candidato 1 acima, bug de verdade, nao staleness. E **V3**
(`test_o_nucleo_cabe_no_orcamento`) foi erroneamente agrupado no cluster (a)
pelo placar original -- continuou vermelho depois do regen, com numero
identico ao artefato stale, provando que a causa e outra (teto revogado sem
decisao de substituto).

---

## O que sobra e por que

**Indefinidos (3): V3, V5, V23.**
- V3 precisa que o Igor escolha entre as 3 saidas que
  `docs/2026-08-01_custo-das-saidas-orcamento-e-mechanized.md` ja mede e
  custeia (recomendacao do doc: A). Nao e mecanico -- exige decidir se o
  contrato vira "ratchet sobre a carga real" ou outra coisa.
- V5/V23 (mesmo portao, unittest e um wrapper do outro) precisam que alguem
  revise `pipeline/base/_kingmaker_ausencias.json` (127 itens, 7 categorias) e
  funda por uniao em `pipeline/censo_ausencias.json`, como a propria spec da
  remocao do Kingmaker descreve. Fragmento ja existe no disco, so falta a
  curadoria.

**Bugs documentados, nao consertados (3): V4, V6, V22.** Ver tabela acima
para causa-raiz, arquivo:linha e menor conserto plausivel de cada. Regra da
tarefa: bug de producao nao se conserta durante a triagem.

**Apodrecidos bloqueados (2): V21, V24.** Ambos sao consequencia direta e
esperada da remocao decidida do Kingmaker (mesma janela de commit que V4/V6/V22,
`specs/2026-08-01-remover-kingmaker.md`, commit `6ee31b2`). O conserto correto
e regravar a linha de base de cobertura -- que a regra dura desta tarefa
proibe explicitamente, porque `--gravar-cobertura` tem um bug ativo (item 147
do TODO, `portoes.py:814-826`, portao 10) que gravaria um piso ruim como nova
linha de base no mesmo run. Ficam vermelhos ate o bug 147 ser corrigido.

**Nenhum vermelho do meu escopo foi um teste apodrecido "consertavel"**
(assercao que so precisava ser atualizada para um contrato ja decidido, sem
bloqueio externo). Os dois que mais se pareciam com isso (V21, V24) tem a
decisao registrada mas a execucao do conserto tecnico bloqueada por regra
dura; os outros exigem decisao de negocio (V3) ou curadoria humana (V5/V23)
que nao me cabe simular.
