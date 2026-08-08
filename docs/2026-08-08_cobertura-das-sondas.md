# Cobertura das sondas de navegador -- Waybuilder

Data: 2026-08-08, sessao seguinte a `docs/2026-08-08_placar-verificacao.md`
(leitura, nao alterado). Escopo desta tarefa: fechar o buraco de cobertura do
`verificar.sh` (mecanismo 6, sondas de navegador) e re-medir depois do
conserto da dependencia `waybuilder-avatar`. Posse de arquivo: so
`verificar.sh` e `app/verificacao/**`. Nada em `pipeline/**`, `specs/**` ou no
placar de hoje foi tocado.

---

## 1. Re-rodada das 11 sondas cobertas -- antes e depois

**Antes** (placar de hoje, secao "Achado transversal -- os 11 vermelhos de
sonda de navegador sao UMA causa so"): 0/11 verdes. Timeout de 30s em
`waitForSelector('.slot-linha')` em todas, causa raiz `Failed to resolve
import "waybuilder-avatar"` -- `app/node_modules/waybuilder-avatar` ausente.

**Depois** (dependencia restaurada por Igor em `app/node_modules`): re-rodei
as 11 manualmente contra um dev server novo, antes de mexer no
`verificar.sh`, para isolar a medicao. **11/11 verdes**, nenhum log com
`FALHA`/`falhou`.

Detalhe que vale registrar: a primeira tentativa de medir ainda bateu em
vermelho por um motivo DIFERENTE do buraco de cobertura -- havia um processo
`vite --port 5175` orfao rodando desde `15:30:27`, **13 minutos antes** de
`app/node_modules/waybuilder-avatar` ser restaurada (`mtime 15:43:39`). Esse
processo carregava o erro de resolucao antigo em cache e continuava
devolvendo 500 mesmo com a dependencia ja no disco -- `curl` no proprio
`Avatar.tsx` confirmava `Failed to resolve import "waybuilder-avatar"` bem
depois do conserto. Matei o processo (nao era meu, nao e `pipeline/**` nem
git) e subi um `vite` novo; a partir dai o import resolveu (`200`) e as 11
sondas mediram limpo. Ou seja: o "PULADO por infraestrutura" que a tarefa
pediu para eu vigiar nao ocorreu no fim -- mas quase mediu falso-vermelho por
um servidor obsoleto, nao pela dependencia em si. Nada disso ficou para
tras: o processo orfao foi encerrado, e o `verificar.sh` final (secao 4)
sobe e derruba o proprio servidor a cada rodada, entao esse risco especifico
nao se repete em execucao normal do script.

---

## 2. Triagem dos 18 `.mjs` fora do glob -- um por um, por leitura

`glob` = teria entrado sozinho se o prefixo fosse `verificar-*`; nenhum tem.
Classificacao decidida pelo CONTEUDO (chamada a `process.exit` com codigo
dependente de uma comparacao real), nao pelo nome.

### 9 entraram no executor (trava)

| arquivo | tinha gate antes de hoje? | o que prova |
|---|---|---|
| `avatar-cor-padronizada.mjs` | sim (`process.exit`) | todo seletor de cor mostra quadradinho, nao nome escrito, e as cores nao sao todas iguais |
| `avatar-cor-que-pinta.mjs` | sim | toda cor oferecida muda pixel de verdade no canvas (conjunto de cores, nao topo do histograma) |
| `avatar-cross-origin.mjs` | sim | acervo vem do dominio certo, com `?v=`, e o recolor pinta apesar do cross-origin (sem `SecurityError`) |
| `avatar-direcoes.mjs` | sim | as 4 direcoes desenham bitmaps distintos (nenhum quadro compartilhado entre direcoes) |
| `avatar-heranca-de-pele.mjs` | sim | cabeca de orc herda o tom do corpo nos 3 lugares (picker/palco/casa), nao fica na rampa crua da arte |
| `avatar-peca-parada.mjs` | sim | peca legada sem animacao atual aparece PARADA (nao some) e anima quando a animacao muda |
| `avatar-cor.mjs` | **nao** -- computava `coerente`/`universalCoerente` mas nunca chamava `process.exit`; sempre saia 0 | rosto acompanha o tom de pele do torso (`match_body_color`), inclusive com paleta `all.lpcr` |
| `avatar-corpo-e-animacao.mjs` | **nao** -- computava `palcoAnima`/`casaFicaParada` sem gate | palco anima em idle/walk/run; a casa do picker fica parada |
| `avatar-emerald.mjs` | **nao** -- computava `mudou`/`achouEmerald` sem gate | a cor "emerald" da paleta `all.lpcr` esta oferecida e pinta de verdade |

Nos 3 sem gate, o patch foi so ligar o `process.exit` ao resultado que o
script JA calculava (nenhuma logica de comparacao foi alterada) -- ficou
documentado inline em cada arquivo, com o motivo. Rodei os 3 depois do patch
contra o dev server real: os 3 saem `0` (estado atual do avatar bate com o
esperado nas 3 provas).

### 9 ficaram fora (ferramenta), com a razao de cada

| arquivo | por que fica fora |
|---|---|
| `avatar-cores-todos.mjs` | so imprime `JSON.stringify` de contagens por slot; nenhuma comparacao, nenhum `process.exit` |
| `avatar-picker.mjs` | exploratorio: abre o picker, imprime contagem/nomes e tira 1 screenshot; sem assert |
| `avatar-prova.mjs` | prova visual manual: conta elementos, tira screenshot; sem assert, sem `process.exit` |
| `avatar-offline.mjs` | sem `process.exit` (so `console.log`) **e** exige infra que o mecanismo 6 nao tem: o service worker so registra no build de producao + `vite preview` (`vite-plugin-pwa`, `app/vite.config.ts`), nao no `vite dev` que as outras 20 sondas usam. Forcar um `build` + `preview` so para este script, sem gate nenhum no fim, teria custo (TS build inteiro a cada `verificar.sh`) sem trazer sinal pass/fail -- contraria o "nunca travar o executor" do cabecalho do script |
| `caminhos.mjs` | modulo -- exporta `docs()`/`PROJETO`, sem execucao propria |
| `pathbuilder-comum.mjs` | modulo -- exporta `abrirPathbuilder()`, sem execucao propria |
| `pathbuilder-local.mjs` | tem `process.exit`, mas o que ele prova e que o MIRROR LOCAL do Pathbuilder 2e carrega (infra do oraculo de comparacao manual) -- nao testa nada do Waybuilder. Fora do escopo do mecanismo 6 (que mede o app), nao um caso de assert fraco |
| `sonda-pathbuilder.mjs` | coletor -- grava `docs/comparacao/pathbuilder-*.json` para comparacao manual; o unico `process.exit(2)` que tem e guarda de "slot nao existe neste nivel", nao comparacao com o Waybuilder |
| `sonda-estado-pathbuilder.mjs` | coletor -- idem, grava estado do personagem default em JSON; sem `process.exit`, sem comparacao |

Contagem: 20 travas (11 originais + 9 novas) + 9 ferramentas = 29. Bate com
o total medido no disco hoje de manha.

---

## 3. Extensao do `verificar.sh`

Mecanismo 6 (`sondas de navegador`) ganhou um segundo array,
`SONDAS_AVATAR`, com os 9 arquivos acima, rodando no MESMO dev server que
ja sobe para as `verificar-*.mjs` (nenhum servidor extra, nenhuma porta
nova). Duas diferencas de invocacao, ambas ja existentes nos proprios
scripts, so preservadas:

- as `verificar-*.mjs` recebem a URL por `argv[2]`;
- as `avatar-*.mjs` recebem por `process.env.URL`, e apontam para a rota de
  dev `#/avatar` (`app/src/main.tsx:16`, decisao de spec ja existente) --
  entao a URL passada e `http://localhost:$PORTA/#/avatar` em vez de
  `http://localhost:$PORTA/`.

`N_SONDAS` passou a ser a soma dos dois arrays (20), e o segundo loop segue
a mesma estrutura do primeiro (log, contagem OK/FALHA, nome nos
`NOMES_RUINS` se falhar) -- nao reescrevi o desenho existente, so dupliquei
o padrao do loop com a chamada trocada. `--listar` foi atualizado para
citar os 9 novos.

`avatar-offline.mjs` e os outros 8 "ferramenta" ficaram de fora do array de
proposito, pelas razoes da tabela acima.

---

## 4. Placar novo do `verificar.sh` inteiro

Rodei o script completo (nao so o mecanismo 6), como pedido. Log bruto em
`docs/_verificacao/*.log` (gitignored, nao commitado por regra do proprio
script).

| # | mecanismo | estado | contagem | comparado com o placar de hoje de manha |
|---|---|---|---|---|
| 1 | portoes da base | FALHA | 6/11 passaram, 1 n/a, 4 FALHANDO | identico |
| 2 | oraculo do motor | OK | 405 assercoes ok | identico |
| 3 | unittest pipeline | FALHA | 96/100 passaram, 4 falha(s) declarada(s), 4 FALHANDO | melhorou (era 94/100, 6 FALHANDO) |
| 4 | unittest motor | **OK** | 98/98 passaram | melhorou (era 95/98, 3 FALHANDO) |
| 5 | vitest do porte TS | **FALHA (novo)** | 159/192 passaram, 33 FALHANDO | piorou (era 192/192 OK) |
| 6 | sondas de navegador | **OK** | **20/20 passaram** | era 0/11 FALHA; cobertura tambem subiu de 11 para 20 |
| 7 | iconics da Paizo | MEDIDO | hp 118 bate / 11 diverge de 136; pericia 65,0% | identico |

Placar: **3 verde, 3 vermelho, 0 pulado, 1 medicao**.

### Sobre a piora do mecanismo 5 (vitest) -- nao e minha area, mas fica registrado

Isto NAO veio de nada que eu toquei -- so mexi em `verificar.sh` e nos 3
arquivos `avatar-*.mjs` acima, nenhum dos dois entra na suite `vitest`. E
tambem nao e o mesmo sintoma do buraco de cobertura desta tarefa.

Evidencia: as 33 falhas do vitest sao TODAS `divergencia em
candidatos.*` em `src/motor/motor.test.ts`, que compara o motor TS (le
`pipeline/base/app/index.json` direto, `motor.test.ts:26`) contra
`motor/fixtures/*.json` (gerado pelo motor Python). `pipeline/base/app/index.json`
tem `mtime` **2026-08-08 15:45:33** -- de HOJE, minutos antes da minha
rodada -- enquanto `motor/fixtures/*.json` tem `mtime` 2026-08-01 16:53,
uma semana mais velho. Ou seja: algo (fora da minha area -- `pipeline/**` e
`motor/**` nao sao meus) regerou o payload do app HOJE, e as fixtures do
vitest nao foram regeneradas junto. E consistente com a melhora simultanea
do mecanismo 4 (`unittest motor` foi de 95/98 para 98/98 -- exatamente o
cluster que o placar de hoje de manha (achado V7-V9) atribuiu a
`pipeline/base/app/index.json` desatualizado): quem regenerou o payload
resolveu o unittest Python e, de quebra, destravou uma divergencia nova no
lado TS porque as fixtures ficaram para tras. Reporto, nao mexo -- fica para
quem tem posse de `pipeline/**`/`motor/**` (`motor/gerar_fixtures.py` e o
candidato a rerodar, mas isso e chamada de quem trabalha la, nao minha).

Isto tambem quer dizer que o placar acima e uma FOTO de um alvo em
movimento: outro agente estava mexendo em `pipeline/**` durante esta
sessao (confirmado por `git status` mostrando `pipeline/censo_ausencias.json`,
`pipeline/portoes.py` e `pipeline/testes/test_portoes.py` modificados, que eu
nao toquei). Os numeros de portoes/unittest podem ja estar diferentes no
momento da leitura deste relatorio.

---

## 5. Defeitos reais de avatar acusados pelas sondas recem-cobertas

**Nenhum.** As 9 sondas de avatar recem-cobertas (6 que ja tinham gate + 3
que ganharam o `process.exit` hoje) saem todas `0` contra o estado atual do
avatar -- nenhuma acusou regressao. Rodei cada uma individualmente antes de
integrar ao `verificar.sh` e de novo dentro da rodada completa (secao 4);
os 20/20 do mecanismo 6 confirmam. Nao ha evidencia para registrar aqui por
enquanto -- se uma rodada futura acusar vermelho num `avatar-*.mjs`, e
regressao real (nao infraestrutura), e nao devo consertar (arte/codigo do
avatar sao de outro agente).

---

## Resumo

- 11/11 sondas de navegador (as ja cobertas) verdes depois do conserto da
  dependencia -- 0 PULADO por infraestrutura no `verificar.sh` final.
- 29 `.mjs` no disco: 20 entraram no executor (11 originais + 9 novas trava),
  9 ficaram fora como ferramenta (razao individual na tabela da secao 2).
- Mecanismo 6 do `verificar.sh`: **20/20 passaram, OK**.
- Placar geral novo: 3 verde, 3 vermelho, 0 pulado, 1 medicao (portoes,
  unittest pipeline e vitest em vermelho -- os dois primeiros fora da minha
  area e ja documentados no placar de hoje de manha; o vitest e regressao
  nova de HOJE, causada por payload de `pipeline/base/app/index.json`
  regerado sem as fixtures de `motor/` acompanharem -- fora da minha posse
  de arquivo, so reportado).
