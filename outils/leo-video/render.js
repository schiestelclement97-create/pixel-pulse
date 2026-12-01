const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const DIR = __dirname;
const tl = JSON.parse(fs.readFileSync(path.join(DIR,'timeline.json'),'utf8'));

// bornes de scene deduites du minutage reel de la voix
const scenes = [];
for (const s of tl.sents) {
  const last = scenes[scenes.length-1];
  if (!last || last.n !== s.scene) scenes.push({ n: s.scene, start: last ? (last.end + s.start)/2 : 0, end: s.end });
  else last.end = s.end;
}
scenes[scenes.length-1].end = tl.total;
const DATA = { subs: tl.subs, sents: tl.sents, scenes };
console.log(JSON.stringify(scenes));

const FPS = 30, N = Math.ceil(tl.total * FPS) + 18;   // +0,6 s de fin tenue
const OUT = path.join(DIR,'frames');
fs.rmSync(OUT,{recursive:true,force:true}); fs.mkdirSync(OUT,{recursive:true});

(async () => {
  const browser = await chromium.launch({ args:['--no-proxy-server','--use-gl=angle','--use-angle=swiftshader','--force-device-scale-factor=1'] });
  const page = await browser.newPage({ viewport:{width:1080,height:1920}, deviceScaleFactor:1 });
  page.on('pageerror', e => console.log('PAGEERROR', e.message));
  await page.addInitScript(`window.__DATA = ${JSON.stringify(DATA)};`);
  await page.goto('http://127.0.0.1:8765/scene.html');
  await page.waitForFunction('window.__ready === true',{timeout:60000});
  await page.evaluate(() => document.fonts.ready);
  const only = process.argv[2] ? process.argv[2].split(',').map(Number) : null;
  const list = only || Array.from({length:N},(_,i)=>i);
  const t0 = Date.now();
  for (const f of list) {
    await page.evaluate(t => window.renderAt(t), f/FPS);
    await page.screenshot({ path: path.join(OUT,String(f).padStart(5,'0')+'.jpg'), type:'jpeg', quality:95, animations:'disabled' });
    if (!only && f % 150 === 0) console.log(`frame ${f}/${N} — ${((Date.now()-t0)/1000).toFixed(0)}s`);
  }
  console.log(`fini : ${list.length} images en ${((Date.now()-t0)/1000).toFixed(0)}s`);
  await browser.close();
})();
