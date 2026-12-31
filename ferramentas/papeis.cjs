// Fotografa os papéis do portfólio com o mesmo código de desenho do site.
// Uso: node ferramentas/papeis.cjs <pasta do repo lucasrikelmi.dev> <pasta de saída>
const http = require("http"), fs = require("fs"), path = require("path");
const { chromium } = require("playwright");
const [site, saida] = process.argv.slice(2).map((p) => path.resolve(p));
const TIPOS = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".webp": "image/webp" };

(async () => {
  const srv = http.createServer((q, r) => {
    const f = path.join(site, decodeURIComponent(new URL(q.url, "http://x").pathname).replace(/\/$/, "/index.html"));
    if (!f.startsWith(site) || !fs.existsSync(f)) return r.writeHead(404).end();
    r.writeHead(200, { "content-type": TIPOS[path.extname(f)] || "application/octet-stream" }).end(fs.readFileSync(f));
  }).listen(0, "127.0.0.1");
  await new Promise((ok) => srv.once("listening", ok));
  const nav = await chromium.launch();
  const pg = await nav.newPage({ viewport: { width: 1280, height: 800 }, reducedMotion: "reduce" });
  await pg.goto(`http://127.0.0.1:${srv.address().port}/`);
  await pg.evaluate(() => document.fonts.ready);
  const fotos = await pg.evaluate(async () => {
    const m = (p) => import(new URL(p, location.href).href);
    const [P, D, C, B, L, M, N, K, Z, S] = await Promise.all(
      ["palco", "desenho", "cores", "dados"].map((n) => m(`js/nucleo/${n}.js`)).concat(
        ["benigno", "locadora", "mapa", "nexo", "candeia", "brasil"].map((n) => m(`js/cenas/${n}.js`))),
    ).then(([P, D, C, dados, B, L, M, N, K, S]) => [P, D, C, B, L, M, N, K, dados, S]);
    await Promise.all(["900 25px", "700 17px", "500 12px"].map((f) => document.fonts.load(`${f} Archivo`)));
    await document.fonts.load("30px 'Reenie Beanie'");
    P.defineTema("light");
    const tira = (w, h, z, fn) => {
      const c = document.createElement("canvas");
      c.width = w * z; c.height = h * z;
      D.CACHE.clear();
      P.definePalco(w, h, false, z);
      const x = c.getContext("2d");
      x.scale(z, z);
      P.defineCtx(x);
      fn();
      return c.toDataURL("image/webp", 0.9);
    };
    const T = C.TINTAS;
    const brasil = (o) =>
      D.folhaDePapel(300, 300, { ...o, cor: T.noite }, () => {
        const c = P.ctx, e = 7, ox = 150 + 54.3 * 0.97 * e, oy = 150 - 14.2 * e;
        c.beginPath();
        for (let i = 0; i < Z.TOTAL_MUNICIPIOS; i++) {
          const r = [0.5, 0.8, 1.2, 1.7][S.faixaDeObra[i]], x = ox + Z.pontosMunicipios[i][0] * e, y = oy + Z.pontosMunicipios[i][1] * e;
          if (x > 294) continue;
          c.moveTo(x + r, y); c.arc(x, y, r, 0, 7);
        }
        c.fillStyle = T.sol; c.fill();
      });
    const pente = (o) =>
      D.folhaDePapel(168, 52, { ...o, cor: "#1f6b52" }, () => {
        for (let i = 0; i < 5; i++) D.retangulo(9 + i * 31, 9, 25, 24, "#0d241f", 2);
        for (let i = 0; i < 24; i++) D.retangulo(6 + i * 6.6, 44, 4, 8, T.sol);
      });
    // folha grande na memória, para a capa do mapa sair nítida
    const medeGrande = () => { M.defineFolhaCache(null); P.definePalco(1800, 1800, false, 1); M.medeMapa(); };
    // todas as folhas na mesma altura: no README, o texto ao lado não escapa para baixo da imagem
    const ALTO = 540;
    return {
      locadora: tira(340, ALTO, 1.6, () => C.comTinta("locadora", () => { L.contrato({ x: 168, y: 216, s: 1, r: -0.035, alto: 6 }, 1, false); L.carro(168, 208, 1.12, -0.11); })),
      benigno: tira(340, ALTO, 1.6, () => C.comTinta("benigno", () => B.checkin({ x: 168, y: 202, s: 1, r: 0.035, alto: 6 }, 1, 1))),
      nexo: tira(340, ALTO, 1.6, () => N.cartaParada({ x: 168, y: 206, s: 1, r: 0.03, alto: 6 })),
      brasil: tira(340, ALTO, 1.6, () => brasil({ x: 167, y: 165, s: 1, r: 0.04, alto: 6 })),
      simulador: tira(340, ALTO, 1.6, () => pente({ x: 167, y: 120, s: 1.85, r: -0.04, alto: 6 })),
      candeia: (medeGrande(), tira(340, ALTO, 1.6, () => { const e = (262 * 3) / M.FOLHA.w; M.mapaDobrado(166, 232, e, 0, 0, 0, -0.035, 6); })),
      resposta: tira(860, 300, 2, () => { M.defineFolhaCache(null); M.medeMapa(); K.descidaAteARua(3.69); }),
    };
  });
  for (const [n, u] of Object.entries(fotos)) fs.writeFileSync(path.join(saida, n + ".webp"), Buffer.from(u.split(",")[1], "base64"));
  await nav.close();
  srv.close();
})();
