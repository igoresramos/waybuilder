"""Teste de remover_kingmaker.py -- trava o CRITERIO da remocao, nao o total.

specs/2026-08-01-remover-kingmaker.md, secao 9 item 2, promete este arquivo
citando exatamente o que ele tem que verificar: index.json sem `source.book`
de Kingmaker, prosa removida de `base/text/*.json` com o par presente-antes /
ausente-depois (para nao passar com uma chave que nunca existiu), e
`base/app/index.json` sem esses livros.

O total (125) e a distribuicao por kind/livro mudam a cada re-extracao (ja
foram 20.083 registros, agora 19.958 -- fusao 42 -> 45 pares, TODO 121). Por
isso os testes de criterio abaixo usam fixture sintetica pequena, com o modulo
monkeypatchado para o tamanho da fixture -- travando o CRITERIO (livro na
lista fechada, nao substring, nao trait_group/nome) em vez do numero.

O que ESTE arquivo NAO trava, de proposito: a contagem exata de producao
(guarda 2 de remover_kingmaker.main -- ESPERADO/ESPERADO_POR_KIND/
ESPERADO_POR_LIVRO), a guarda de referencia orfa (guarda 3), o conteudo do
`_kingmaker_ausencias.json` emitido para o portao 9, e os 4 ids especificos de
VOCABULARIO_GENERICO. Isso e comportamento de dado do dia, nao criterio.
"""
import json
import os
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, RAIZ)

import remover_kingmaker  # noqa: E402

BASE_REAL = os.path.join(RAIZ, "base")


def _reg(id_, kind, book, text=None, trait_group=None):
    r = {"id": id_, "kind": kind, "name": id_.split("/", 1)[-1],
         "level": 1, "source": {"book": book}}
    if text:
        r["text"] = text
    if trait_group is not None:
        r["trait_group"] = trait_group
    return r


class TestCriterioDeRemocao(unittest.TestCase):
    """Fixture sintetica: 3 removidos (um por livro da lista fechada) + 2
    sobreviventes, um deles o caso nomeado na spec (secao 3): trait de
    taxonomia `Settlement` que colide de nome/trait_group com a maquinaria de
    reino mas fica, porque o livro dele nao e Kingmaker."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self._orig = dict(
            BASE=remover_kingmaker.BASE,
            ESPERADO=remover_kingmaker.ESPERADO,
            ESPERADO_POR_KIND=remover_kingmaker.ESPERADO_POR_KIND,
            ESPERADO_POR_LIVRO=remover_kingmaker.ESPERADO_POR_LIVRO,
        )
        remover_kingmaker.BASE = self.tmp.name
        remover_kingmaker.ESPERADO = 3
        remover_kingmaker.ESPERADO_POR_KIND = {"feat": 1, "trait": 1, "equipment": 1}
        remover_kingmaker.ESPERADO_POR_LIVRO = {
            "kingmaker adventure path": 1,
            "kingmaker companion guide": 1,
            "pathfinder kingmaker": 1,
        }

        self.removidos = [
            _reg("wb:feat/reign-of-terror", "feat", "Kingmaker Adventure Path",
                 text="wb:text/feat/reign-of-terror"),
            _reg("wb:trait/kingdom", "trait", "Kingmaker Companion Guide",
                 text="wb:text/trait/kingdom"),
            _reg("wb:equipment/crown-of-the-first-baron", "equipment",
                 "Pathfinder Kingmaker",
                 text="wb:text/equipment/crown-of-the-first-baron"),
        ]
        self.sobreviventes = [
            _reg("wb:feat/toughness", "feat", "Player Core",
                 text="wb:text/feat/toughness"),
            # caso nomeado na spec, secao 3: mesma taxonomia (Settlement) da
            # maquinaria de reino que sai, mas o livro NAO e Kingmaker -> fica.
            _reg("wb:trait/city", "trait", "Gamemastery Core Rulebook",
                 text="wb:text/trait/city", trait_group=["Settlement"]),
        ]

        os.makedirs(self.tmp.name, exist_ok=True)
        os.makedirs(f"{self.tmp.name}/text", exist_ok=True)
        with open(f"{self.tmp.name}/index.json", "w", encoding="utf-8") as fh:
            json.dump(self.removidos + self.sobreviventes, fh)

        self.stores = {
            "feat": {"wb:text/feat/reign-of-terror": "prosa do feat de reino",
                     "wb:text/feat/toughness": "prosa do feat que fica"},
            "trait": {"wb:text/trait/kingdom": "prosa do trait de reino",
                      "wb:text/trait/city": "prosa do trait de assentamento"},
            "equipment": {"wb:text/equipment/crown-of-the-first-baron":
                          "prosa do item de reino"},
        }
        for kind, store in self.stores.items():
            with open(f"{self.tmp.name}/text/{kind}.json", "w", encoding="utf-8") as fh:
                json.dump(store, fh)

    def tearDown(self):
        for k, v in self._orig.items():
            setattr(remover_kingmaker, k, v)
        self.tmp.cleanup()

    def _index_ids(self):
        with open(f"{self.tmp.name}/index.json", encoding="utf-8") as fh:
            return {r["id"] for r in json.load(fh)}

    def _text_store(self, kind):
        with open(f"{self.tmp.name}/text/{kind}.json", encoding="utf-8") as fh:
            return json.load(fh)

    def test_remove_por_livro_da_lista_fechada_preserva_o_resto(self):
        # medido ANTES de rodar: as chaves de prosa dos removidos existem --
        # se este assert falhasse, o "ausente depois" abaixo provaria nada.
        for kind, chaves in (("feat", ["wb:text/feat/reign-of-terror"]),
                             ("trait", ["wb:text/trait/kingdom"]),
                             ("equipment", ["wb:text/equipment/crown-of-the-first-baron"])):
            store = self._text_store(kind)
            for c in chaves:
                self.assertIn(c, store, f"pre-condicao: {c} devia existir antes da remocao")

        remover_kingmaker.main()

        ids_finais = self._index_ids()
        self.assertNotIn("wb:feat/reign-of-terror", ids_finais)
        self.assertNotIn("wb:trait/kingdom", ids_finais)
        self.assertNotIn("wb:equipment/crown-of-the-first-baron", ids_finais)
        # o criterio e LIVRO, nao nome/trait_group: o trait de assentamento
        # colide de taxonomia com a maquinaria de reino e fica assim mesmo.
        self.assertIn("wb:trait/city", ids_finais)
        self.assertIn("wb:feat/toughness", ids_finais)
        self.assertEqual(len(ids_finais), 2)

        feat_store = self._text_store("feat")
        trait_store = self._text_store("trait")
        equipment_store = self._text_store("equipment")
        self.assertNotIn("wb:text/feat/reign-of-terror", feat_store)
        self.assertNotIn("wb:text/trait/kingdom", trait_store)
        self.assertNotIn("wb:text/equipment/crown-of-the-first-baron", equipment_store)
        # prosa de quem fica nao pode ser tocada.
        self.assertIn("wb:text/feat/toughness", feat_store)
        self.assertIn("wb:text/trait/city", trait_store)


class TestGuardaDeSubstring(unittest.TestCase):
    """Guarda 1 de remover_kingmaker.main: livro que CONTEM 'kingmaker' e nao
    esta na lista fechada tem que abortar sem escrever nada -- e o motivo do
    criterio ser lista fechada e nao `"kingmaker" in book.lower()`."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self._orig = dict(
            BASE=remover_kingmaker.BASE,
            ESPERADO=remover_kingmaker.ESPERADO,
            ESPERADO_POR_KIND=remover_kingmaker.ESPERADO_POR_KIND,
            ESPERADO_POR_LIVRO=remover_kingmaker.ESPERADO_POR_LIVRO,
        )
        remover_kingmaker.BASE = self.tmp.name
        os.makedirs(f"{self.tmp.name}/text", exist_ok=True)
        # grafia com "kingmaker" na substring, fora da lista fechada de 3.
        self.intruso = _reg("wb:feat/edicao-nova-de-kingmaker", "feat",
                            "Kingmaker Adventure Path: Companion Guide Deluxe")
        with open(f"{self.tmp.name}/index.json", "w", encoding="utf-8") as fh:
            json.dump([self.intruso], fh)
        # ESPERADO casado com o intruso: se a guarda 1 nao disparar, a guarda 2
        # (contagem) NAO pega o defeito no lugar dela -- isola a guarda certa.
        remover_kingmaker.ESPERADO = 1
        remover_kingmaker.ESPERADO_POR_KIND = {"feat": 1}
        remover_kingmaker.ESPERADO_POR_LIVRO = {
            "kingmaker adventure path: companion guide deluxe": 1}

    def tearDown(self):
        for k, v in self._orig.items():
            setattr(remover_kingmaker, k, v)
        self.tmp.cleanup()

    def test_livro_fora_da_lista_fechada_aborta_sem_escrever(self):
        with self.assertRaises(SystemExit):
            remover_kingmaker.main()
        with open(f"{self.tmp.name}/index.json", encoding="utf-8") as fh:
            ids = {r["id"] for r in json.load(fh)}
        self.assertEqual(ids, {"wb:feat/edicao-nova-de-kingmaker"},
                         "guarda tem que abortar ANTES de escrever qualquer coisa")


class TestBaseConstruidaSemKingmaker(unittest.TestCase):
    """Item 2 da secao 9 da spec, contra o artefato real: a base que
    ./pipeline/build.sh acabou de produzir nao pode ter sobrado nenhum
    registro de Kingmaker em index.json nem em app/index.json."""

    @staticmethod
    def _sem_kingmaker(caminho):
        with open(caminho, encoding="utf-8") as fh:
            registros = json.load(fh)
        achados = [r["id"] for r in registros
                  if "kingmaker" in ((r.get("source") or {}).get("book") or "").lower()]
        return achados

    def test_index_json_sem_kingmaker(self):
        achados = self._sem_kingmaker(f"{BASE_REAL}/index.json")
        self.assertEqual(achados, [])

    def test_app_index_json_sem_kingmaker(self):
        achados = self._sem_kingmaker(f"{BASE_REAL}/app/index.json")
        self.assertEqual(achados, [])


if __name__ == "__main__":
    unittest.main()
