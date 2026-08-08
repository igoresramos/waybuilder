#!/usr/bin/env python3
"""O payload do app: o que o cliente carrega nao e o artefato de build.

`base/index.json` carrega proveniencia por campo, referencia cruzada para as
tres fontes e registro de conflito. Isso existe para AUDITAR a base -- o
construtor nunca le nada disso, e mandar para o navegador seria pagar 52% de
transferencia por metadado.

O que estes testes travam:

  1  nenhum campo de build vaza para o payload
  2  o que monta ficha continua inteiro (o corte e por lista NEGRA: campo novo
     entra por padrao, senao o app perderia dado novo em silencio)
  3  a carga real nao incha por registro
  4  a prosa NAO viaja junto (ela sozinha e maior que o indice inteiro)

Rodar: python3 -m unittest discover -s pipeline/testes -t .
"""
import gzip
import json
import os
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
PIPELINE = os.path.dirname(AQUI)
BASE = os.path.join(PIPELINE, "base")
APP = os.path.join(BASE, "app")

# O teto absoluto do nucleo (recorte de 8 kinds, 0,53 MB) foi revogado pelo
# dono em 2026-07-28 (specs/2026-07-28-ui-pathbuilder.md:161, "o importante e
# funcionar") -- nenhum cliente baixa aquele recorte, carregarBase.ts baixa
# TODAS as fatias do manifesto. O criterio novo mede a carga que o cliente de
# fato baixa, por CUSTO POR REGISTRO em vez de teto absoluto: um teto absoluto
# sobre uma base que muda de tamanho a cada pack tem prazo de validade que
# ninguem anota (docs/2026-08-08_PO-orcamento-do-nucleo.md, secoes 1 e 3).
#
# 75 B/registro e calibragem inicial sobre a medicao de hoje (60,0 B/registro,
# ver test_a_carga_real_cabe_no_custo_por_registro), nao verdade revelada. Se
# a constante subir uma segunda vez por recalibracao legitima, e sinal de
# tendencia (registro medio engordando), nao de ruido de teste -- reabrir a
# conversa de produto com o dono nesse ponto (parecer, secao 6).
CUSTO_MAX_POR_REGISTRO_GZIP = 75


def custo_por_registro_gzip(por_kind: dict, registros: int) -> float:
    """A soma gzip de todas as fatias do manifesto, dividida pelos registros.

    Extraida do teste para poder provar a PROPRIEDADE do criterio com
    manifestos sinteticos (ver TestCustoPorRegistroEhCriterio), sem depender
    do payload real emitido em disco: o criterio tem de disparar em INCHACO
    POR REGISTRO (campo novo vazando pela lista negra) e ficar quieto em
    crescimento legitimo de conteudo (parecer, secao 3)."""
    soma_gzip = sum(f["gzip_bytes"] for f in por_kind.values())
    return soma_gzip / registros


def existe():
    return os.path.exists(os.path.join(APP, "_manifesto.json"))


@unittest.skipUnless(existe(), "payload do app ainda nao emitido (build.sh passo 9)")
class TestPayloadDoApp(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(APP, "_manifesto.json"), encoding="utf-8") as fh:
            cls.manifesto = json.load(fh)
        with open(os.path.join(APP, "index.json"), encoding="utf-8") as fh:
            cls.app = json.load(fh)

    def test_nenhum_metadado_de_build_vaza(self):
        proibidos = {"prov", "xref", "conflitos", "texto"}
        vazaram = {k for r in self.app for k in r if k in proibidos}
        self.assertEqual(vazaram, set())

    def test_o_indice_do_app_e_bem_menor_que_o_de_build(self):
        self.assertLess(self.manifesto["gzip_indice_completo"],
                        self.manifesto["gzip_indice_de_build"] * 0.75)

    def test_a_carga_real_cabe_no_custo_por_registro(self):
        """Contrapeso da lista negra (test_o_que_monta_ficha_continua_inteiro):
        campo novo entra no payload por padrao, entao um extrator que emita um
        campo gordo sem ninguem por-lo em DESCARTAR viaja para os 20 mil
        registros sem decisao. Custo por registro pega esse vazamento porque
        ele sobe a media da base inteira; crescimento legitimo de CONTEUDO nao
        move a media, so a soma (docs/2026-08-08_PO-orcamento-do-nucleo.md,
        secoes 3 e 4)."""
        por_kind = self.manifesto["por_kind"]
        registros = self.manifesto["registros"]
        soma_gzip = sum(f["gzip_bytes"] for f in por_kind.values())
        custo = custo_por_registro_gzip(por_kind, registros)
        self.assertLessEqual(
            custo, CUSTO_MAX_POR_REGISTRO_GZIP,
            f"soma gzip {soma_gzip} B, {registros} registros, "
            f"{custo:.1f} B/registro -- acima do limite de "
            f"{CUSTO_MAX_POR_REGISTRO_GZIP} B/registro")

    def test_nao_perde_registro(self):
        with open(os.path.join(BASE, "index.json"), encoding="utf-8") as fh:
            build = json.load(fh)
        self.assertEqual(len(self.app), len(build))
        self.assertEqual({r["id"] for r in self.app}, {r["id"] for r in build})

    def test_o_que_monta_ficha_continua_inteiro(self):
        """Corte por lista negra: se um extrator passar a emitir campo novo,
        ele entra no payload por padrao. Lista branca faria o app perder dado
        novo em silencio."""
        por_id = {r["id"]: r for r in self.app}
        essenciais = {
            "wb:class/fighter": ("grants", "progressao", "key_ability"),
            "wb:feat/toughness": ("grants", "level", "traits"),
            "wb:ancestry/human": ("grants", "hp"),
            "wb:feat/shieldmarshal-dedication": ("grants", "requires", "traits"),
        }
        for wb_id, campos in essenciais.items():
            reg = por_id.get(wb_id)
            self.assertIsNotNone(reg, wb_id)
            for campo in campos:
                self.assertIn(campo, reg, f"{wb_id} perdeu `{campo}`")

    def test_o_ponteiro_de_prosa_sobrevive(self):
        """A prosa nao viaja junto, mas o app precisa saber onde busca-la."""
        com_ponteiro = [r for r in self.app if r.get("text")]
        self.assertGreater(len(com_ponteiro), len(self.app) * 0.9)

    def test_a_prosa_nao_viaja_junto(self):
        """Ela sozinha e maior que o indice inteiro -- e a razao de existir
        carga sob demanda."""
        self.assertGreater(self.manifesto["prosa_bytes_em_disco"],
                           self.manifesto["gzip_indice_completo"])

    def test_cada_kind_tem_a_propria_fatia(self):
        for kind, dados in self.manifesto["por_kind"].items():
            caminho = os.path.join(APP, "por-kind", f"{kind}.json")
            self.assertTrue(os.path.exists(caminho), kind)
            with open(caminho, encoding="utf-8") as fh:
                itens = json.load(fh)
            self.assertEqual(len(itens), dados["registros"], kind)

    def test_o_arquivo_gravado_bate_com_o_manifesto(self):
        """Guarda contra manifesto desatualizado: o numero declarado tem de ser
        o do arquivo em disco, nao o da ultima vez que alguem rodou."""
        with open(os.path.join(APP, "index.json"), "rb") as fh:
            real = len(gzip.compress(fh.read()))
        declarado = self.manifesto["gzip_indice_completo"]
        self.assertLess(abs(real - declarado), max(2048, declarado * 0.02),
                        f"manifesto diz {declarado}, arquivo tem {real}")


class TestCustoPorRegistroEhCriterio(unittest.TestCase):
    """Prova a PROPRIEDADE do criterio de custo por registro com manifestos
    sinteticos, independente do payload real em disco: ele tem de disparar em
    INCHACO POR REGISTRO e ficar quieto em CRESCIMENTO LEGITIMO de conteudo
    (docs/2026-08-08_PO-orcamento-do-nucleo.md, secao 3). Sem esta prova, a
    constante de 75 B/registro seria so mais um numero magico -- o defeito que
    o parecer existe para matar."""

    def test_dobrar_registros_no_mesmo_custo_unitario_nao_reprova(self):
        """Base cresce em CONTEUDO -- o dobro de registros, cada um com o
        mesmo custo unitario de antes -- e o criterio fica quieto: registro
        novo traz seus proprios bytes, a razao nao se move."""
        base = {"kind-a": {"gzip_bytes": 6000, "registros": 100}}
        dobro = {"kind-a": {"gzip_bytes": 12000, "registros": 200}}
        custo_base = custo_por_registro_gzip(base, 100)
        custo_dobro = custo_por_registro_gzip(dobro, 200)
        self.assertEqual(custo_base, custo_dobro)
        self.assertLessEqual(custo_dobro, CUSTO_MAX_POR_REGISTRO_GZIP)

    def test_campo_vazando_sobe_o_custo_unitario_e_reprova(self):
        """Um campo novo sem consumidor (que deveria estar em DESCARTAR e nao
        esta) viaja para todos os registros da fatia: o custo por registro
        sobe e o criterio dispara -- e o modo de falha que este teste existe
        para pegar."""
        antes = {"kind-a": {"gzip_bytes": 6000, "registros": 100}}
        # +20 B/registro vazando: custo sobe de 60 (dentro do limite de 75)
        # para 80 (acima).
        vazando = {"kind-a": {"gzip_bytes": 6000 + 100 * 20, "registros": 100}}
        self.assertLessEqual(custo_por_registro_gzip(antes, 100),
                             CUSTO_MAX_POR_REGISTRO_GZIP)
        self.assertGreater(custo_por_registro_gzip(vazando, 100),
                           CUSTO_MAX_POR_REGISTRO_GZIP)


if __name__ == "__main__":
    unittest.main()
