# Parecer do PO -- o substituto do orcamento do nucleo

Papel delegado pelo dono, mesmo mandato dos pareceres de 2026-08-02 e
2026-08-08 (`waybuilder-avatar/docs/`). Decisao final, salvo o gatilho da
secao 6. Escopo: `test_o_nucleo_cabe_no_orcamento`
(`pipeline/testes/test_emitir_app.py:62`), unico vermelho do unittest do
pipeline hoje (V3 da triagem `docs/2026-08-08_triagem-dos-vermelhos.md`).

## 1. A decisao

**O teto absoluto morre -- inclusive o da carga real. O teste passa a afirmar
CUSTO POR REGISTRO da carga que o cliente de fato baixa: a soma gzip das 58
fatias, dividida pelos registros do manifesto, nao passa de 75 bytes por
registro.** Hoje ela esta em 60,0. Violacao e falha dura de teste (build
reprova), e a resposta a violacao esta escrita na secao 4 -- ninguem precisa
convocar o dono para um teste vermelho.

O recorte "nucleo de 8 kinds" e a constante `ORCAMENTO_NUCLEO` sao
aposentados junto. Nenhum cliente baixa esse recorte: `carregarBase.ts:136-142`
monta a lista de kinds do manifesto e baixa **todas** as fatias. O teto de
0,53 MB foi revogado pelo dono em 2026-07-28
(`specs/2026-07-28-ui-pathbuilder.md:161`, "o importante e funcionar") e o
teste que o guarda mede, ha 4 dias, um contrato que nao existe.

## 2. O numero de hoje (medido, nao herdado)

Medicao por leitura de `pipeline/base/app/` e `pipeline/base/text/`
(reemitidos hoje 16:43, base 19.958 registros, 58 kinds), `gzip.compress`
sobre os bytes em disco -- a mesma conta do `emitir_app.py`. Sem rebuild,
sem `--gravar-cobertura`.

| o que | nao comprimido | gzip |
|---|--:|--:|
| nucleo (recorte antigo de 8 kinds) | 4.628.839 B (4,41 MB) | 555.851 B (0,530 MB) |
| carga real: todas as 58 fatias | 10.407.047 B (9,93 MB) | 1.196.932 B (1,141 MB) |
| `index.json` inteiro (nao e o que o app baixa) | 10.406.990 B (9,93 MB) | 1.185.138 B (1,130 MB) |
| prosa (`text/*`, sob demanda, fora da 1a carga) | 18.937.725 B (18,06 MB) | 4.368.094 B (4,166 MB) |

Custo por registro da carga real: **1.196.932 / 19.958 = 60,0 bytes gzip**.

O detalhe que encerra a discussao do teto antigo: o excesso do nucleo hoje e
**106 bytes** (555.851 contra 555.745) -- 0,019%. A remocao do Kingmaker
quase o deixou verde por acidente. Um gate que alterna de cor por flutuacao
de gzip, guardando um numero revogado, sobre um recorte que nenhum cliente
carrega, nao e controle: e ruido com pedigree.

Nota de registro: a spec do avatar cita prosa em 3,6 MB gzip; medido hoje sao
4,166 MB. Numero defasado em circulacao -- mesmo padrao do "280/521" do
parecer anterior. Nao muda decisao nenhuma daqui (a prosa nao viaja na
primeira carga e tem teste proprio), mas quem citar a spec deve citar o de
hoje.

## 3. Por que custo por registro, e nao outro teto

O que o projeto protege aqui: PWA sem backend, a primeira carga e o que o
jogador paga antes de montar ficha. E o corte do payload e por **lista
negra** (`test_o_que_monta_ficha_continua_inteiro` documenta: "campo novo
entra por padrao"). Essa escolha de design -- correta, para o app nao perder
dado novo em silencio -- tem um modo de falha embutido: um extrator novo
emite um campo gordo, ninguem o poe em `DESCARTAR`, e ele viaja para 20 mil
registros sem ninguem decidir isso. O teste de tamanho existe para ser o
contrapeso DESSA porta aberta. Entao ele precisa disparar em **inchaco por
registro**, e ficar quieto em **crescimento legitimo de conteudo**.

| criterio | dispara no vazamento de campo? | fica quieto quando a base cresce? | envelhece? |
|---|---|---|---|
| teto fixo no nucleo (status quo) | so se o campo cair nos 8 kinds | NAO -- foi exatamente como quebrou (item 111, kind `action`) | ja envelheceu; morto por decisao |
| teto fixo na carga real (A literal do doc de 2026-08-01, 1,25 MB) | sim | NAO -- ao ritmo de julho (~9.300 B/dia) a folga de 8,9% dura semanas | rapido; e a mesma conversa de novo com numero maior |
| ratchet puro ("nunca maior que o ultimo gravado") | sim | NAO -- todo pack novo legitimo exige regravar a linha; vira o bug 147 com outro nome | a cada commit de conteudo |
| **custo por registro <= 75 B gzip** | **sim -- campo vazado sobe a media da base inteira** | **sim -- registro novo traz seus proprios bytes; a razao fica parada** | so se o registro medio ficar legitimamente mais rico, que e lento e e decisao, nao acidente |

Historia recente como teste do criterio: o kind `action` (item 111, +3.185
bytes em 520 registros novos) quebrou o teto fixo e **nao** teria movido o
custo por registro (6 B/registro na fatia nova, bem abaixo da media). A
remocao do Kingmaker (-125 registros) tambem passaria limpa. Os dois eventos
que de fato aconteceram nas ultimas duas semanas eram conteudo legitimo, e o
criterio novo fica quieto nos dois. Ja um `requires_parseado` da vida vazando
de novo para todos os registros sobe a media na hora.

A folga: 75 contra 60,0 medidos e 25% de margem. Na base de hoje isso permite
a carga real ir a ~1,43 MB gzip antes de reprovar. Nao e numero magico: e
folga suficiente para variacao de compressao e campos pequenos deliberados,
e apertada o bastante para um campo de ~15 B/registro (na escala do
`requires_parseado`, que custava 13.127 B gzip na carga) consumir um quarto
dela e aparecer no radar de quem olhar o numero impresso na falha.

## 4. A nova afirmacao do teste, por extenso

Para quem for implementar, sem adivinhacao:

1. **Apagar** `ORCAMENTO_NUCLEO` (linha 31), a tupla `NUCLEO` (linhas 35-36)
   e `test_o_nucleo_cabe_no_orcamento` (linhas 62-68).
2. **Criar** `CUSTO_MAX_POR_REGISTRO_GZIP = 75` (bytes) e o teste
   `test_a_carga_real_cabe_no_custo_por_registro`, que afirma:

   > A soma de `por_kind[k]["gzip_bytes"]` sobre TODAS as fatias do
   > manifesto, dividida por `manifesto["registros"]`, e menor ou igual a
   > `CUSTO_MAX_POR_REGISTRO_GZIP`.

   A mensagem de falha imprime os tres numeros: soma gzip, registros, custo
   por registro calculado -- quem ler a falha nao pode precisar rodar nada
   para saber o tamanho do estouro.
3. **Cabecalho**: o bloco de comentario do teste cita o adendo da spec
   (`specs/2026-07-28-ui-pathbuilder.md:161`, teto absoluto revogado pelo
   dono) e este parecer -- para o teto de 0,53 nao ser ressuscitado por quem
   so ler o codigo. O item 3 da lista do docstring do arquivo ("o nucleo cabe
   no orcamento") muda para "a carga real nao incha por registro".
4. Nada mais muda: `test_a_prosa_nao_viaja_junto`,
   `test_o_indice_do_app_e_bem_menor_que_o_de_build` e
   `test_nao_perde_registro` continuam guardando as outras faces (prosa sob
   demanda, poda contra o indice de build, contagem).

**O que acontece na violacao:** o unittest reprova e o build para -- gate
duro, nao aviso. A resposta e de engenharia, em dois caminhos, sem convocar
o dono:

- **Se for vazamento** (campo novo sem consumidor em `app/src/` ou `motor/`):
  entrada em `DESCARTAR` (`pipeline/emitir_app.py:41`). E o caso esperado.
- **Se for dado novo legitimo e pesado** (campo com consumidor real): sobe-se
  a constante NO MESMO commit que introduz o campo, com a medicao nova no
  comentario da constante. Recalibrar o guarda de eficiencia e decisao de
  engenharia com registro, nao decisao de dono -- o dono ja decidiu a parte
  dele em 2026-07-28: tamanho absoluto nao e mais restricao de projeto.

**O que sobe ao dono:** so a conversa de produto, e ela tem gatilho proprio
na secao 6 -- nao mora no teste.

## 5. O que descartei, e por que

- **B do doc de 2026-08-01 (subir o teto do nucleo para 0,55 MB):** paga 1
  linha para manter a medicao no recorte que nenhum cliente baixa, e ao
  ritmo medido a conversa volta em semanas. Com o excesso de hoje em 106
  bytes, seria ainda pior: um teto que "passa por 3%" nao protege nada e
  ressuscita a ilusao de que 0,53 MB significa algo.
- **C (cortar `legado_de`/`historico`/`requires_parseado` ate caber):**
  cortar auditabilidade para perseguir uma meta que o dono revogou por
  escrito. `requires_parseado` esta em `TRI_ESTADO` por decisao registrada;
  `historico` e o vinculo que a fusao acabou de criar para ficha salva com
  id aposentado. Se tamanho voltar a ser meta de projeto, essa lista de
  cortes ja esta medida no doc de 2026-08-01 -- mas ai a decisao e do dono,
  nao do teste.
- **A na letra (teto fixo de 1,25 MB na carga real):** numero certo, regua
  errada. Corrige O QUE se mede (a carga real, avanco que este parecer
  preserva) mas mantem COMO se mede (teto absoluto), que e o mecanismo que
  acabou de apodrecer. A base mudou de tamanho tres vezes em duas semanas
  (20.083 -> 19.961 -> 19.958) e vai mudar de novo; todo teto absoluto aqui
  tem prazo de validade e ninguem anota o prazo.
- **Ratchet puro sobre a carga real:** "nunca piorar que o ultimo gravado"
  reprova crescimento legitimo de conteudo e obriga regravacao de linha de
  base a cada pack -- o projeto ja tem um mecanismo desse apodrecido e
  bloqueado por bug (portao 4 / item 147). Nao se instala uma segunda
  instancia do mesmo problema.
- **Gate so de aviso (warn sem falha):** aviso que nao para nada e log que
  ninguem le. A historia deste repo e explicita: portao verde por
  complacencia e o defeito nomeado; aviso amarelo permanente e o mesmo
  defeito com outra cor.

## 6. Riscos aceitos e gatilhos

- **75 e calibragem inicial, nao verdade revelada.** Se o custo por registro
  cruzar ~70 B por acumulo lento de campos pequenos legitimos (sem um
  vazamento identificavel), a folga real tera encolhido em silencio.
  **Gatilho:** ao tocar a constante pela segunda vez em recalibracao
  legitima, parar e reabrir a conversa de produto -- duas subidas seguidas
  significam que o registro medio esta engordando por tendencia, nao por
  evento, e ai e curva de produto, nao ruido de teste.
- **O criterio e cego a explosao de CONTAGEM de registros.** 30 mil registros
  a 60 B/registro passam limpos. Aceito de proposito: contagem de registro e
  decisao deliberada de pipeline (packs entram por extrator, com spec), nao
  acidente -- e `test_nao_perde_registro` trava a contagem do payload na do
  build. O dia em que a carga real total incomodar o jogador e conversa de
  produto com o dono; o marco de referencia fica registrado aqui: **hoje, a
  primeira carga completa custa 1,141 MB gzip (9,93 MB para parsear) e a
  prosa 4,166 MB gzip sob demanda**. Se a primeira carga passar de ~2,5 MB
  gzip, alguem deve levar a conversa ao dono -- por juizo, nao por gate.
- **O manifesto e a fonte da conta.** O teste novo le `gzip_bytes` do
  manifesto, nao o disco. A guarda contra manifesto mentiroso ja existe
  (`test_o_arquivo_gravado_bate_com_o_manifesto`) e cobre o indice; se um
  dia a fatia divergir do declarado, estende-se aquela guarda, nao esta.
