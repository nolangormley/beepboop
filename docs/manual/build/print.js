// node print.js in.html out.pdf  (Playwright's Chromium)
const { chromium } = require('playwright');
(async () => {
  const [inp, out] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + require('path').resolve(inp), { waitUntil: 'networkidle' });
  await p.pdf({ path: out, format: 'Letter', printBackground: true, preferCSSPageSize: true,
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="font-size:8px;width:100%;text-align:center;color:#888">BEEPBOOP DMTR-1 user manual &middot; <span class="pageNumber"></span></div>',
    margin: { top: '0.55in', bottom: '0.6in', left: '0.6in', right: '0.6in' } });
  await b.close();
})();
