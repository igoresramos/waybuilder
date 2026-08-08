/**
 * O boneco do avatar dentro do documento -- spec
 * `2026-08-01-avatar-do-personagem.md`, decisao 7 e passo 4 da ordem.
 *
 * `manual` e o bloco que o motor nunca varre (`doc.ts` ja garante isso desde
 * @1 -> @2): guardar o avatar ali e o que satisfaz a trava "nao toca o
 * motor". Este arquivo testa so a forma dos dados -- ID orfao contra o
 * catalogo e responsabilidade do renderer (`montarCamadas`, no pacote
 * `waybuilder-avatar`), nao daqui.
 */
import { describe, expect, it } from "vitest";
import type { Documento } from "./motor/tipos";
import { gravarAvatar, lerAvatar } from "./avatarDoc";

function documentoBase(): Documento {
  return {
    esquema: "waybuilder/personagem@3",
    id: "p1",
    identidade: { nome: "Teste" },
    escolhas: [],
    manual: { hp_bonus: 5, itens_caseiros: ["capa da vovo"] },
  };
}

describe("lerAvatar", () => {
  it("devolve null quando o documento nao tem avatar salvo", () => {
    expect(lerAvatar(documentoBase())).toBeNull();
  });

  it("devolve null quando `manual` nem existe", () => {
    const d: Documento = { escolhas: [] };
    expect(lerAvatar(d)).toBeNull();
  });

  it("nao lanca com `manual.avatar` malformado -- devolve null", () => {
    const d = { ...documentoBase(), manual: { avatar: "isto nao e um avatar" } };
    expect(lerAvatar(d)).toBeNull();
  });

  it("nao lanca quando falta `corpo` -- devolve null", () => {
    const d = { ...documentoBase(), manual: { avatar: { selecao: {} } } };
    expect(lerAvatar(d)).toBeNull();
  });

  it("descarta peca sem `id` mas preserva as demais -- avatar parcial, nunca crash", () => {
    const d = {
      ...documentoBase(),
      manual: {
        avatar: {
          corpo: "male",
          selecao: {
            body: { id: "body/body-color", cores: { cor: "ulpc:light" } },
            hair: { semId: true },
          },
        },
      },
    };
    expect(lerAvatar(d)).toEqual({
      corpo: "male",
      selecao: { body: { id: "body/body-color", cores: { cor: "ulpc:light" } } },
    });
  });
});

describe("gravarAvatar", () => {
  it("round-trip: o que foi gravado e o que se le de volta", () => {
    const avatar = {
      corpo: "female",
      selecao: {
        body: { id: "body/body-color", cores: { cor: "ulpc:light" } },
        hair: { id: "hair/afro", cores: { cor: "ulpc:brown" } },
      },
    };
    const gravado = gravarAvatar(documentoBase(), avatar);
    expect(lerAvatar(gravado)).toEqual(avatar);
  });

  it("preserva as OUTRAS chaves de `manual` -- nunca sobrescreve o que o jogador guardou la", () => {
    const gravado = gravarAvatar(documentoBase(), { corpo: "male", selecao: {} });
    expect(gravado.manual?.hp_bonus).toBe(5);
    expect(gravado.manual?.itens_caseiros).toEqual(["capa da vovo"]);
  });

  it("nao muda `escolhas[]` nem qualquer outro campo do documento", () => {
    const base = documentoBase();
    const gravado = gravarAvatar(base, { corpo: "male", selecao: {} });
    expect(gravado.escolhas).toEqual(base.escolhas);
    expect(gravado.id).toBe(base.id);
    expect(gravado.identidade).toEqual(base.identidade);
  });
});
