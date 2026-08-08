"""Teste de fundir_graus_legados.py -- formato do `historico` gravado.

test_nada_foi_deletado_na_fusao (test_reconciliar.py) pegou vermelho porque
este passo gravava `historico` so com `absorveu`/`por`, fora do padrao que
fundir_renomeados.py:171-176 segue (`nome_legado`/`id_legado`). Este teste
trava o formato no ARTEFATO gravado em disco -- nao so no valor de retorno --
para nao repetir o incidente descrito em test_portoes.py:253-259 (unitario
verde com dado emitido errado).
"""
import json
import os
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, RAIZ)

import fundir_graus_legados  # noqa: E402


class TestHistoricoGravadoNoArtefato(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base_original = fundir_graus_legados.BASE
        fundir_graus_legados.BASE = self.tmp.name

    def tearDown(self):
        fundir_graus_legados.BASE = self.base_original
        self.tmp.cleanup()

    def _rodar(self, registros):
        with open(f"{self.tmp.name}/index.json", "w", encoding="utf-8") as fh:
            json.dump(registros, fh)
        self.assertEqual(fundir_graus_legados.main(), 0)
        with open(f"{self.tmp.name}/index.json", encoding="utf-8") as fh:
            return json.load(fh)

    def test_historico_grava_nome_legado_e_id_legado(self):
        # Cloak of Elvenkind (Greater) funde em Cloak of Illusions (Greater)
        # porque "Cloak of Elvenkind" e alias do canonico base -- mesmo caso
        # real que motivou o passo (ver docstring do modulo).
        canon = {"id": "wb:equipment/cloak-of-illusions", "kind": "equipment",
                 "name": "Cloak of Illusions", "aliases": ["Cloak of Elvenkind"],
                 "level": 1, "source": {"book": "Player Core"}}
        alvo = {"id": "wb:equipment/cloak-of-illusions-greater", "kind": "equipment",
                "name": "Cloak of Illusions (Greater)", "level": 12}
        legado = {"id": "wb:equipment/cloak-of-elvenkind-greater", "kind": "equipment",
                  "name": "Cloak of Elvenkind (Greater)", "level": 12,
                  "source": {"book": "Core Rulebook"}}

        gravado = self._rodar([canon, alvo, legado])

        por_id = {r["id"]: r for r in gravado}
        self.assertNotIn("wb:equipment/cloak-of-elvenkind-greater", por_id,
                         "legado deveria ter sido absorvido")
        hist = por_id["wb:equipment/cloak-of-illusions-greater"].get("historico") or []
        self.assertEqual(len(hist), 1)
        self.assertEqual(hist[0].get("nome_legado"), "Cloak of Elvenkind (Greater)")
        self.assertEqual(hist[0].get("id_legado"), "wb:equipment/cloak-of-elvenkind-greater")


if __name__ == "__main__":
    unittest.main()
