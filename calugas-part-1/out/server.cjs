// Tiny static file server with HTTP Range support, so the video can be
// streamed, seeked and downloaded straight from the live preview.
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');

const ROOT = __dirname;
const PORT = Number(process.env.PORT || 8000);
const FILE = 'calugas-part1.mp4';

const PAGE = `<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Calugas — Part 1</title>
<style>
  :root { color-scheme: dark; }
  body { margin:0; min-height:100vh; display:grid; place-items:center; background:#0b0b10;
         font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,sans-serif; color:#e9e6df; }
  .card { width:min(92vw,420px); text-align:center; padding:28px 22px 26px; }
  h1 { font-size:19px; letter-spacing:.1em; text-transform:uppercase; margin:0 0 4px; font-weight:800; }
  p  { margin:0 0 20px; color:#9a948c; font-size:13px; letter-spacing:.04em; }
  video { width:100%; border-radius:14px; background:#000; box-shadow:0 18px 50px rgba(0,0,0,.6); }
  a.btn { display:block; margin-top:22px; padding:16px 20px; border-radius:12px; text-decoration:none;
          background:#f2b01e; color:#150f02; font-weight:800; letter-spacing:.06em; text-transform:uppercase;
          font-size:14px; }
  a.btn:active { transform:scale(.99); }
  small { display:block; margin-top:12px; color:#6d675f; font-size:11.5px; letter-spacing:.05em; }
</style></head><body>
<div class="card">
  <h1>Every Country's Craziest Soldier</h1>
  <p>Part 1 · Philippines · 48s · 1080×1920</p>
  <video src="/${FILE}" controls playsinline preload="metadata"></video>
  <a class="btn" href="/${FILE}" download="${FILE}">Download MP4 · 18 MB</a>
  <small>Tap the button on mobile to save it to your device.</small>
</div></body></html>`;

http.createServer((req, res) => {
  const url = decodeURIComponent((req.url || '/').split('?')[0]);
  if (url === '/' || url === '/index.html') {
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' });
    return res.end(PAGE);
  }
  const name = path.basename(url);
  const file = path.join(ROOT, name);
  if (!fs.existsSync(file) || !fs.statSync(file).isFile()) {
    res.writeHead(404, { 'Content-Type': 'text/plain' });
    return res.end('not found');
  }
  const { size } = fs.statSync(file);
  const type = name.endsWith('.mp4') ? 'video/mp4' : 'application/octet-stream';
  const range = req.headers.range;
  if (range) {
    const m = /bytes=(\d*)-(\d*)/.exec(range);
    const start = m && m[1] ? Number(m[1]) : 0;
    const end = m && m[2] ? Number(m[2]) : size - 1;
    res.writeHead(206, {
      'Content-Type': type,
      'Content-Range': `bytes ${start}-${end}/${size}`,
      'Accept-Ranges': 'bytes',
      'Content-Length': end - start + 1,
      'Content-Disposition': `inline; filename="${name}"`,
    });
    return fs.createReadStream(file, { start, end }).pipe(res);
  }
  res.writeHead(200, {
    'Content-Type': type,
    'Content-Length': size,
    'Accept-Ranges': 'bytes',
    'Content-Disposition': `inline; filename="${name}"`,
  });
  if (req.method === 'HEAD') return res.end();
  fs.createReadStream(file).pipe(res);
}).listen(PORT, '0.0.0.0', () => console.log(`serving on 0.0.0.0:${PORT}`));
