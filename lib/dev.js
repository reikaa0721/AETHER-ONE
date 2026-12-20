'use strict';

const { createServer } = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const status = require('../api/status');
const pass = require('../api/pass');

const root = path.resolve(__dirname, '../public');
const mime = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript',
  '.mjs': 'text/javascript', '.json': 'application/json', '.jpg': 'image/jpeg',
  '.png': 'image/png', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.avif': 'image/avif',
  '.webm': 'video/webm', '.mp4': 'video/mp4', '.vtt': 'text/vtt; charset=utf-8',
  '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.mp3': 'audio/mpeg', '.m4a': 'audio/mp4',
  '.wasm': 'application/wasm', '.glb': 'model/gltf-binary', '.ico': 'image/x-icon'
};

function serve(req, res) {
  const fail = code => res.writeHead(code).end();
  let url;
  try { url = decodeURIComponent(new URL(req.url, 'http://localhost').pathname); }
  catch { return fail(400); }
  if (url === '/api/status') return status(req, res);
  if (url === '/api/pass') return pass(req, res);
  if (!['GET', 'HEAD'].includes(req.method)) return fail(405);
  if (url.includes('\x00')) return fail(400);
  const target = path.resolve(root, '.' + url + (url.endsWith('/') ? 'index.html' : ''));
  if (!target.startsWith(root + path.sep)) return fail(404);
  fs.realpath(target, (error, file) => {
    if (error || !file.startsWith(root + path.sep)) return fail(404);
    fs.stat(file, (err, stat) => {
      if (err || !stat.isFile()) return fail(404);
      let start = 0, end = stat.size - 1;
      if (req.headers.range) {
        const match = /^bytes=(\d*)-(\d*)$/.exec(req.headers.range);
        if (match && match[1]) {
          start = Number(match[1]);
          if (match[2]) end = Math.min(end, Number(match[2]));
        } else if (match && match[2]) {
          start = Math.max(0, stat.size - Number(match[2]));
        } else start = stat.size;
        if (start > end) {
          res.setHeader('Content-Range', 'bytes */' + stat.size);
          return fail(416);
        }
        res.statusCode = 206;
        res.setHeader('Content-Range', 'bytes ' + start + '-' + end + '/' + stat.size);
      }
      res.setHeader('Accept-Ranges', 'bytes');
      res.setHeader('Content-Type', mime[path.extname(file)] || 'application/octet-stream');
      res.setHeader('Content-Length', end - start + 1);
      if (req.method === 'HEAD' || !stat.size) return res.end();
      const stream = fs.createReadStream(file, { start, end });
      stream.on('error', () => res.destroy());
      res.on('close', () => stream.destroy());
      stream.pipe(res);
    });
  });
}
if (require.main === module) {
  const port = Number(process.env.PORT || 3000);
  createServer(serve).listen(port, process.env.HOST || '127.0.0.1', () => console.log('AETHER ONE listening on port', port));
}

module.exports = serve;
