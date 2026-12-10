// Renderiza a apresentação ZXtrack a partir de deck.html.
//
// Uso:
//   node render.mjs previa  <h|v> <pasta>             PNG de cada slide (estado final, 1x)
//   node render.mjs pdf     <h|v> <arquivo.pdf>
//   node render.mjs video   <h|v> <escala> <fps> <arquivo.mp4> [audio.wav] [--crf N] [--max-mb N]
//   node render.mjs tempos  <arquivo.json>            exporta a linha do tempo (para a trilha)
//
// Opcionais em qualquer comando:
//   --deck <arquivo.html>  usa outro deck (ex.: o vídeo do ZXits)
//   --corte 15             versão curta do roteiro (~15 s)
//   --q 'ping=1'           parâmetros extras na URL do deck
//   --de 44 --ate 49.4     (vídeo) renderiza só esse trecho, com o áudio alinhado
//
// O vídeo é desenhado quadro a quadro por window.render(t): o resultado é
// determinístico e não depende da velocidade da máquina.
import path from 'node:path';
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
// Playwright local do projeto ou, na falta, o instalado globalmente.
let chromium;
try { ({ chromium } = await import('playwright')); }
catch { ({ chromium } = createRequire(import.meta.url)(path.join(execSync('npm root -g').toString().trim(), 'playwright'))); }
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync, statSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const ARGS = process.argv.slice(2);
const kDeck = ARGS.indexOf('--deck');
const DECK = pathToFileURL(kDeck >= 0 ? path.resolve(ARGS.splice(kDeck, 2)[1]) : path.join(AQUI, 'deck.html')).href;
const kCorte = ARGS.indexOf('--corte');
const CORTE = kCorte >= 0 ? `&corte=${ARGS.splice(kCorte, 2)[1]}` : '';
const tira = n => { const k = ARGS.indexOf(n); return k >= 0 ? ARGS.splice(k, 2)[1] : null; };
const QX = tira('--q'), EXTRA = QX ? '&' + QX : '';
const DE = +(tira('--de') ?? 0), ATE = tira('--ate');
const DIM = { h: [1920, 1080], v: [1080, 1920] };

async function abre(o, modo, escala = 1) {
  const [w, h] = DIM[o];
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: escala });
  await page.goto(`${DECK}?o=${o}&modo=${modo}${CORTE}${EXTRA}`);
  await page.evaluate(() => window.PRONTO);
  return { browser, page, w, h };
}

async function previa(o, pasta) {
  mkdirSync(pasta, { recursive: true });
  const { browser, page, h } = await abre(o, 'pdf', 1);
  const n = await page.locator('.slide').count();
  for (let i = 0; i < n; i++) {
    await page.locator('.slide').nth(i).screenshot({ path: path.join(pasta, `s${String(i + 1).padStart(2, '0')}.png`) });
  }
  await browser.close();
  console.log(`${n} slides em ${pasta}`);
}

async function pdf(o, saida) {
  const { browser, page, w, h } = await abre(o, 'pdf', 1);
  await page.pdf({ path: saida, width: `${w}px`, height: `${h}px`, printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  await browser.close();
  console.log('PDF', saida, (statSync(saida).size / 1e6).toFixed(1), 'MB');
}

async function tempos(saida, o = 'h') {
  const { browser, page } = await abre(o, 'video', 1);
  const tl = await page.evaluate(() => ({ slides: window.TIMELINE, duracao: window.DURACAO }));
  writeFileSync(saida, JSON.stringify(tl, null, 2));
  await browser.close();
  console.log('linha do tempo', saida, tl.duracao, 's');
}

async function video(o, escala, fps, saida, audio, { crf = 18, maxMb = 0 } = {}) {
  const { browser, page, w, h } = await abre(o, 'video', escala);
  const dur = +process.env.ZX_DUR || await page.evaluate(() => window.DURACAO);
  const t0 = DE, t1 = ATE != null ? Math.min(+ATE, dur) : dur;
  const nq = Math.round((t1 - t0) * fps);
  const W = w * escala, H = h * escala;

  // Com teto de tamanho (WhatsApp), calcula o bitrate de vídeo para caber.
  const venc = maxMb
    ? ['-b:v', `${Math.floor((maxMb * 8e6 * 0.94) / (t1 - t0) - 192e3)}`, '-maxrate', `${Math.floor((maxMb * 8e6 * 1.3) / (t1 - t0))}`, '-bufsize', '8M']
    : ['-crf', String(crf)];
  const args = [
    '-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    ...(audio ? ['-ss', String(t0), '-i', audio] : []),
    '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-pix_fmt', 'yuv420p', ...venc,
    '-vf', `scale=${W}:${H}:flags=lanczos`, '-r', String(fps), '-movflags', '+faststart',
    ...(audio ? ['-c:a', 'aac', '-b:a', '192k', '-shortest'] : []),
    saida,
  ];
  const ff = spawn('ffmpeg', args, { stdio: ['pipe', 'inherit', 'inherit'] });
  const fim = new Promise((ok, erro) => ff.on('close', c => (c === 0 ? ok() : erro(new Error('ffmpeg ' + c)))));

  const relogio = Date.now();
  for (let f = 0; f < nq; f++) {
    await page.evaluate(t => window.render(t), t0 + f / fps);
    const buf = await page.screenshot({ type: 'jpeg', quality: 95 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 150 === 0) console.log(`${saida}: quadro ${f}/${nq} (${((Date.now() - relogio) / 1000).toFixed(0)}s)`);
  }
  ff.stdin.end();
  await fim;
  await browser.close();
  console.log('vídeo', saida, `${W}x${H}`, (statSync(saida).size / 1e6).toFixed(1), 'MB');
}

const [cmd, ...a] = ARGS;
const flag = (n, d) => { const k = a.indexOf(n); return k >= 0 ? +a[k + 1] : d; };
if (cmd === 'previa') await previa(a[0], a[1]);
else if (cmd === 'pdf') await pdf(a[0], a[1]);
else if (cmd === 'tempos') await tempos(a[0], a[1] || 'h');
else if (cmd === 'video') await video(a[0], +a[1], +a[2], a[3], a[4] && !a[4].startsWith('--') ? a[4] : null, { crf: flag('--crf', 18), maxMb: flag('--max-mb', 0) });
else { console.error('comando desconhecido'); process.exit(1); }
