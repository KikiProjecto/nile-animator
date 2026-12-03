import {createServer} from 'node:http';
import {readFile, mkdir, access, readdir, open, unlink} from 'node:fs/promises';
import {resolve, extname, relative, isAbsolute} from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import {chromium} from 'playwright-core';

const root = fileURLToPath(new URL('.', import.meta.url));
const cfg = JSON.parse(await readFile(resolve(root, 'project.json'), 'utf8'));
const proof = process.argv.includes('--proof');
const out = resolve(root, proof ? 'proof' : 'out/frames');
await mkdir(out, {recursive: true});
if ((await readdir(out)).length) throw Error('Output directory is not empty; preserve the earlier render and choose a fresh project/output.');
const browserPath = process.env.NILE_BROWSER || process.env.PLAYWRIGHT_CHROME || process.env.CHROME_PATH;
if (!browserPath) throw Error('Set NILE_BROWSER to an existing compatible Chromium executable; no browser is downloaded.');
await access(browserPath);
const lockPath = resolve(root, '.nile-render.lock');
const lock = await open(lockPath, 'wx');
const types = {'.html':'text/html', '.js':'text/javascript', '.json':'application/json', '.png':'image/png'};
const server = createServer(async (request, response) => {
  try {
    const pathname = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
    const path = resolve(root, '.' + (pathname === '/' ? '/index.html' : pathname));
    const rel = relative(root, path);
    if (rel.startsWith('..') || isAbsolute(rel)) {response.writeHead(403); response.end(); return;}
    response.setHeader('Content-Type', types[extname(path)] || 'application/octet-stream');
    response.end(await readFile(path));
  } catch {response.writeHead(404); response.end();}
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
let browser;
try {
  browser = await chromium.launch({executablePath:browserPath, headless:true});
  const page = await browser.newPage({viewport:{width:cfg.width,height:cfg.height}, deviceScaleFactor:1});
  const errors = [];
  page.on('pageerror', error => errors.push(String(error)));
  await page.goto(`http://127.0.0.1:${server.address().port}/`, {waitUntil:'networkidle'});
  await page.waitForFunction(() => window.NILE_READY);
  const times = proof ? [0, cfg.duration / 2, cfg.duration - 1 / cfg.fps] :
    Array.from({length:Math.round(cfg.duration * cfg.fps)}, (_, i) => i / cfg.fps);
  for (let i=0; i<times.length; i++) {
    await page.evaluate(t => window.renderFrame(t), times[i]);
    await page.screenshot({path:resolve(out, `${String(i).padStart(6,'0')}.png`)});
  }
  // A reverse seek must reproduce frame zero exactly.
  await page.evaluate(() => window.renderFrame(0));
  const rewind = await page.screenshot();
  const first = await readFile(resolve(out, '000000.png'));
  if (!rewind.equals(first)) throw Error('Reverse seek changed frame zero');
  if (errors.length) throw Error(errors.join('\n'));
  if (!proof) {
    const film = resolve(root, 'out/picture.mp4');
    const result = spawnSync('ffmpeg', ['-n','-v','error','-framerate',String(cfg.fps),'-i',resolve(out,'%06d.png'),
      '-frames:v',String(times.length),'-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',film], {stdio:'inherit'});
    if (result.status !== 0) throw Error('FFmpeg picture encoding failed');
  }
  console.log(JSON.stringify({status:'rendered', purpose:'technical starter; soundtrack and story required',
    technique:'real mesh 3D', frames:times.length, reverseSeek:'passed', output:out}));
} finally {
  if (browser) await browser.close();
  await new Promise(r => server.close(r));
  await lock.close();
  await unlink(lockPath);
}
