# Placar de verificacao -- Waybuilder

Data: 2026-08-08. Tarefa de MEDICAO (nao de conserto): rodar `verificar.sh` do
jeito que ele existe hoje, listar todo vermelho um por um e coletar evidencia
para adjudicar depois se cada um e bug de producao ou teste apodrecido.
Nenhum codigo foi alterado. `pipeline/build.sh` nao foi rodado.

Origem desta tarefa: `docs/2026-08-01_avaliacao-arquitetura.md`, achados P1 #5
(31 de 95 testes `unittest` vermelhos sem executor) e #10 (16 scripts
`app/verificacao/*.mjs` com assert real e nenhum executor).

---

## Placar por mecanismo

| # | Mecanismo | Comando | Estado | Tempo | Contagem |
|---|---|---|---|---:|---|
| 1 | portoes da base | `python3 pipeline/portoes.py --fase final` | FALHA | 8s | 6/11 passaram, 1 n/a, 4 FALHANDO |
| 2 | oraculo do motor | `python3 motor/teste_motor.py` | OK | 4s | 405 assercoes ok |
| 3 | unittest pipeline | `python3 -m unittest discover -s pipeline/testes -t .` | FALHA | 6s | 94/100 passaram, 4 falha(s) declarada(s) (expected failures), 6 FALHANDO |
| 4 | unittest motor | `python3 -m unittest discover -s motor/testes -t .` | FALHA | 24s | 95/98 passaram, 3 FALHANDO |
| 5 | vitest do porte TS | `npx vitest run` (em `app/`) | OK | 8s | 192/192 passaram |
| 6 | sondas de navegador | `node verificacao/verificar-*.mjs` contra dev server efemero | FALHA | 358s | 0/11 passaram, 11 FALHANDO |
| 7 | iconics da Paizo | `python3 motor/validar_iconics.py` | MEDIDO (nao reprova por design) | 2s | hp 118 bate / 11 diverge de 136; pericia 65,0% |

Placar do proprio script: **2 verde, 4 vermelho, 0 pulado, 1 medicao**. Todos
os 7 mecanismos rodaram -- o ambiente tinha `app/node_modules` e o Chromium do
Playwright ja instalados, entao nada caiu em PULADO.

Efeito colateral esperado (documentado no cabecalho do `verificar.sh` e
reproduzido aqui): `pipeline/base/relatorio_portoes_final.md` foi
sobrescrito pelo mecanismo 1 e ficou modificado na arvore de trabalho.
`docs/_verificacao/*.log` (todos os logs desta rodada) e gitignored e nao
aparece no `git status`. Nada disso foi revertido, por regra da tarefa.

---

## Achado transversal -- 6 dos 9 vermelhos de unittest sao o MESMO sintoma

Os 3 vermelhos de `unittest motor` e 3 dos 6 de `unittest pipeline` comparam
`pipeline/base/index.json` (o build atual, rastreado no git) contra
`pipeline/base/app/index.json` (o payload que `emitir_app.py` gera --
gitignored por inteiro, so o `_manifesto.json` e rastreado).

Medido: `base/app/index.json` tem **20.086** registros, `base/index.json` tem
**19.961**. Os 125 registros extras do payload sao TODOS registros que
saem da base atual (`only_build - only_app = 0`, ou seja build inteiro
CABE dentro do app) -- e 2 deles sao literalmente `wb:trait/kingdom` e outro id
com "kingmaker" no nome. O arquivo em disco (`mtime` 2026-08-01 15:32) e mais
velho que o commit que fundiu a saida atual, `6ee31b2 feat(pipeline): remover
Kingmaker (posicao 2 da fila, item 126)` (`base/index.json` tem `mtime`
2026-08-01 17:49, e ha commits depois disso: `fce448f`, `0561b6b`).

Ou seja: **`base/app/index.json` neste checkout e um artefato de build local
desatualizado**, gerado por uma rodada de `emitir_app.py` (passo 9 do
`build.sh`) anterior a remocao do Kingmaker, e nunca foi regerado depois. O
guard dos dois testes so checa `os.path.exists(APP)` -- existencia, nao
frescor -- entao um payload velho reprova em vez de ser pulado. Isto NAO e
evidencia de bug de producao nem de teste apodrecido: e um terceiro estado que
as 3 hipoteses pedidas nao cobrem bem, por isso os marco `indefinido` com esta
nota anexada. Rodar `emitir_app.py` de novo (fora do escopo desta medicao, e
`build.sh` completo esta proibido) deve fazer os 6 sumirem sem tocar em
codigo.

---

## Achado transversal -- os 11 vermelhos de sonda de navegador sao UMA causa so

Todos os 11 scripts falharam com o mesmo sintoma:
`page.waitForSelector: Timeout 30000ms exceeded ... waiting for locator('.slot-linha')`.
A classe `.slot-linha` existe no codigo-fonte atual
(`app/src/componentes/Slot.tsx:110`), entao nao e uma classe removida.

O log do servidor (`docs/_verificacao/6-servidor.log`) mostra a causa real: o
Vite quebra ANTES de renderizar qualquer coisa --

```
[vite] Internal server error: Failed to resolve import "waybuilder-avatar"
from "src/componentes/Avatar.tsx". Does the file exist?
```

`app/package.json:15` fixa `"waybuilder-avatar":
"github:igoresramos/waybuilder-avatar#v0.3.0"` (pino gravado pelo commit
`fce448f build: pinar o acervo na tag v0.3.0`), mas
`app/node_modules/waybuilder-avatar` **nao existe neste checkout** -- ou seja,
`npm install`/`npm ci` nao foi rerodado depois que essa dependencia entrou/mudou
de pino. Isso derruba o app inteiro (todo componente importa `App.tsx`, que
importa `Avatar.tsx`), e as 11 sondas timeoutam identicamente porque nenhuma
delas chega a ver o DOM renderizado.

Isto e UM problema de ambiente local (instalacao de node_modules
desatualizada em relacao ao `package.json`), nao 11 regressoes independentes
de UI. `verificar.sh:163` so checa `[ -d app/node_modules ]` (existencia da
pasta), nao se ela bate com o `package.json` -- por isso isto reprovou em vez
de ser PULADO. Marco os 11 como `indefinido` com esta causa unica anexada.

---

## Tabela de vermelhos, um por um

`hip.` = hipotese (`bug` / `apodrecido` / `indefinido`), nao veredito.

| id | mecanismo | arquivo | teste/portao | sintoma (1 frase) | evidencia coletada | hip. |
|---|---|---|---|---|---|---|
| V1 | unittest pipeline | `pipeline/testes/test_emitir_app.py` | `test_nao_perde_registro` | app payload tem 20086 registros, build tem 19961 | cluster do achado transversal acima -- `base/app/index.json` mtime 01/08 15:32, anterior ao commit `6ee31b2` (remover Kingmaker) e aos 2 commits seguintes | indefinido |
| V2 | unittest pipeline | `pipeline/testes/test_emitir_app.py` | `test_cada_kind_tem_a_propria_fatia` | kind `background`: app diz 521, manifesto/build diz 514 (diferenca = 7) | mesmo cluster; 7 e exatamente a contagem de `background` novos-sem-decisao que o portao 9 reporta hoje (ver V9) -- consistente com payload gerado antes da ultima passada de reconciliacao | indefinido |
| V3 | unittest pipeline | `pipeline/testes/test_emitir_app.py` | `test_o_nucleo_cabe_no_orcamento` | nucleo em 555.798 B gzip, orcamento 555.745 B (53 B acima) | mesmo cluster; payload stale carrega ~125 registros a mais (incl. Kingmaker), que empurram o gzip acima do orcamento de 0,53 MB | indefinido |
| V4 | unittest pipeline | `pipeline/testes/test_portoes.py` | `test_mechanized_e_derivado_de_grants` | 12 registros com `mechanized` != `bool(grants)` (ex. `wb:class-feature/greater-weapon-specialization-barbarian`) | `git log -S mechanized` mostra ultimo conserto dedicado em `d74a0d4 fix(waybuilder): mechanized solto em 26 registros` (28/07); commits depois disso (`e6d75b9` kind action, `0561b6b` censo de acoes) tocaram grants/derivacao sem tocar `mechanized`; nenhum commit ou doc decide aceitar estes 12 | bug |
| V5 | unittest pipeline | `pipeline/testes/test_portoes.py` | `test_ausencia_conhecida_do_censo_esta_declarada_com_motivo` | 7 categorias (`background`, `equipment`, `feat`, `ritual`, `skill`, `spell`, `trait`) tem ausencia nova vs censo do AoN sem entrada em `censo_ausencias.json` | `relatorio_portoes_final.md` lista os nomes por categoria (ex. `background`: Borderlands Pioneer, Brevic Noble...); `censo_ausencias.json` so tem 3 categorias decididas (`action`, `class-feature`, `heritage`, fechadas em `0561b6b`/doc `2026-08-01_portao-9-acoes-do-aon.md`); as 7 novas nao tem doc equivalente -- mecanismo funcionando como projetado, aguardando triagem | indefinido |
| V6 | unittest pipeline | `pipeline/testes/test_reconciliar.py` | `test_nada_foi_deletado_na_fusao` | `wb:equipment/cloak-of-illusions-greater` tem entrada em `historico` sem `nome_legado`/`id_legado` | a entrada vem de `pipeline/fundir_graus_legados.py:87` (`{"absorveu": r["id"], "por": "grau-legado-nao-fundido"}`), um merge path NOVO (spec `specs/2026-07-30-grau-legado-nao-fundido.md`, commit `b6c91e3`) que nunca grava esses 2 campos; a spec nao menciona `nome_legado`/`id_legado` em nenhum momento -- ninguem decidiu tirar o campo, o script novo simplesmente nao o escreve | bug |
| V7 | unittest motor | `motor/testes/test_payload_do_app.py` | `test_o_payload_tem_todos_os_registros` | `set(base_app.por_id) != set(BASE_BUILD.por_id)`, 10 ids so no app | mesmo cluster do achado transversal (V1-V3) -- mesmo arquivo `pipeline/base/app/index.json`, mesmo `mtime` stale | indefinido |
| V8 | unittest motor | `motor/testes/test_payload_do_app.py` | `test_candidatos_sao_os_mesmos` (`slot='skill_feat'`) | lista de candidatos diverge a partir do indice 15 (`kreightons-cognitive-crossover` vs `ambush-tactics`) | mesmo cluster -- app usa `Base(APP)` sobre o payload stale, que ainda contem feats removidos/renomeados | indefinido |
| V9 | unittest motor | `motor/testes/test_payload_do_app.py` | `test_candidatos_sao_os_mesmos` (`slot='general_feat'`) | lista de candidatos diverge a partir do indice 5 (`different-worlds` vs `civil-service`) | mesmo cluster | indefinido |
| V10-V20 | sondas de navegador | `app/verificacao/verificar-{busca-alias,companheiro,dano,divindade,eixos,familiar,ikons,magia,remap-por-slug,slot-concedido-generico,slots-de-criacao}.mjs` | as 11 sondas cobertas pelo glob | timeout de 30s esperando `.slot-linha`, nenhuma chega a ver o app | achado transversal acima -- Vite quebra em `Failed to resolve import "waybuilder-avatar"`; `app/node_modules/waybuilder-avatar` ausente apesar de `app/package.json` fixar `github:igoresramos/waybuilder-avatar#v0.3.0` desde `fce448f`; `[ -d app/node_modules ]` do `verificar.sh` nao detecta instalacao desatualizada | indefinido |
| V21 | portoes da base | `pipeline/portoes.py` | portao 4 -- cobertura caindo vs build anterior | `feat` 6239->6210, `spell` 1638->1628, `background` 521->514, `equipment` 6033->6011, `weapon` 1038->1032, `trait` 551->520, `skill` 33->17, `ritual` 151->150 (total 20083->19961) | queda bate exatamente com o escopo do commit `6ee31b2 feat(pipeline): remover Kingmaker` e da spec `specs/2026-08-01-remover-kingmaker.md`; a baseline de cobertura (`--gravar-cobertura`) nao foi regravada depois da remocao decidida | apodrecido |
| V22 | portoes da base | `pipeline/portoes.py` | portao 8 -- artefato citado que sumiu do disco | `docs/2026-08-01_linha-de-base-de-cobertura-kingmaker.md` e `pipeline/testes/test_remover_kingmaker.py`, citados em `specs/2026-08-01-remover-kingmaker.md`, nao existem no disco | `git log --all` para os dois caminhos nao retorna NENHUM commit -- os arquivos nunca foram criados, nao e caso de terem sido apagados depois; a spec (linhas 509 e 574) os descreve como entregaveis do proprio plano de remocao do Kingmaker | bug |
| V23 | portoes da base | `pipeline/portoes.py` | portao 9 -- kind ausente vs censo do AoN | mesmas 7 categorias/127 itens do V5, vistas pelo lado do portao (o unittest V5 e so um wrapper deste portao) | ver V5 | indefinido |
| V24 | portoes da base | `pipeline/portoes.py` | portao 11 -- campo critico ausente vs build anterior | `weapon.damage`: 985 -> 979 (6 armas perderam o campo vs build anterior) | mesma janela de commits do V21 (remocao do Kingmaker reduz `weapon` de 1038 para 1032, 6 delas tinham `damage`); nenhuma baseline nova gravada desde entao | apodrecido |

---

## O que ficou PULADO

**Nada ficou PULADO nesta rodada.** O ambiente ja tinha `app/node_modules`
(embora desatualizado -- ver achado transversal dos V10-V20) e o Chromium do
Playwright instalado, entao os 7 mecanismos rodaram ate o fim. Isso NAO
significa que a medicao esta completa: os 18 scripts de
`app/verificacao/*.mjs` fora do padrao `verificar-*.mjs` (ver secao seguinte)
nunca rodam, para nenhum estado -- eles simplesmente nao existem no radar do
placar, o que e diferente de PULADO (que pelo menos aparece).

---

## Cobertura de `app/verificacao/*.mjs` pelo `verificar.sh`

O mecanismo 6 usa `SONDAS=(app/verificacao/verificar-*.mjs)` -- so pega
arquivos com o prefixo `verificar-`. O diretorio tem **29** scripts `.mjs` no
total; o glob cobre **11**. Os outros **18** ficam de fora, sem executor,
exatamente a classe de problema que o achado P1 #10 da avaliacao de
arquitetura descreve (que falava em 16 -- 13 `avatar-*.mjs` novos entraram
depois de 2026-08-01):

- **13 `avatar-*.mjs`** (`avatar-cor.mjs`, `avatar-direcoes.mjs`,
  `avatar-cor-padronizada.mjs`, etc.) -- nasceram na feature do avatar
  (commits `59bedad` em diante, todos depois do doc de 01/08). Pelo menos 7 tem
  `process.exit`/array de `falhas` explicito no fim do arquivo -- sao testes
  de verdade com assert real (comparacao de pixel, assinatura de bitmap),
  so nao seguem o prefixo `verificar-`. Os demais (`avatar-prova.mjs`,
  `avatar-offline.mjs`, `avatar-picker.mjs`, `avatar-cores-todos.mjs`,
  `avatar-corpo-e-animacao.mjs`, `avatar-emerald.mjs`) parecem provas visuais
  (screenshot/contagem) sem confirmar o padrao de exit explicito na leitura
  rapida que deu tempo de fazer -- merece uma segunda passada antes de
  decidir se entram no glob.
- **`caminhos.mjs`** e **`pathbuilder-comum.mjs`** -- modulos importados por
  outros scripts (utilitario de path, abertura do Pathbuilder local), sem
  assert proprio. Corretamente fora do glob.
- **`pathbuilder-local.mjs`, `sonda-pathbuilder.mjs`,
  `sonda-estado-pathbuilder.mjs`** -- ferramentas de coleta ("colhe... e grava
  em JSON"), oraculo de comportamento do Pathbuilder para comparacao manual,
  nao scripts de pass/fail. Tambem corretamente fora do glob, mas nenhum
  outro mecanismo os cobre.

Nenhum dos 18 rodou nesta medicao (nao roda pelo `verificar.sh`, e rodar
manualmente exigiria decidir setup fora do escopo desta tarefa).

---

## Resumo numerico

- 7/7 mecanismos rodaram (0 PULADO).
- Placar: 2 OK, 4 FALHA, 1 MEDIDO (iconics, por design nunca sai 0).
- 24 itens vermelhos individuais catalogados: 9 unittest (6 pipeline + 3
  motor), 11 sondas de navegador, 4 portoes.
- Hipotese: 3 `bug`, 3 `apodrecido`, 18 `indefinido` (dos quais 15 -- V1-V3,
  V7-V9, V10-V20 -- caem em dois clusters de causa unica: payload de app
  desatualizado, e `node_modules` desatualizado em `app/`).
- `app/verificacao/*.mjs`: 29 no disco, 11 cobertos pelo `verificar.sh`, 18
  fora do radar (13 novos `avatar-*.mjs` desde 01/08, 5 pre-existentes ja
  citados no achado P1 #10).
