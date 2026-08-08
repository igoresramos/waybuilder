/**
 * Prova que a cabeca acompanha o tom de pele (`match_body_color`).
 *
 * Clica num tom diferente e compara o pixel do rosto com o do torso: sem a
 * heranca, o rosto fica na cor antiga e o torso muda -- o defeito que a flag
 * corrige.
 */
import { chromium } from "playwright";

const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 500, height: 500 } });
const erros = [];
p.on("pageerror", (e) => erros.push(String(e)));
await p.goto(process.env.URL ?? "http://127.0.0.1:5181/#/avatar", { waitUntil: "networkidle" });
await p.waitForTimeout(2000);

const amostra = () =>
  p.evaluate(() => {
    const ctx = document.querySelector(".avatar-palco canvas").getContext("2d");
    const px = (x, y) => Array.from(ctx.getImageData(x, y, 1, 1).data).slice(0, 3).join(",");
    return { rosto: px(128, 100), torso: px(128, 185) };
  });

const antes = await amostra();
const tons = p.locator(".avatar-tons button");
const oferecidos = await tons.count();
await tons.nth(6).click();          // um tom bem diferente do padrao
await p.waitForTimeout(1500);
const depois = await amostra();

// O seletor de pele passou a oferecer TODAS as paletas que o canal do corpo
// declara -- inclusive `all.lpcr`, que e outro MATERIAL. A heranca precisa
// atravessar a chave qualificada `paleta:nome`, senao o rosto fica no tom
// velho e o torso no novo.
const universal = p.locator('.avatar-tons button[aria-label*="all.lpcr"]');
const temUniversal = await universal.count();
let depoisUniversal = null;
if (temUniversal) {
  await universal.nth(20).click();
  await p.waitForTimeout(1500);
  depoisUniversal = await amostra();
}

const coerente = depois.rosto === depois.torso;
const universalCoerente = depoisUniversal !== null
  && depoisUniversal.rosto === depoisUniversal.torso;
const seg = erros.filter((e) => /SecurityError/i.test(e));

// o script sempre computou a comparacao (`coerente`); so faltava o gate --
// sem process.exit ele sempre saia 0, tornando o assert mudo
const falhas = [];
if (!coerente) falhas.push(`rosto e torso divergem apos trocar tom: rosto=${depois.rosto} torso=${depois.torso}`);
if (temUniversal && !universalCoerente) falhas.push(`com paleta all.lpcr: rosto e torso divergem: rosto=${depoisUniversal.rosto} torso=${depoisUniversal.torso}`);
if (seg.length) falhas.push(`SecurityError: ${seg[0]}`);

console.log(JSON.stringify({
  tonsOferecidos: oferecidos,
  tonsDeAllLpcr: temUniversal,
  antes, depois,
  rostoMudou: antes.rosto !== depois.rosto,
  torsoMudou: antes.torso !== depois.torso,
  coerente,
  universal: depoisUniversal,
  universalMudou: depoisUniversal !== null
    && depoisUniversal.torso !== depois.torso,
  universalCoerente,
  erros, falhas,
}, null, 1));
await b.close();
process.exit(falhas.length === 0 ? 0 : 1);
