---
spec: perdao-seletivo-de-portao
project: waybuilder
version: 3
status: aprovada
revisao_3: '@3 (2026-08-08) -- passe adversarial sobre a IMPLEMENTACAO (commit
  19eb924), depois da spec ja aprovada. O nucleo sobreviveu: a trilha de
  auditoria e honesta em todo caminho (forca bruta, 6.176 combinacoes, zero
  violacoes), a guarda de fase cobre as duas flags e o portao 10 mede sem
  quebrar o `_PENDENTE`. Cairam duas coisas: (a) o parsing de `--motivo`
  aceitava valor comecando com `--`, entao esquecer o texto gravava a flag
  seguinte como motivo e saia 0 -- trilha nascendo com lixo; (b) a declaracao
  de que testar `main()` fim-a-fim exigiria fixture completa era FALSA, e sem
  esse teste a implementacao mais errada possivel (`if gravar or True:`)
  passava verde. Ambas consertadas em codigo antes de qualquer gravacao real.'
created: 2026-08-08
aprovada_em: 2026-08-08
aprovada_por: claude-code (opus), por delegacao do Igor na sessao de 2026-08-08 --
  decisao TECNICA (mecanismo de verificacao interno), nao de produto. As decisoes
  de produto desta sessao foram delegadas ao PO. As seis emendas do passe
  adversarial foram conferidas contra `pipeline/portoes.py` linha a linha antes
  da aprovacao
todo: 122
revisao: adversarial (2026-08-08) -- o nucleo sobreviveu ao ataque (CATRACAS =
  {4, 10, 11}, exclusao do portao 9, o bloqueio que a spec cria para o TODO
  121) e seis emendas foram incorporadas
  @2 (2026-08-08) -- emenda 1 (a mais grave): faltava guarda de fase em
  `--gravar-cobertura`/`--aceitar-queda` (`portoes.py:958`) -- rodar em
  `--fase pre-fusao` pulava os seis portoes que so existem em `final`
  (3, 4, 8, 9, 10, 11) como NAO SE APLICA, sem nenhum entrar em `falhou` nem
  `desligados`, e gravava `_cobertura.json` com as tres catracas jamais
  tendo comparado nada. Virou decisao propria (2), com trava propria.
  Emenda 2: o portao 10 ficava decorativo sob `--gravar-cobertura` -- fazia
  `return 0` antes de calcular `piorou` (`portoes.py:814-826`), entao
  regressao de `grants_completos` nunca entrava em `reprovados` e a rodada
  perdoava so 4/11 na pratica, gravando um piso ja podre. E a mesma familia
  do incidente que o comentario do proprio codigo documenta. Virou decisao
  propria (3), com trava propria. Emenda 3: nenhum dos 7 testes da v1
  exercitava o bloco de gravacao de `main()` -- so a funcao pura. O repo ja
  pagou por esse modo de falha (`test_portoes.py:253-259`, uniao de traits).
  O bloco vira funcao testavel a parte (decisao 7). Emenda 4: o banner no
  relatorio morre a cada rodada (`relatorio_portoes_final.md` e reescrito com
  `"w"` -- `portoes.py:985`), entao o motivo passa a gravar dentro de
  `_cobertura.json`, que e versionado (decisao 6); banner vira cortesia.
  Emenda 5: `decidir_perdao` passa a devolver o motivo da recusa como tag
  distinta, porque o `fora` que ela devolvia sob `desligados` nao significa
  "fora da catraca" -- podia conter portao de catraca pura bloqueado por
  fonte ausente, e uma mensagem que reusasse esse `fora` cegamente mentiria
  (decisao 4). Emenda 6: `--motivo` passa a ser parseado no mesmo estilo
  posicional de `--fase` (`portoes.py:914-915`), e os comandos de prova da v1
  -- que usavam `--motivo="x"` -- foram corrigidos para bater com essa forma
  (decisao 5)
---

# Spec -- `--aceitar-queda` perdoa so a catraca, nunca o invariante

## O defeito, e por que ele e urgente agora

`pipeline/portoes.py:964`:

```python
if "--aceitar-queda" in sys.argv and falhou and not desligados:
    print("  queda de cobertura aceita explicitamente (--aceitar-queda)")
    falhou = 0
```

`falhou` e um contador agregado dos 11 portoes. Zerar ele perdoa **qualquer**
portao vermelho na rodada, nao so a queda de cobertura que a flag foi feita
para aceitar. Um portao 3 (`requires` orfao) ou um portao 5 (`license`
ausente) vermelho na mesma rodada seria engolido em silencio -- e a linha de
base seria gravada a partir de um build defeituoso, que e exatamente o que o
comentario acima da flag diz que nao pode acontecer ("gravar depois de falhar
rebaixa a referencia e a regressao e acusada uma vez so").

O defeito ja estava registrado, com o patch sugerido, em
`docs/2026-08-01_linha-de-base-de-cobertura-fusao-42.md`. Nao foi aplicado
porque mudar comportamento de portao pede spec propria -- esta.

Fica urgente porque o item 121 do TODO precisa rodar
`portoes --gravar-cobertura --aceitar-queda` de novo para refixar a linha de
base apos a fusao passar de 42 para 45 pares, e hoje o portao 9 (censo do AoN)
ainda esta vermelho pela remocao do Kingmaker (`specs/2026-08-01-remover-kingmaker.md`,
secao 6). Com a flag como esta, essa rodada perdoaria qualquer coisa -- inclusive
o portao 9, que **nao deveria** ser perdoado por esta flag (decisao 1).

Um passe adversarial atacou a v1 desta spec. O criterio central sobreviveu --
os 11 portoes foram conferidos um a um contra o codigo, e `{4, 10, 11}` e de
fato o conjunto que compara contra o build anterior. Mas o passe achou um
buraco que contornava a spec inteira (decisao 2) e um segundo bug que
esvaziava a catraca na pratica (decisao 3), alem de tres correcoes de contrato
e uma de forma. Esta v2 incorpora as seis.

---

## 1. O conjunto perdoavel, membro a membro

`CATRACAS = {4, 10, 11}`. Nao e o conjunto dado por `docs/2026-08-01_linha-de-base-de-cobertura-fusao-42.md`
tomado de bandeja -- e o mesmo conjunto, confirmado contra o codigo hoje, mais
o portao 9 examinado explicitamente por causa da remocao do Kingmaker.

O criterio que separa quem entra de quem fica fora nao e "e sobre cobertura":
e **contra o que o portao compara**. Os tres da catraca comparam a base de
HOJE com uma linha de base gravada do BUILD ANTERIOR (`base/_cobertura.json`),
e por isso "cair" pode ser uma decisao (consolidar duplicata, remover
conteudo). Os outros oito comparam a base contra um criterio absoluto que nao
tem "build anterior" nenhum -- nao existe queda intencional de "license
ausente".

| portao | mede | compara contra | catraca? |
|---|---|---|---|
| 1 -- prov por campo | campo preenchido sem `prov` | criterio absoluto (schema) | nao |
| 2 -- level divergente | `level` sem `conflitos` registrado | criterio absoluto (AoN/Foundry) | nao |
| 3 -- `requires` orfao | id `wb:` que nao existe | criterio absoluto (ids da propria base) | nao |
| **4** -- cobertura | registros por kind | **`_cobertura.json`, build anterior** (`portoes.py:302-313`, docstring "nao cai em relacao ao build anterior") | **sim** |
| 5 -- `license` ausente | campo `license` | criterio absoluto (schema) | nao |
| 6 -- traits disjunto | conflito de traits pos-uniao | criterio absoluto (logica de conjuntos) | nao |
| 7 -- homonimo | so roda em `pre-fusao`, nao existe na fase `final` onde `--gravar-cobertura`/`--aceitar-queda` operam | -- | nao se aplica |
| 8 -- artefato citado | caminho no disco | criterio absoluto (existe/nao existe) | nao |
| **9** -- censo do AoN | kind/id ausente vs censo | **`censo_aon()`, o dump do AoN -- gabarito EXTERNO** (comentario do proprio codigo, `portoes.py:610`: "o unico gabarito EXTERNO") | **nao** -- ver abaixo |
| **10** -- `grants_completos` | registros sem resposta | **`_cobertura_grants.json`, build anterior** (docstring, `portoes.py:770`: "E uma CATRACA, no mesmo desenho do portao 4") | **sim**, autodeclarado |
| **11** -- campo critico | campo critico por kind | **`_cobertura.json`, build anterior** (`specs/2026-07-31-portao-de-campo-critico.md`: "mesma semantica do portao 4, um nivel abaixo") | **sim** |

### Por que o portao 9 fica de fora, apesar de ter caido pela remocao do Kingmaker

O portao 9 caiu (7 categorias, 122 ausencias) exatamente pelo motivo que a
propria `specs/2026-08-01-remover-kingmaker.md` (secao 6) ja tratou: "**o
portao 9 nao e catraca**". Ele nao pergunta "a base piorou desde o ultimo
build?" -- pergunta "existe conteudo no AoN que nunca entrou aqui?". Perdoar
essa pergunta com uma flag pensada para "eu sei que a cobertura caiu e aceito"
esconderia justamente o caso que o portao 9 existe para pegar: conteudo que
DEVERIA estar na base e nao esta, por acidente.

O remedio do portao 9 ja existe e ja e outro: uma entrada nomeada em
`pipeline/censo_ausencias.json`, com `motivo` e `ids_aceitos` -- o mesmo
mecanismo que fechou o portao 9 duas vezes neste projeto (`action`,
`docs/2026-08-01_portao-9-acoes-do-aon.md`; e o proprio Kingmaker, secao 6 da
spec de remocao). **Esta spec nao muda esse mecanismo.** O item 121 do TODO so
pode rodar `--aceitar-queda` depois de fundir o fragmento
`_kingmaker_ausencias.json` em `censo_ausencias.json` e confirmar que o
portao 9 voltou a **0** -- exatamente a ordem que a secao 6 daquela spec ja
descreve ("o passo 3 nao e opcional").

### Por que o portao 7 nao entra no conjunto nem precisa ser excluido

O portao 7 so roda na fase `pre-fusao` (`PORTOES`, `portoes.py:904`). Com a
guarda da decisao 2, `--gravar-cobertura` e `--aceitar-queda` passam a **sair
com erro** fora da fase `final` -- entao nunca chegam a ler `reprovados` numa
rodada onde o portao 7 esteja no ar. Portao 7 nunca precisa estar em
`CATRACAS` nem em lista de exclusao nenhuma.

---

## 2. A guarda de fase -- sem ela a spec inteira vaza (NOVO)

**O buraco.** `portoes.py:958`, `if "--gravar-cobertura" in sys.argv:`, nao
tem guarda de fase nenhuma. Em `--fase pre-fusao`, os portoes 3, 4, 8, 9, 10 e
11 sao pulados como `NAO SE APLICA` (`portoes.py:930-933`) -- **nao entram em
`falhou` nem em `desligados`**. Se os quatro portoes que rodam em pre-fusao
(1, 2, 5, 6, e o proprio 7) passarem, o bloco de gravacao roda igual e
reescreve `_cobertura.json` -- inclusive `por_campo_critico`
(`portoes.py:977`) -- com as tres catracas **jamais tendo comparado nada**
naquela rodada.

`build.sh:124` roda `pre-fusao` sem a flag, entao o buraco nao vem do script
de build: vem de CLI manual -- que e justamente o unico consumidor real da
flag (secao 8). Um `--gravar-cobertura` digitado por engano com `--fase
pre-fusao`, ou por habito de copiar o comando de uma sessao anterior, grava
uma linha de base que os tres portoes da catraca nunca mediram.

**Decisao.** Guarda dura, avaliada logo apos `fase` ser resolvida e validada
(mesmo bloco de `portoes.py:914-918`), antes de carregar a base:

```python
if fase != "final" and ("--gravar-cobertura" in sys.argv or "--aceitar-queda" in sys.argv):
    print("--gravar-cobertura/--aceitar-queda so valem em --fase final",
          file=sys.stderr)
    return 2
```

Mesma familia do erro de `--fase` invalida (`portoes.py:917`, sai 2 com
mensagem em stderr, nada toca disco). Nao precisa saber nada sobre
`reprovados` -- e checagem de uso, nao de resultado.

**Correcao de premissa.** A v1 desta spec afirmava que "as flags so tem
efeito na fase final" como se fosse fato ja garantido pelo codigo. Nao era --
era o comportamento que a **ausencia** de reprovados em pre-fusao produzia por
coincidencia (nenhum portao de catraca falha porque nenhum roda), nao uma
garantia. O teste que documentava isso (secao 7, teste 7) continua valendo,
mas agora prova a garantia que esta decisao adiciona, nao uma observacao
sobre o codigo como estava.

**Trava.** Teste que roda com `sys.argv` sintetico contendo `--fase
pre-fusao` e `--gravar-cobertura`, chamando `main()` (ou a funcao extraida na
decisao 7) diretamente -- afirma saida **2** e que `base/_cobertura.json` nao
muda de mtime.

---

## 3. O portao 10 mede regressao tambem sob `--gravar-cobertura` (NOVO)

**O buraco.** `portoes.py:814-826`: com `--gravar-cobertura` no argv, o
portao 10 seta `_PENDENTE["grants"]` e faz `return 0, detalhe` **antes** de
calcular `piorou` (linhas 832-836) -- o calculo fica inalcancavel nessa
rodada. Resultado: toda vez que `--gravar-cobertura` esta presente, o portao
10 sai verde **incondicionalmente**, mesmo que `sem_resposta` tenha piorado
muito.

Isso e o proprio defeito que esta spec existe para matar, so que por outra
porta. Se `sem_resposta` for de 0 para 500 numa rodada com
`--gravar-cobertura --aceitar-queda`, o portao 10 nunca entra em
`reprovados` -- `decidir_perdao` nao tem o que perdoar, a rodada passa
achando que so 4/11 caiu (ou nenhum), e `_cobertura_grants.json` grava 500
como piso novo **sem que ninguem tenha decidido aceitar aquilo**. E a mesma
familia do incidente que o proprio comentario do codigo registra
(`portoes.py:815-822`: "subia o piso de grants de 0 para 300 no mesmo run"),
so que na medicao, nao na escrita.

**Decisao.** O portao calcula `piorou` **sempre**, antes de olhar a flag; a
flag so decide o que fazer com o valor pendente para gravacao (mantendo a
protecao original de nao escrever em disco dentro do portao):

```python
hoje = sum(sem_resposta.values())
try:
    antes = json.load(open(LINHA_DE_BASE)).get("sem_resposta")
except (OSError, ValueError):
    antes = None

# ... monta `detalhe` como hoje ...

piorou = max(0, hoje - antes) if antes is not None else 0
if piorou:
    detalhe.insert(0, f"**PIOROU em {piorou} registros** -- alguem parou de "
                      f"responder `{CAMPO}`")

if "--gravar-cobertura" in sys.argv:
    _PENDENTE["grants"] = hoje
    detalhe.append(f"linha de base pendente ({hoje}) -- "
                   f"gravada no fim, se o run inteiro passar")
    return piorou, detalhe          # ANTES: `return 0, detalhe` -- fixo aqui

if antes is None:
    detalhe.append("sem linha de base -- rode com `--gravar-cobertura` "
                   "para fixar a de hoje. Nao reprova nesta rodada.")
    return 0, detalhe
return piorou, detalhe
```

O comportamento que a decisao original de gravar-fora-do-portao protegia
continua intacto: `_PENDENTE["grants"]` so vira arquivo em disco no fim de
`main()`, sob a guarda de `falhou or desligados` (`portoes.py:967`). O que
muda e que, com regressao, `piorou > 0` entra em `reprovados` -- e a partir
dai o mecanismo desta spec (decisao 4) e que decide se `--aceitar-queda` +
`--motivo` perdoa ou nao. Sem a flag `--aceitar-queda`, a rodada reprova como
qualquer outro portao vermelho.

**Trava.** Teste que monta `base` sintetica com `grants_completos` ausente
suficiente para produzir `hoje - antes > 0`, escreve `LINHA_DE_BASE`
sintetica com `antes` menor, seta `sys.argv` (ou monkeypatch equivalente)
contendo `--gravar-cobertura`, e chama `portao_10_cobertura_de_grants`
diretamente -- afirma `n > 0` (nao mais `0`).

---

## 4. O contrato observavel da flag

### O que muda no calculo

Hoje `main()` usa um contador agregado (`falhou += 0 if ok else 1`). Ele vira
um **conjunto de numeros de portao reprovados**:

```python
CATRACAS = {4, 10, 11}
...
reprovados = set()
...
        ok = n == 0
        if not ok:
            reprovados.add(num)
...
falhou = len(reprovados)   # mesma leitura de hoje, para o resto do main() nao mudar
```

### `decidir_perdao` devolve o motivo da recusa, nao so o conjunto (revisado)

A v1 tinha `decidir_perdao(reprovados, desligados) -> (perdoados, fora)`. O
passe adversarial achou uma mentira possivel: com `desligados` presente, a v1
devolvia `fora = reprovados` inteiro -- inclusive quando o unico reprovado e
`4`, que **e** catraca. Se `main()` imprimisse a mensagem generica "portao(s)
{fora} nao sao catraca" em cima desse `fora`, ela mentiria: o bloqueio nao veio
de `4` estar fora do conjunto, veio de `desligados`. `decidir_perdao` nao pode
devolver um `fora` ambiguo entre "esta fora da catraca" e "a fonte que mede
isso esta desligada" e deixar quem chama adivinhar.

```python
def decidir_perdao(reprovados: set, desligados: list) -> tuple[set, set, str]:
    """Devolve (perdoados, fora, motivo).

    `motivo` e '' quando `perdoados` nao esta vazio (ou quando `reprovados`
    esta vazio -- no-op). Nos outros dois casos ele diz POR QUE `fora` nao foi
    perdoado -- nunca inferir isso a partir de `fora` sozinho.
    """
    if desligados:
        return set(), set(reprovados), "fonte_desligada"
    fora = reprovados - CATRACAS
    if fora:
        return set(), fora, "fora_da_catraca"
    return set(reprovados), set(), ""
```

`main()` usa `motivo` para escolher a mensagem certa, nunca reconstroi a razao
a partir de `fora`:

- `motivo == "fonte_desligada"`: usa a mensagem que ja existe para fonte
  ausente ("linha de base NAO gravada -- portao(es) [...] nao medido(s)"),
  nao a de "nao sao catraca".
- `motivo == "fora_da_catraca"`: `--aceitar-queda NAO se aplica: portao(s)
  {fora} nao sao catraca -- nada foi perdoado`.
- `motivo == ""` com `perdoados` nao vazio: banner de perdao (decisao 6).
- `motivo == ""` com `reprovados` vazio: no-op silencioso, igual a hoje.

### O comportamento observavel

1. **`reprovados` e subconjunto nao-vazio de `CATRACAS`** (ex.: `{4}`,
   `{4, 11}`): perdoado. `stdout` imprime
   `queda de cobertura aceita explicitamente (--aceitar-queda) -- portao(s) {4, 11} -- motivo: "<texto de --motivo>"`.
   `falhou` vira 0 (se nao houver `desligados`), a linha de base e gravada com
   o motivo dentro (decisao 6), o processo sai com **0**.
2. **`reprovados` tem pelo menos um numero fora de `CATRACAS`** (ex.: `{3, 4}`):
   **nada** e perdoado. `stdout` imprime
   `--aceitar-queda NAO se aplica: portao(s) {3} nao sao catraca -- nada foi perdoado`.
   `falhou` continua com o valor real, a linha de base **nao** e gravada
   (mesma guarda que ja existe para `falhou or desligados`), o processo sai
   com **1**. E o comportamento que faltava: hoje esse cenario sai com 0 e
   grava a base mesmo assim.
3. **Ha `desligados`** (fonte ausente): a flag nunca se aplica, igual a hoje,
   mas a mensagem impressa e a de fonte ausente, nunca a de "nao sao catraca"
   -- mesmo que o unico reprovado seja um membro puro da catraca.
4. **`reprovados` vazio**: a flag e um no-op silencioso (nao ha o que
   perdoar), igual a hoje.

---

## 5. Exigir motivo por escrito -- `--motivo`, na mesma forma de `--fase`

**Decisao: sim**, sem mudar em relacao a v1. A flag passa a exigir
`--motivo <texto>` (nao vazio) sempre que `--aceitar-queda` e usada. Sem ele:
`portoes.py` imprime `--motivo e obrigatorio com --aceitar-queda` no stderr e
sai com **2** (erro de uso, mesma familia dos erros de `--fase` invalida e da
guarda de fase da decisao 2), antes de tocar em `reprovados`.

### A forma do argumento (revisado)

`portoes.py:914-915` ja parseia `--fase` posicionalmente --
`sys.argv[sys.argv.index("--fase") + 1]` -- **dois tokens de argv**, sem `=`.
A v1 desta spec propunha `--motivo="x"` (um token so) nos comandos de prova
sem declarar a forma de parsing em lugar nenhum, e as duas coisas nao batiam.

`--motivo` usa a **mesma forma de `--fase`**: `sys.argv[sys.argv.index("--motivo") + 1]`,
dois tokens. Chamado como:

```
python3 portoes.py --fase final --gravar-cobertura --aceitar-queda --motivo "texto do motivo"
```

(Aspas so por causa do shell, se o motivo tiver espaco -- nao fazem parte do
valor, ao contrario de `--motivo="x"`.) Todos os comandos de prova da secao 9
foram corrigidos para essa forma.

### Por que, e o custo

O projeto ja tem o habito -- `censo_ausencias.json` e `artefatos_perdidos.json`
exigem `motivo` por entrada, e os dois documentos de linha de base
(`docs/2026-08-01_linha-de-base-de-cobertura-fusao-42.md`) ja registram a mao
"por que a queda e aceitavel" toda vez que a flag roda. O problema e que hoje
isso e **disciplina, nao mecanismo**: nada impede rodar a flag sem escrever
nada. `docs/2026-08-01_todo-concluidos.md:31` e `docs/2026-08-01_fila-decidida.md:22`
ja citam "`--aceitar-queda` + motivo" como par -- o par ja existe na cabeca de
quem opera, so nao esta no codigo.

Custo: baixo. Uma leitura a mais de `sys.argv`, uma checagem de string vazia,
e o texto flui para o `print`, para o banner do relatorio (decisao 6) e para
`_cobertura.json` (decisao 6) -- nao cria arquivo novo, nao duplica
`censo_ausencias.json`. Nao substitui o documento em `docs/` que a operacao
continua escrevendo para casos que merecem prosa mais longa (tabela por kind,
evidencia); `--motivo` e o piso minimo mecanico, o documento continua sendo a
versao completa quando o caso pede.

---

## 6. O motivo sobrevive no artefato versionado, nao so no relatorio (revisado)

**O problema que a v1 nao via.** `relatorio_portoes_final.md` e reescrito do
zero a cada rodada -- `open(..., "w").write(...)` em `portoes.py:985`. O
banner que a v1 propunha morre no proximo `--fase final` sem flag nenhuma. Ele
so sobreviveria por **disciplina de commit** ("nao rode outra fase final sem
comitar o relatorio antes") -- que e a mesma coisa que esta spec inteira
existe para tirar da cabeca de quem opera e por no codigo.

**Decisao.** O motivo grava **dentro de `_cobertura.json`**, que so muda em
re-baseline e ja e versionado (`git ls-files` confirma):

```python
json.dump({"total": len(base),
           "por_kind": dict(collections.Counter(r.get("kind") for r in base)),
           "por_campo_critico": dict(_contar_campo_critico(base)),
           "gravacao": {"perdoados": sorted(perdoados), "motivo": motivo_txt}
                        if perdoados else None},
          open(COBERTURA, "w"), indent=1)
```

`"gravacao"` fica ausente (ou `None`) numa rodada limpa, sem perdao. Numa
rodada perdoada, carrega os numeros de portao perdoados e o texto de
`--motivo`, e so muda quando a proxima gravacao mudar -- exatamente o
historico que um commit de re-baseline deveria carregar de qualquer jeito.

**Verificado que e inerte para quem le o arquivo.** Portao 4 le so
`por_kind`/`total` (`portoes.py:307-312`); portao 11 le so `por_campo_critico`
(`portoes.py:871`). Nenhum dos dois itera as chaves do dict nem falha com
chave desconhecida -- `"gravacao"` pode existir sem afetar a comparacao dos
dois portoes que leem esse arquivo.

O banner no relatorio (mesmo padrao que ja existe para portoes `NAO MEDIDOS`,
`linhas.insert(3, ...)`, `portoes.py:954-956`) continua existindo, como
cortesia de leitura na hora -- mas deixa de ser a trava. A trava e o campo no
JSON.

```
- `--aceitar-queda` perdoou o(s) portao(es) **4, 11** (catraca) nesta rodada -- motivo: "<texto de --motivo>"
```

---

## 7. A trava real -- extrair o bloco de gravacao de `main()` (revisado)

### Por que os 7 testes da v1 nao travavam nada em `main()`

Os testes da v1 exercitavam `decidir_perdao` e `CATRACAS` -- funcao pura,
sem tocar `sys.argv` nem disco. **Nenhum** exercitava o bloco de `main()` da
linha 964 em diante. Uma implementacao que adicione `decidir_perdao`
corretamente mas deixe `falhou = 0` sem checar o resultado dela passaria
verde nos 7 testes da v1.

O repo ja pagou por esse modo de falha exatamente uma vez, e documenta:
`test_portoes.py:253-259` -- "Teste de funcao nao substitui invariante sobre
o artefato. A uniao de traits tinha teste unitario verde enquanto o dado
emitido continuava perdendo o parametro" (`TestUniaoDeTraitsNoArtefato`).

### Decisao

Extrair o bloco de gravacao **inteiro** (decisao de perdao + mensagens de
stdout + escolha de gravar ou nao) para uma funcao que `main()` so chama:

```python
def resolver_gravacao(falhou, desligados, reprovados, argv):
    """So decide e monta mensagens -- NAO toca disco.

    Devolve (codigo_saida, gravar: bool, motivo_txt: str | None,
    linhas_stdout: list[str]). `main()` grava `_cobertura.json` (com
    `motivo_txt` dentro, decisao 6) e `_cobertura_grants.json` somente se
    `gravar` vier True.
    """
```

Cobre os quatro caminhos: `--motivo` ausente com `--aceitar-queda` (sai 2,
`gravar=False`); `desligados` presente (nao grava, mensagem de fonte
ausente); `reprovados` com membro fora de `CATRACAS` (nao grava, mensagem
"nao sao catraca"); `reprovados` subconjunto de `CATRACAS` (grava, mensagem
de perdao com motivo).

O teste passa a chamar **essa funcao**, com `reprovados`/`desligados`/`argv`
sinteticos, afirmando o trio (codigo de saida, gravou ou nao, mensagem) --
nao mais so o retorno de `decidir_perdao` isolado.

**Estava declarado fora de escopo, e a declaracao era FALSA (@3).** A v2 dizia
que testar `main()` fim-a-fim exigiria fixture de base completa, porque `BASE`,
`BRUTOS` e `AON_DUMP` sao hardcoded a partir de `AQUI` (`portoes.py:28-31`) sem
parametro de injecao. O passe adversarial derrubou isso na pratica: monkeypatch
de `portoes.BASE`/`COBERTURA` mais quatro funcoes basta, com base sintetica em
tmpdir -- fixture nenhuma.

Isso importava porque a v2, sem esse teste, deixava passar verde a implementacao
mais errada possivel: `if gravar or True:` no bloco de gravacao de `main()`. A
decisao pura estava travada e a FIACAO nao -- exatamente o incidente que o repo
ja registra em `pipeline/testes/test_portoes.py:253-259` (teste de funcao verde
com dado emitido errado). `TestMainFimAFim` fecha isso, e foi validada pelo
unico criterio que vale: sabotar `main()` e ver o teste reprovar.

### Os testes, consolidados

Arquivo: `pipeline/testes/test_portoes.py`, classe `TestFlagAceitarQueda` (so
conjuntos sinteticos e `argv` sintetico, sem tocar `base/index.json`, sem
`skipUnless`) mais os testes que tocam `main()`/`portao_10` via `sys.argv`
sintetico:

1. `test_catraca_constante_e_4_10_11` -- afirma `portoes.CATRACAS == {4, 10, 11}`.
2. `test_perdoa_subconjunto_da_catraca` -- `decidir_perdao({4}, [])` e
   `decidir_perdao({4, 11}, [])`; afirma `perdoados` igual ao conjunto
   passado, `fora == set()`, `motivo == ""`.
3. `test_nao_perdoa_portao_fora_da_catraca` -- `decidir_perdao({3}, [])`;
   afirma `perdoados == set()`, `fora == {3}`, `motivo == "fora_da_catraca"`.
4. `test_nao_perdoa_mistura_de_catraca_com_invariante` --
   `decidir_perdao({3, 4}, [])`; afirma `perdoados == set()`,
   `fora == {3}`, `motivo == "fora_da_catraca"` -- **nada** e perdoado so
   porque parte do conjunto e catraca.
5. `test_nao_perdoa_com_fonte_desligada` -- `decidir_perdao({4}, [2])`;
   afirma `perdoados == set()` **e** `motivo == "fonte_desligada"`, nunca
   `"fora_da_catraca"` -- e o teste que prova a emenda 5: `4` e catraca pura,
   o bloqueio veio de `desligados`, a mensagem nao pode dizer "nao e catraca".
6. `test_conjunto_vazio_e_no_op` -- `decidir_perdao(set(), [])`; afirma
   `perdoados == set()`, `fora == set()`, `motivo == ""`.
7. `test_portao_7_nunca_aparece_em_reprovados_na_fase_final` -- monta
   `portoes.PORTOES`, afirma que o portao 7 tem fase `("pre-fusao",)`.
8. `test_guarda_de_fase_recusa_flags_fora_da_final` -- `argv` sintetico com
   `--fase pre-fusao --gravar-cobertura`; afirma saida **2** e que
   `_cobertura.json` nao muda de mtime (decisao 2).
9. `test_portao_10_mede_piorou_mesmo_gravando` -- base sintetica com queda de
   `grants_completos`, linha de base sintetica menor, `argv` contendo
   `--gravar-cobertura`; chama `portao_10_cobertura_de_grants` direto; afirma
   `n > 0` (decisao 3).
10. `TestResolverGravacao` (classe nova, decisao 7) -- quatro metodos, um por
    caminho de `resolver_gravacao`: perdao aplicado (grava, motivo correto),
    fora da catraca (nao grava), sem `--motivo` (sai 2, nao grava), fonte
    desligada (nao grava, mensagem de fonte ausente).

---

## 8. Migracao -- todo uso de `--aceitar-queda` encontrado, e o impacto

Busca: `grep -rn "aceitar-queda\|aceitar_queda" . --exclude-dir=.git` (todas as
extensoes, nao so `.py`/`.md`; nao ha uso fora dessas duas).

| onde | o que diz hoje | impacto da mudanca |
|---|---|---|
| `pipeline/portoes.py:964` | a implementacao do defeito original | alvo desta spec -- substituida pelos blocos das decisoes 2-7 |
| `specs/2026-08-01-remover-kingmaker.md:390` | regra operacional: "so usar `--aceitar-queda` depois de rodar sem flag e confirmar que os unicos vermelhos sao catracas" | **nenhum** -- vira comportamento automatico da flag, mecanismo em vez de disciplina |
| `specs/2026-08-01-remover-kingmaker.md:443` | comando exato do "passo 4" da sequencia obrigatoria, apos o portao 9 ja estar em 0 (passo 3) | **precisa de `--motivo <texto>`** (forma posicional, decisao 5) quando executado; sem isso falha com codigo 2. Atualizar o comando no momento de executar (TODO 121), nao nesta spec |
| `specs/2026-08-01-remover-kingmaker.md:538` | declara "a flag continua perdoando qualquer portao" como limitacao aberta | fica **desatualizado** quando o codigo mudar -- adendo de uma linha recomendado, fora do escopo desta spec |
| `specs/2026-07-30-colisao-por-fonte-repetida.md:67` | declara que a queda do portao 4 por consolidacao de duplicata "entra pela flag `--aceitar-queda`, que existe para exatamente este caso" | **nenhum** -- cenario e so portao 4, dentro de `CATRACAS` |
| `docs/2026-08-01_todo-concluidos.md:31` | registro historico de execucao passada | **nenhum**, log de evento ja fechado |
| `docs/2026-08-01_fila-decidida.md:22` | planejamento do proximo passo (mesmo assunto do TODO 121) | comando real, quando executado, precisa de `--motivo <texto>` |
| `docs/2026-08-01_prompt-correcao-13-itens.md:382` | prompt historico ja executado | **nenhum** |
| `docs/2026-08-01_linha-de-base-de-cobertura-fusao-42.md` | documento que origina o patch | **nenhum** -- registro do defeito que esta spec resolve; adendo de uma linha recomendado quando o codigo mudar |

Nenhum `.sh` do repo chama a flag (`build.sh` roda `pre-fusao` sem ela e
`final` sem ela -- a guarda da decisao 2 nao muda o comportamento de
`build.sh`). Nao ha CI. O unico consumidor programatico e quem digita o
comando a mao, e o TODO 121 e a proxima vez que isso acontece.

---

## O que esta spec NAO resolve, e declara

- **Nao adiciona portao a `CATRACAS`.** Se um dia `spell`/`feat`/`class`
  ganharem campo critico proprio (item 1 aberto de
  `specs/2026-07-31-portao-de-campo-critico.md`), a decisao de fazer esse
  novo portao catraca e dele mesmo, nao desta spec.
- **Nao muda o mecanismo do portao 9.** `censo_ausencias.json` continua sendo
  o unico remedio para ausencia contra o censo do AoN.
- **Nao cria arquivo de historico de quedas aceitas.** `_cobertura.json`
  guarda so a **ultima** gravacao (decisao 6); um documento em `docs/`
  continua sendo o registro completo, historico, quando o caso pede tabela e
  evidencia, como os exemplos ja existentes.
- ~~**Nao testa `main()` fim-a-fim.**~~ **CAIU em @3.** A justificativa
  ("exigiria fixture de base completa") foi derrubada pelo passe adversarial e
  o teste existe: `TestMainFimAFim`, com monkeypatch e base sintetica em
  tmpdir. Ver decisao 7.
- **Nao atualiza os documentos listados na secao 8 como desatualizados**
  (`specs/2026-08-01-remover-kingmaker.md:538`,
  `docs/2026-08-01_linha-de-base-de-cobertura-fusao-42.md`). Fica para o
  commit que implementa o codigo.
- **Nao adiciona `--motivo` a nenhum outro comando do pipeline.** So a
  `--aceitar-queda`, que e a unica flag que perdoa portao vermelho.

## Como se prova que funciona

1. `python3 pipeline/portoes.py --fase pre-fusao --gravar-cobertura`: sai com
   **2**, `stderr` contem `--gravar-cobertura/--aceitar-queda so valem em
   --fase final`, `_cobertura.json` **nao** muda de mtime (decisao 2).
2. `python3 pipeline/portoes.py --fase final --gravar-cobertura --aceitar-queda --motivo "x"`
   com portao 3 vermelho e portao 4 vermelho: sai com **1**, `stdout` contem
   `--aceitar-queda NAO se aplica: portao(s) {3}`, `_cobertura.json` **nao**
   muda de mtime.
3. Mesmo comando com so o portao 4 vermelho: sai com **0**,
   `_cobertura.json` e reescrito com `"gravacao": {"perdoados": [4], "motivo": "x"}`,
   `relatorio_portoes_final.md` ganha o banner com o motivo.
4. Mesmo comando sem `--motivo`: sai com **2**, nada e tocado no disco.
5. Base sintetica em que `grants_completos` piora de 0 para 500
   registros: `python3 pipeline/portoes.py --fase final --gravar-cobertura`
   (sem `--aceitar-queda`) sai com **1**, portao 10 aparece FALHOU com
   `PIOROU em 500 registros` -- nao mais verde por causa da flag (decisao 3).
   Com `--aceitar-queda --motivo "x"` e so essa regressao, sai **0** e
   perdoa, como qualquer outro membro da catraca.
6. `python3 pipeline/testes/test_portoes.py` -- os 10 pontos de trava da
   secao 7 verdes, nenhum `skipUnless` disparado nos que nao dependem de
   `base/index.json`.
7. Rodar a sequencia obrigatoria da secao 6 de
   `specs/2026-08-01-remover-kingmaker.md` (passos 3 e 4, com o portao 9 ja
   fechado por `censo_ausencias.json`) continua funcionando com
   `--motivo <texto>` (forma posicional) adicionado ao passo 4 -- confirma
   que a migracao da secao 8 nao quebra o proximo uso real (TODO 121).
