const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');

const DIR = __dirname;
const tl = JSON.parse(fs.readFileSync(path.join(DIR, 'timeline.json'), 'utf8'));
const ev = JSON.parse(fs.readFileSync(path.join(DIR, 'envelope.json'), 'utf8'));

const CARDS = [
  { n: 1, text: '400 à 600 millions<br>de neurones',      color: '#FF4664', start: 1.82,  end: 5.61  },
  { n: 2, text: '2 à 4 m vivant<br>7 m après la mort',    color: '#6E5CFF', start: 11.42, end: 19.07 },
  { n: 3, text: '30 à 40 m²<br>pas un court de tennis',   color: '#14A0E6', start: 24.34, end: 29.60 },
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
