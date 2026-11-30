const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');

const DIR = __dirname;
const tl = JSON.parse(fs.readFileSync(path.join(DIR, 'timeline.json'), 'utf8'));
const ev = JSON.parse(fs.readFileSync(path.join(DIR, 'envelope.json'), 'utf8'));

const CARDS = [
  { n: 1, text: '1,5 L de salive<br>par jour',        color: '#FF4664', start: 3.28,  end: 5.90 },
  { n: 2, text: 'pH 1,5 :<br>ça attaque l\'acier',    color: '#6E5CFF', start: 12.40, end: 18.10 },
  { n: 3, text: 'Paroi neuve<br>en 3 jours',          color: '#14A0E6', start: 26.90, end: 34.30 },
];

const DATA = { subs: tl.subs, cards: CARDS, env: ev.env };
const FPS = 30, N = ev.env.length;
const OUT = path.join(DIR, 'frames');
fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });

(async () => {
  const browser = await chromium.launch({ args: ['--no-proxy-server','--use-gl=angle', '--use-angle=swiftshader', '--force-device-scale-factor=1'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.addInitScript(`window.__DATA = ${JSON.stringify(DATA)};`);
  await page.goto('http://127.0.0.1:8765/scene.html');
  await page.waitForFunction('window.__ready === true', { timeout: 60000 });
  await page.evaluate(() => document.fonts.ready);

  const t0 = Date.now();
  for (let f = 0; f < N; f++) {
    await page.evaluate((t) => window.renderAt(t), f / FPS);
    await page.screenshot({
      path: path.join(OUT, String(f).padStart(5, '0') + '.jpg'),
      type: 'jpeg', quality: 95, animations: 'disabled',
    });
    if (f % 150 === 0) console.log(`frame ${f}/${N} — ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  console.log(`terminé : ${N} images en ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  await browser.close();
})();
