"""Testes dos portoes de qualidade.

O risco que estes testes cobrem nao e o portao reprovar quem deve reprovar --
e o portao PASSAR por acidente, medindo conjunto vazio ou campo que nunca
existe. Foi o que aconteceu na v1 com o portao 7 (procurava duplicata depois de
a duplicata ter sido eliminada) e com o relatorio de prosa (dividia pelo
subconjunto ja processado).

Estes testes rodam sobre o artefato real quando ele existe; sem base emitida,
sao pulados em vez de dar falso verde.
"""
import json
import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

import comum  # noqa: E402

BASE = os.path.join(RAIZ, "base", "index.json")


@unittest.skipUnless(os.path.exists(BASE), "base ainda nao emitida")
class TestInvariantesDaBase(unittest.TestCase):
    """Invariantes sobre o dado emitido.

    Os marcados `expectedFailure` sao promessas da spec v2, que nasceu na linha
    paralela de 2026-07-27 e NAO foi adotada aqui (esta linha segue a v1, com
    `mechanized` e sem espelho rank/level). Ficam no lugar, com o numero
    medido, porque um deles virar verde e o sinal de que a decisao de schema
    foi tomada -- o unittest acusa "unexpected success" e o marcador sai.
    Ver docs/2026-07-27_duas-linhas-merge-pendente.md.
    """

    @classmethod
    def setUpClass(cls):
        with open(BASE) as fh:
            cls.base = json.load(fh)
        cls.ids = {r["id"] for r in cls.base}

    def test_prov_nunca_e_desconhecida_nem_vazia(self):
        # `prov` existe para dizer de onde o campo veio. "desconhecida" e um
        # nao-resposta que passa pelo portao 1 sem informar nada. Medido em
        # 2026-07-27: 684 campos com "desconhecida" (313 grants, 308 requires,
        # concentrados em background) e 128 com prov vazio.
        ruins = [(r["id"], c) for r in self.base
                 for c, p in (r.get("prov") or {}).items()
                 if not p or "desconhecida" in str(p)]
        self.assertLessEqual(len(ruins), 12,
                             f"{len(ruins)} prov sem fonte -- piora conhecida de 12")

    @unittest.expectedFailure
    def test_nenhum_prov_desconhecida(self):
        # GAP DA SPEC v2: o vocabulario fechado (`<fonte>` ou
        # `<fonte>~inferido:<regra>`) nao vale aqui -- esta linha usa
        # `inferida:livro`, `derivado:gate-de-nivel`, `aon+foundry`. Sao 17.488
        # ocorrencias legitimas nesta convencao. Adotar o vocabulario da v2 e
        # decisao de schema, nao correcao de bug.
        ruins = [(r["id"], c, p) for r in self.base
                 for c, p in (r.get("prov") or {}).items()
                 if not comum.prov_valido(p)]
        self.assertEqual(ruins[:5], [], f"{len(ruins)} prov fora do vocabulario")

    def test_traits_nunca_e_null(self):
        # eram 66 (39 class-feature, 27 class). Decidido medindo as fontes:
        # ausencia real, nao desconhecimento (Foundry 0/66, AoN 2/66 -- e nesses
        # 2 o "trait" e so a raridade, que ja vive em `rarity`).
        nulos = [r["id"] for r in self.base if r.get("traits") is None]
        self.assertEqual(nulos[:5], [], f"{len(nulos)} registros com traits null")

    def test_spell_tem_rank_e_level_espelhados(self):
        # decidido medindo as fontes: as TRES usam `level` e NENHUMA usa `rank`
        # (AoN 2.461/2.461, Foundry 1.802/1.802, pf2etools 2.055/2.055;
        # Fireball e level 3 nas tres). `rank` e a palavra da prosa remaster.
        quebrados = [r["id"] for r in self.base
                     if r.get("kind") == "spell" and r.get("rank") is not None
                     and r.get("level") != r.get("rank")]
        self.assertEqual(quebrados[:5], [])

    def test_superseded_by_aponta_para_registro_existente(self):
        orfaos = [(r["id"], s) for r in self.base
                  for s in (r.get("superseded_by") or []) if s not in self.ids]
        self.assertEqual(orfaos[:5], [])

    def test_id_unico(self):
        self.assertEqual(len(self.ids), len(self.base))

    def test_kind_sem_grants_nao_responde_false(self):
        # `false` significa "perdi mecanica", e kind que nao produz grants nao
        # pode ter perdido nada
        ruins = [r["id"] for r in self.base
                 if r.get("kind") in comum.KINDS_SEM_GRANTS
                 and r.get("grants_completos") is False]
        self.assertEqual(ruins[:5], [])

    def test_todo_registro_responde_grants_completos(self):
        # Assercao DURA, e nao catraca. O portao 10 e catraca porque servia
        # para descer de 8.360 registros mudos sem deixar o build vermelho no
        # caminho; chegando a zero, tolerancia so serviria para deixar um kind
        # novo entrar mudo de novo. `null` CONTA como resposta -- e o terceiro
        # estado da spec ("a fonte nao declarou mecanica"), nao ausencia.
        # Spec: specs/2026-07-30-cobertura-de-grants-completos.md
        import collections
        mudos = collections.Counter(r.get("kind") for r in self.base
                                    if "grants_completos" not in r)
        self.assertEqual(dict(mudos), {},
                         f"{sum(mudos.values())} registros sem o campo")

    def test_tactic_e_class_kit_declaram_perda(self):
        # Os dois kinds tem mecanica real que a linguagem de `grants` nao sabe
        # expressar -- perda declarada, entao `false`. Herdar o `null` de
        # `aon_kinds.converter()` diria "a fonte nao declarou", que e falso.
        for kind, esperado in (("tactic", 37), ("class-kit", 32)):
            regs = [r for r in self.base if r.get("kind") == kind]
            self.assertEqual(len(regs), esperado, f"censo de {kind} mudou")
            self.assertEqual([r["id"] for r in regs
                              if r.get("grants_completos") is not False][:5], [])

    def test_equipamento_sem_doc_do_foundry_responde_null(self):
        # ausencia de fonte nao e perda: item que so existe no AoN nao tem rule
        # element para converter, entao `false` seria acusar o pipeline de um
        # erro que nao cometeu.
        ruins = [r["id"] for r in self.base
                 if r.get("kind") in ("equipment", "weapon", "armor", "shield")
                 # `foundry_ambiguo` CONTA como doc do Foundry: o extrator
                 # casou e converteu as rules normalmente, e so depois
                 # `desmembrar_colisoes.py` renomeia a chave ao separar dois
                 # registros que disputavam a mesma identidade. Sao 9 itens que,
                 # sem esta linha, o teste acusaria de mentir sobre a fonte.
                 and not (r.get("xref") or {}).get("foundry")
                 and not (r.get("xref") or {}).get("foundry_ambiguo")
                 # sentinela: chave AUSENTE nao vale como `null`, senao o teste
                 # passa por vacuo justamente enquanto o campo nao existe
                 and r.get("grants_completos", "<ausente>") is not None]
        self.assertEqual(ruins[:5], [])

    def test_mechanized_e_derivado_de_grants(self):
        # enquanto `mechanized` existir, a spec v1 define `mechanized ==
        # bool(grants)`. Se um dia divergir, o campo virou declaracao solta.
        ruins = [r["id"] for r in self.base
                 if "mechanized" in r and bool(r["mechanized"]) != bool(r.get("grants"))]
        self.assertEqual(ruins[:5], [], f"{len(ruins)} registros com mechanized solto")

    @unittest.expectedFailure
    def test_mechanized_nao_voltou(self):
        # GAP DA SPEC v2: `mechanized` seria substituido por
        # `grants_completos` + `requires_parseado` (null = nao se aplica).
        # Aqui os 19.738 registros ainda tem `mechanized` e nenhum tem os dois
        # campos novos. E troca de schema, com impacto no motor.
        sobrou = [r["id"] for r in self.base if "mechanized" in r]
        self.assertEqual(sobrou[:5], [])

    def test_source_book_sem_lixo_bruto(self):
        sujos = [r["id"] for r in self.base
                 if "\r" in ((r.get("source") or {}).get("book") or "")
                 or "\n" in ((r.get("source") or {}).get("book") or "")]
        self.assertEqual(sujos[:5], [])

    def test_uma_grafia_por_livro(self):
        # DEFEITO ABERTO, 2 obras de 236: `Lost Omens: Pathfinder Society
        # Guide` x `Pathfinder Lost Omens Pathfinder Society Guide` e o mesmo
        # par para `The Grand Bazaar`. Nao e o normalizador que falha (os dois
        # caem na mesma chave) -- e `canonico_livros.json`, gerado so a partir
        # do dump do AoN: essas duas obras nao tem entrada la, entao
        # `canonizar_livro` devolve a grafia de entrada e as duas sobrevivem.
        # Some quando o dump for regerado com fallback (ver TODO).
        por_chave = {}
        for r in self.base:
            livro = (r.get("source") or {}).get("book")
            if livro:
                por_chave.setdefault(comum.chave_livro(livro), set()).add(livro)
        ambiguos = {k: v for k, v in por_chave.items() if len(v) > 1}
        self.assertLessEqual(len(ambiguos), 2, ambiguos)


@unittest.skipUnless(os.path.exists(BASE), "base ainda nao emitida")
class TestPortoesMedemAlgo(unittest.TestCase):
    """Portao que passa sobre conjunto vazio nao esta medindo nada."""

    @classmethod
    def setUpClass(cls):
        with open(BASE) as fh:
            cls.base = json.load(fh)

    def test_ha_registro_com_duas_fontes_para_o_portao_8_medir(self):
        multi = sum(1 for r in self.base
                    if len([k for k in (r.get("xref") or {})
                            if k in ("aon", "foundry", "pf2etools")]) >= 2)
        self.assertGreater(multi, 1000)

    def test_ha_conflito_registrado_para_o_portao_2_medir(self):
        com_conf = sum(1 for r in self.base if r.get("conflitos"))
        self.assertGreater(com_conf, 100)

    def test_ha_referencia_wb_para_o_portao_3_medir(self):
        # o portao 3 conta orfaos; se `requires` nao citasse nenhum id `wb:`,
        # ele passaria por conjunto vazio. Medido: 4.206 citacoes.
        def refs(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k == "has" and isinstance(v, str):
                        yield v
                    else:
                        yield from refs(v)
            elif isinstance(o, list):
                for x in o:
                    yield from refs(x)

        citados = sum(1 for r in self.base for x in refs(r.get("requires"))
                      if str(x).startswith("wb:"))
        self.assertGreater(citados, 1000)

    def test_o_censo_do_aon_mede_o_kind_ausente(self):
        # o portao 9 e o unico gabarito EXTERNO: os outros comparam a base com
        # ela mesma. Se o censo vier vazio ou a lista de fora-de-escopo comer
        # tudo, ele passa medindo nada -- que e o defeito que os portoes
        # existem para pegar.
        import portoes
        censo = portoes.censo_aon()
        self.assertGreater(len(censo), 20, "censo do AoN quase vazio")
        emescopo = [c for c in censo if c not in portoes.FORA_DE_ESCOPO]
        self.assertGreater(len(emescopo), 25, "fora-de-escopo comeu o censo")
        # e tem de continuar enxergando os dois kinds que so ele achou
        self.assertIn("tactic", censo)
        self.assertIn("class-kit", censo)
        self.assertGreaterEqual(len(censo["tactic"]), 37)

    def test_ausencia_conhecida_do_censo_esta_declarada_com_motivo(self):
        import portoes
        caminho = os.path.join(os.path.dirname(BASE), "..", "censo_ausencias.json")
        with open(os.path.normpath(caminho)) as fh:
            declarado = json.load(fh)["ausencias"]
        for cat, reg in declarado.items():
            self.assertTrue(reg.get("motivo"), cat)
            self.assertTrue(reg.get("ids_aceitos"), cat)
        n, _ = portoes.portao_9_censo(self.base, {})
        self.assertEqual(n, 0, "ausencia nova no censo do AoN")

    def test_os_portoes_que_dependem_de_fonte_nao_passam_por_ausencia(self):
        # o defeito que estava vivo: sem o dump do AoN em disco os portoes 2 e
        # 7 devolviam 0 ocorrencias -- isto e, PASSAVAM -- em vez de dizer que
        # nao mediram nada. Agora devolvem None e o main() reporta NAO MEDIDO.
        import portoes
        vazio = {"aon": {}, "foundry": {}}
        for num, _, fn, _ in portoes.PORTOES:
            if num in (2, 7):
                n, _detalhe = fn(self.base, vazio)
                self.assertIsNone(n, f"portao {num} passou sem fonte para medir")


@unittest.skipUnless(os.path.exists(BASE), "base ainda nao emitida")
class TestUniaoDeTraitsNoArtefato(unittest.TestCase):
    """Teste de funcao nao substitui invariante sobre o artefato.

    A uniao de traits tinha teste unitario verde enquanto o dado emitido
    continuava perdendo o parametro do trait -- porque a uniao rodava numa
    camada onde ja chegava uma fonte so. Este teste le a base de verdade.
    """

    @classmethod
    def setUpClass(cls):
        with open(BASE) as fh:
            cls.base = json.load(fh)

    def test_bastard_sword_mantem_o_dado_do_trait(self):
        bs = [r for r in self.base if r["id"] == "wb:weapon/bastard-sword"]
        self.assertTrue(bs, "wb:weapon/bastard-sword sumiu da base")
        self.assertIn("two-hand-d12", bs[0].get("traits") or [])

    def test_parametrizado_absorve_o_base_na_base_inteira(self):
        # nenhum registro pode ter os dois: o parametrizado engole o base
        ruins = [r["id"] for r in self.base
                 if "two-hand" in (r.get("traits") or [])
                 and any(t.startswith("two-hand-") for t in r["traits"])]
        self.assertEqual(ruins, [])

    def test_traits_nao_gera_mais_conflito(self):
        # eram 113 (95 equipment) enquanto a reparacao rodava dentro de
        # `reconciliar.main`: quem CRIA conflito de `traits` depois dela --
        # auditar_conflitos.py e desmembrar_colisoes.py -- nunca passava por
        # ela. `normalizar_traits.py` roda no fim do build e fecha isso.
        conf = [r["id"] for r in self.base
                for c in (r.get("conflitos") or []) if c.get("campo") == "traits"]
        self.assertEqual(conf[:5], [], f"{len(conf)} registros com conflito de traits")

    def test_nome_legado_de_ancestria_nao_sobrevive_nos_traits(self):
        # eram 13 (grippli 5, aasimar 3, gnoll 3, ifrit 2): o mapa de
        # `normalizacao_traits.json` existia, mas `unir()` so era chamado
        # quando havia conflito ENTRE FONTES, e registro de fonte unica nunca
        # passava por ele.
        legados = {"tiefling", "aasimar", "ifrit", "gnoll", "half-elf", "grippli"}
        ruins = [r["id"] for r in self.base if legados & set(r.get("traits") or [])]
        self.assertEqual(ruins[:5], [], f"{len(ruins)} com nome legado nos traits")

    def test_realinhamento_nao_e_desfeito_pela_uniao(self):
        # `desmembrar_colisoes` grava o valor DESCARTADO sob a chave `antes`.
        # Se a uniao tratar `antes` como fonte, ela ressuscita o trait que o
        # realinhamento acabou de tirar -- `death-from-above` voltava a ter
        # `archetype` junto de `mythic`, que e a quimera original.
        import traits_uniao
        self.assertFalse(traits_uniao.e_fonte("antes"))
        self.assertTrue(traits_uniao.e_fonte("aon"))
        self.assertTrue(traits_uniao.e_fonte("aon_2"))
        # o canonico e o feat de ARQUETIPO (feat-7610, nv8) por decisao da
        # curadoria; o mitico vive no irmao. Ter os dois traits e a quimera.
        dfa = [r for r in self.base if r["id"] == "wb:feat/death-from-above"]
        if dfa:
            self.assertNotIn("mythic", dfa[0].get("traits") or [])


class TestFlagAceitarQueda(unittest.TestCase):
    """`--aceitar-queda` perdoa so a catraca, nunca o invariante.

    Spec: specs/2026-08-08-perdao-seletivo-de-portao.md. So conjuntos
    sinteticos e `argv` sintetico -- corre sempre, mesmo sem base emitida.
    """

    def test_catraca_constante_e_4_10_11(self):
        import portoes
        self.assertEqual(portoes.CATRACAS, {4, 10, 11})

    def test_perdoa_subconjunto_da_catraca(self):
        import portoes
        for reprovados in ({4}, {4, 11}):
            perdoados, fora, motivo = portoes.decidir_perdao(reprovados, [])
            self.assertEqual(perdoados, reprovados)
            self.assertEqual(fora, set())
            self.assertEqual(motivo, "")

    def test_nao_perdoa_portao_fora_da_catraca(self):
        import portoes
        perdoados, fora, motivo = portoes.decidir_perdao({3}, [])
        self.assertEqual(perdoados, set())
        self.assertEqual(fora, {3})
        self.assertEqual(motivo, "fora_da_catraca")

    def test_nao_perdoa_mistura_de_catraca_com_invariante(self):
        import portoes
        # `4` e catraca, `3` nao -- e a mistura NAO perdoa nada, nem o `4`.
        perdoados, fora, motivo = portoes.decidir_perdao({3, 4}, [])
        self.assertEqual(perdoados, set())
        self.assertEqual(fora, {3})
        self.assertEqual(motivo, "fora_da_catraca")

    def test_nao_perdoa_com_fonte_desligada(self):
        import portoes
        # `4` e catraca pura -- se o bloqueio fosse por "fora da catraca" a
        # mensagem mentiria. Veio de `desligados`, e o motivo tem que dizer isso.
        perdoados, fora, motivo = portoes.decidir_perdao({4}, [2])
        self.assertEqual(perdoados, set())
        self.assertEqual(motivo, "fonte_desligada")

    def test_conjunto_vazio_e_no_op(self):
        import portoes
        perdoados, fora, motivo = portoes.decidir_perdao(set(), [])
        self.assertEqual(perdoados, set())
        self.assertEqual(fora, set())
        self.assertEqual(motivo, "")

    def test_portao_7_nunca_aparece_em_reprovados_na_fase_final(self):
        import portoes
        candidatos = [fases for num, _, _, fases in portoes.PORTOES if num == 7]
        self.assertEqual(candidatos, [("pre-fusao",)])

    def test_guarda_de_fase_recusa_flags_fora_da_final(self):
        import io
        import contextlib
        import portoes
        mtime_antes = os.path.getmtime(portoes.COBERTURA)
        argv_antes = sys.argv
        try:
            sys.argv = ["portoes.py", "--fase", "pre-fusao", "--gravar-cobertura"]
            erro = io.StringIO()
            with contextlib.redirect_stderr(erro):
                codigo = portoes.main()
        finally:
            sys.argv = argv_antes
        self.assertEqual(codigo, 2)
        self.assertIn("--fase final", erro.getvalue())
        self.assertEqual(os.path.getmtime(portoes.COBERTURA), mtime_antes)

    def test_guarda_de_fase_recusa_aceitar_queda_sozinho_fora_da_final(self):
        # o teste acima so exercita `--gravar-cobertura`; uma implementacao
        # que checasse so uma das duas flags na guarda passaria nele. Este
        # cobre `--aceitar-queda` sozinho, sem `--gravar-cobertura`.
        import io
        import contextlib
        import portoes
        mtime_antes = os.path.getmtime(portoes.COBERTURA)
        argv_antes = sys.argv
        try:
            sys.argv = ["portoes.py", "--fase", "pre-fusao", "--aceitar-queda"]
            erro = io.StringIO()
            with contextlib.redirect_stderr(erro):
                codigo = portoes.main()
        finally:
            sys.argv = argv_antes
        self.assertEqual(codigo, 2)
        self.assertIn("--fase final", erro.getvalue())
        self.assertEqual(os.path.getmtime(portoes.COBERTURA), mtime_antes)

    def test_portao_10_mede_piorou_mesmo_gravando(self):
        # linha de base sintetica em tmpdir, com monkeypatch de `portoes.BASE`
        # -- nunca escreve em `base/_cobertura_grants.json` real (versionado).
        # Escrever la e restaurar no `finally` deixa uma janela de corrupcao
        # se o processo morrer no meio.
        import portoes
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            base_antes = portoes.BASE
            argv_antes = sys.argv
            try:
                portoes.BASE = tmp
                # base sintetica: 500 registros de um kind que nunca respondeu
                # `grants_completos`, contra uma linha de base que tinha so 0.
                base_sintetica = [{"id": f"wb:feat/x{i}", "kind": "feat"}
                                  for i in range(500)]
                with open(os.path.join(tmp, "_cobertura_grants.json"), "w") as fh:
                    json.dump({"sem_resposta": 0}, fh)
                sys.argv = ["portoes.py", "--fase", "final", "--gravar-cobertura"]
                n, detalhe = portoes.portao_10_cobertura_de_grants(base_sintetica, {})
            finally:
                sys.argv = argv_antes
                portoes.BASE = base_antes
        self.assertGreater(n, 0, "portao 10 nao acusou piora sob --gravar-cobertura")

    def test_portao_10_nao_reprova_sem_piora_real_sob_gravacao(self):
        # o caso que REFUTA: `hoje == antes == 500 > 0`. Uma implementacao com
        # `return hoje` no lugar de `return piorou` passaria no teste anterior
        # (500 > 0) e so seria pega aqui, onde a resposta certa e 0.
        import portoes
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            base_antes = portoes.BASE
            argv_antes = sys.argv
            try:
                portoes.BASE = tmp
                base_sintetica = [{"id": f"wb:feat/x{i}", "kind": "feat"}
                                  for i in range(500)]
                with open(os.path.join(tmp, "_cobertura_grants.json"), "w") as fh:
                    json.dump({"sem_resposta": 500}, fh)
                sys.argv = ["portoes.py", "--fase", "final", "--gravar-cobertura"]
                n, detalhe = portoes.portao_10_cobertura_de_grants(base_sintetica, {})
            finally:
                sys.argv = argv_antes
                portoes.BASE = base_antes
        self.assertEqual(n, 0, "portao 10 reprovou sem nenhuma piora real")


class TestResolverGravacao(unittest.TestCase):
    """`resolver_gravacao` -- decide e monta mensagens, nunca toca disco.

    Spec: specs/2026-08-08-perdao-seletivo-de-portao.md, decisao 7. Um metodo
    por caminho: perdao aplicado, fora da catraca, sem `--motivo`, fonte
    desligada.
    """

    def test_perdao_aplicado_grava_com_motivo(self):
        import portoes
        argv = ["portoes.py", "--gravar-cobertura", "--aceitar-queda",
                "--motivo", "queda intencional, consolidacao de duplicata"]
        codigo, gravar, motivo_txt, linhas = portoes.resolver_gravacao(
            1, [], {4}, argv)
        self.assertEqual(codigo, 0)
        self.assertTrue(gravar)
        self.assertEqual(motivo_txt, "queda intencional, consolidacao de duplicata")
        self.assertTrue(any("aceita explicitamente" in l for l in linhas))

    def test_fora_da_catraca_nao_grava(self):
        import portoes
        argv = ["portoes.py", "--gravar-cobertura", "--aceitar-queda",
                "--motivo", "x"]
        codigo, gravar, motivo_txt, linhas = portoes.resolver_gravacao(
            2, [], {3, 4}, argv)
        self.assertEqual(codigo, 1)
        self.assertFalse(gravar)
        self.assertIsNone(motivo_txt)
        self.assertTrue(any("nao sao catraca" in l for l in linhas))

    def test_sem_motivo_recusa_com_codigo_2(self):
        import portoes
        argv = ["portoes.py", "--gravar-cobertura", "--aceitar-queda"]
        codigo, gravar, motivo_txt, linhas = portoes.resolver_gravacao(
            1, [], {4}, argv)
        self.assertEqual(codigo, 2)
        self.assertFalse(gravar)
        self.assertIsNone(motivo_txt)
        self.assertTrue(any("--motivo" in l for l in linhas))

    def test_motivo_que_comeca_com_flag_recusa_com_codigo_2(self):
        # operador esqueceu de escrever o texto e o proximo token do shell e
        # OUTRA flag -- `--motivo --gravar-cobertura` nao pode virar o texto
        # do motivo. Sem a checagem, a trilha grava "motivo":
        # "--gravar-cobertura" e mente sobre por que a queda foi aceita.
        import portoes
        argv = ["portoes.py", "--fase", "final", "--aceitar-queda",
                "--motivo", "--gravar-cobertura"]
        codigo, gravar, motivo_txt, linhas = portoes.resolver_gravacao(
            1, [], {4}, argv)
        self.assertEqual(codigo, 2)
        self.assertFalse(gravar)
        self.assertIsNone(motivo_txt)
        self.assertTrue(any("--motivo" in l for l in linhas))

    def test_motivo_como_ultimo_token_recusa_com_codigo_2(self):
        # `--motivo` sem valor nenhum depois (ultimo token do argv) nao pode
        # estourar IndexError -- e erro de uso, sai 2 com mensagem, igual
        # motivo vazio.
        import portoes
        argv = ["portoes.py", "--fase", "final", "--aceitar-queda", "--motivo"]
        codigo, gravar, motivo_txt, linhas = portoes.resolver_gravacao(
            1, [], {4}, argv)
        self.assertEqual(codigo, 2)
        self.assertFalse(gravar)
        self.assertIsNone(motivo_txt)
        self.assertTrue(any("--motivo" in l for l in linhas))

    def test_fonte_desligada_nao_grava_e_nao_diz_fora_da_catraca(self):
        import portoes
        argv = ["portoes.py", "--gravar-cobertura", "--aceitar-queda",
                "--motivo", "x"]
        codigo, gravar, motivo_txt, linhas = portoes.resolver_gravacao(
            1, [2], {4}, argv)
        self.assertEqual(codigo, 1)
        self.assertFalse(gravar)
        self.assertIsNone(motivo_txt)
        self.assertTrue(any("nao medido" in l for l in linhas))
        self.assertFalse(any("nao sao catraca" in l for l in linhas))

    def test_reprovados_vazio_e_no_op_e_grava_limpo(self):
        import portoes
        argv = ["portoes.py", "--gravar-cobertura", "--aceitar-queda",
                "--motivo", "x"]
        codigo, gravar, motivo_txt, linhas = portoes.resolver_gravacao(
            0, [], set(), argv)
        self.assertEqual(codigo, 0)
        self.assertTrue(gravar)
        self.assertIsNone(motivo_txt)


class TestMainFimAFim(unittest.TestCase):
    """`main()` fim-a-fim, sobre base sintetica em diretorio temporario.

    A spec (secao 7) declarava isto fora de escopo alegando que `BASE`,
    `BRUTOS`, `AON_DUMP` sao hardcoded sem injecao. O passe adversarial
    derrubou essa alegacao: monkeypatch de `portoes.BASE`/`portoes.COBERTURA`
    mais as quatro funcoes que tocam disco fora dessas duas raizes
    (`indice_aon`, `indice_foundry`, `censo_aon`, `_arquivos_versionados`)
    basta -- nada aqui toca `pipeline/base/` real nem roda `--gravar-cobertura`
    contra a base de verdade.

    Sem isto, `if gravar or True:` no lugar de `if gravar:`
    (`resolver_gravacao`, chamado em `main()`) passava verde nos 14 testes
    anteriores -- o mesmo modo de falha que `TestUniaoDeTraitsNoArtefato`
    documenta pra uniao de traits, so que na fiacao de gravacao.
    """

    def setUp(self):
        import portoes
        import tempfile
        self.portoes = portoes
        self.tmpdir = tempfile.mkdtemp(prefix="portoes_teste_")
        self.addCleanup(self._limpar_tmpdir)

        self._orig = {
            "BASE": portoes.BASE,
            "COBERTURA": portoes.COBERTURA,
            "indice_aon": portoes.indice_aon,
            "indice_foundry": portoes.indice_foundry,
            "censo_aon": portoes.censo_aon,
            "_arquivos_versionados": portoes._arquivos_versionados,
            "argv": sys.argv,
        }
        self.addCleanup(self._restaurar)

        portoes.BASE = self.tmpdir
        portoes.COBERTURA = os.path.join(self.tmpdir, "_cobertura.json")
        # nao-vazio de proposito: "aon" e "foundry" vazios OS DOIS desligam o
        # portao 2 (`not aon and not foundry`), o que entraria em
        # `desligados` e mascararia o motivo de recusa que os testes abaixo
        # querem exercitar ("fora_da_catraca"/gravar=False). A chave nao
        # existe em nenhum `xref` do registro sintetico, entao nao produz
        # nenhum achado.
        portoes.indice_aon = lambda: {"id-nao-referenciado": {"level": 1}}
        portoes.indice_foundry = lambda: {}
        # {"feat": {}} e nao-vazio (nao desativa o portao 9) mas sem
        # nenhuma ausencia dentro -- portao 9 mede e passa com 0.
        portoes.censo_aon = lambda: {"feat": {}}
        portoes._arquivos_versionados = lambda: []

    def _limpar_tmpdir(self):
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _restaurar(self):
        p = self.portoes
        p.BASE = self._orig["BASE"]
        p.COBERTURA = self._orig["COBERTURA"]
        p.indice_aon = self._orig["indice_aon"]
        p.indice_foundry = self._orig["indice_foundry"]
        p.censo_aon = self._orig["censo_aon"]
        p._arquivos_versionados = self._orig["_arquivos_versionados"]
        sys.argv = self._orig["argv"]

    def _gravar_base(self, registros):
        with open(os.path.join(self.tmpdir, "index.json"), "w") as fh:
            json.dump(registros, fh)

    def _gravar_baseline_cobertura(self, conteudo):
        with open(self.portoes.COBERTURA, "w") as fh:
            json.dump(conteudo, fh)

    def _gravar_baseline_grants(self, conteudo):
        with open(os.path.join(self.tmpdir, "_cobertura_grants.json"), "w") as fh:
            json.dump(conteudo, fh)

    def _registro_limpo(self):
        # passa nos 8 portoes de criterio absoluto (1, 2, 3, 5, 6, 8, 9, 11
        # via "primeira medicao") sem precisar de fonte real nenhuma.
        return {"id": "wb:feat/sintetico-1", "kind": "feat",
                "name": "Sintetico Um", "source": {"license": "OGL"},
                "prov": {"name": "sintetico", "source": "sintetico"},
                "grants_completos": True}

    def test_main_grava_gravacao_com_conteudo_correto_quando_perdoa(self):
        # portao 4 reprova de proposito (baseline com mais registros do que a
        # base de hoje tem) -- 4 e catraca pura, entao --aceitar-queda perdoa
        # sozinho e a gravacao tem que carregar exatamente {4} e o motivo.
        self._gravar_base([self._registro_limpo()])
        self._gravar_baseline_cobertura({"total": 5, "por_kind": {"feat": 5}})
        self._gravar_baseline_grants({"sem_resposta": 0})
        sys.argv = ["portoes.py", "--fase", "final", "--gravar-cobertura",
                    "--aceitar-queda", "--motivo", "descricao do motivo"]

        codigo = self.portoes.main()

        self.assertEqual(codigo, 0)
        with open(self.portoes.COBERTURA) as fh:
            gravado = json.load(fh)
        self.assertEqual(gravado["total"], 1)
        self.assertEqual(gravado["por_kind"], {"feat": 1})
        self.assertEqual(gravado["gravacao"],
                         {"perdoados": [4], "motivo": "descricao do motivo"})

    def test_main_nao_grava_quando_gravar_e_falso(self):
        # portao 5 (license ausente) reprova e NAO e catraca -- decidir_perdao
        # devolve "fora_da_catraca", resolver_gravacao devolve gravar=False.
        # Se main() gravar mesmo assim (sabotagem `if gravar or True:`), o
        # mtime e o conteudo do arquivo mudam -- e o que este teste prova que
        # NAO pode acontecer.
        registro = self._registro_limpo()
        del registro["source"]["license"]
        self._gravar_base([registro])
        baseline_original = {"total": 1, "por_kind": {"feat": 1}}
        self._gravar_baseline_cobertura(baseline_original)
        self._gravar_baseline_grants({"sem_resposta": 0})
        mtime_antes = os.path.getmtime(self.portoes.COBERTURA)
        sys.argv = ["portoes.py", "--fase", "final", "--gravar-cobertura",
                    "--aceitar-queda", "--motivo", "x"]

        codigo = self.portoes.main()

        self.assertEqual(codigo, 1)
        self.assertEqual(os.path.getmtime(self.portoes.COBERTURA), mtime_antes)
        with open(self.portoes.COBERTURA) as fh:
            depois = json.load(fh)
        self.assertEqual(depois, baseline_original,
                         "COBERTURA foi reescrito apesar de gravar=False")

    def test_main_avisa_aceitar_queda_ignorado_sem_gravar_cobertura(self):
        # `--aceitar-queda` sozinho (sem --gravar-cobertura) em --fase final
        # nao pode ser no-op mudo -- tem que dizer que foi ignorado.
        import io
        import contextlib
        self._gravar_base([self._registro_limpo()])
        self._gravar_baseline_cobertura({"total": 1, "por_kind": {"feat": 1}})
        self._gravar_baseline_grants({"sem_resposta": 0})
        sys.argv = ["portoes.py", "--fase", "final", "--aceitar-queda"]

        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            self.portoes.main()

        self.assertIn("--aceitar-queda ignorado sem --gravar-cobertura",
                      saida.getvalue())


if __name__ == "__main__":
    unittest.main()
