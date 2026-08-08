/**
 * O boneco do avatar dentro do documento -- spec
 * `2026-08-01-avatar-do-personagem.md`, decisao 7 e passo 4 da ordem.
 *
 * Guarda a SELECAO, nunca a imagem: peca por slot (com cor) e o corpo
 * escolhido -- o mesmo espirito do hash `body=...&hair=...` do gerador
 * original. O canvas recompoe a partir disso.
 *
 * Vai dentro de `manual` (nao em `escolhas[]`): o motor NUNCA varre `manual`
 * (`doc.ts` ja garante isso desde @1 -> @2, e nenhum lugar do motor le esse
 * bloco -- conferido com grep antes de escrever isto). E o que satisfaz a
 * trava da spec ("nao toca o motor", "nao entra nas fixtures, nao afeta a
 * paridade Python/TS"): o avatar fica fora do alcance de `visao()` por
 * construcao, nao por disciplina.
 *
 * ID orfao (peca que sumiu do catalogo entre snapshots) NAO e problema
 * daqui -- e do renderer (`montarCamadas`, no pacote `waybuilder-avatar`,
 * que ja produz avatar parcial + aviso). Este modulo so garante que a FORMA
 * dos dados sobrevive: peca malformada e descartada, nunca lanca.
 */
import type { Documento } from "./motor/tipos";

/** Uma peca equipada num slot: o id do catalogo e as cores escolhidas. */
export interface PecaDoAvatar {
  id: string;
  cores?: Record<string, string>;
}

/**
 * O formato minimo que reconstroi o boneco.
 *
 * `animacao`/`direcao` FICAM DE FORA de proposito: sao preferencia de
 * VISUALIZACAO (qual frame o jogador esta olhando agora na rota de dev), nao
 * parte da ficha -- o hash do gerador original tambem nunca guardou isso.
 * Persistir travaria o app sempre na ultima pose olhada em vez de abrir no
 * padrao ("idle"/"frente"), e nao muda o boneco reconstruido.
 */
export interface AvatarSalvo {
  corpo: string;
  selecao: Record<string, PecaDoAvatar>;
}

function pecaValida(v: unknown): v is PecaDoAvatar {
  return typeof v === "object" && v !== null
    && typeof (v as { id?: unknown }).id === "string";
}

/**
 * O avatar salvo no documento, ou `null` se nao ha nenhum ou a forma nao bate.
 *
 * Nunca lanca: `manual` e escrito a mao com frequencia (e o bloco "sagrado"
 * do jogador), e um avatar malformado ali tem de abrir o app do mesmo jeito
 * que um documento `@futuro` abre -- intacto, sem crash. Peca individual
 * malformada e descartada e as demais sobrevivem: avatar parcial, nunca erro.
 */
export function lerAvatar(doc: Documento): AvatarSalvo | null {
  const bruto = doc.manual?.["avatar"];
  if (typeof bruto !== "object" || bruto === null) return null;
  const { corpo, selecao } = bruto as Partial<AvatarSalvo>;
  if (typeof corpo !== "string") return null;
  if (typeof selecao !== "object" || selecao === null) return null;

  const limpa: Record<string, PecaDoAvatar> = {};
  for (const [slot, peca] of Object.entries(selecao)) {
    if (pecaValida(peca)) limpa[slot] = peca;
  }
  return { corpo, selecao: limpa };
}

/**
 * Grava o avatar no documento.
 *
 * Faz spread por cima do `manual` existente -- nunca por cima das outras
 * chaves que o jogador guardou la (`hp_bonus`, `itens_caseiros`...). O resto
 * do documento (`escolhas`, `identidade`, `id`) nao e tocado: e a mesma
 * garantia que `escolher()` da pro resto do doc.
 */
export function gravarAvatar(doc: Documento, avatar: AvatarSalvo): Documento {
  return { ...doc, manual: { ...doc.manual, avatar } };
}
