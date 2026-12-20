'use strict';

const { RequestError } = require('./operations');
const limit = 2048;

async function readInput(req) {
  if (!/^application\/json(?:\s*;|$)/i.test(req.headers['content-type'] || '')) {
    throw new RequestError(415, 'JSON_REQUIRED', 'Send application/json.');
  }
  const oversized = () => { throw new RequestError(413, 'TOO_LARGE', 'Request exceeds 2048 bytes.'); };
  if (Number(req.headers['content-length']) > limit) oversized();
  let body = req.body;
  if (body === undefined) {
    const chunks = [];
    let size = 0;
    for await (const chunk of req) {
      size += chunk.length;
      if (size > limit) oversized();
      chunks.push(chunk);
    }
    body = Buffer.concat(chunks);
  }
  if (Buffer.isBuffer(body)) body = body.toString('utf8');
  if (typeof body !== 'string') {
    if (Buffer.byteLength(JSON.stringify(body)) > limit) oversized();
    return body;
  }
  if (Buffer.byteLength(body) > limit) oversized();
  try { return JSON.parse(body); }
  catch { throw new RequestError(400, 'INVALID_JSON', 'Invalid JSON.'); }
}

function api(method, handler) {
  return async function serve(req, res) {
    res.setHeader('Content-Type', 'application/json; charset=utf-8');
    res.setHeader('Cache-Control', 'private, no-store');
    res.setHeader('X-Content-Type-Options', 'nosniff');
    try {
      if (req.method !== method) {
        res.setHeader('Allow', method);
        throw new RequestError(405, 'METHOD_NOT_ALLOWED', 'Use ' + method + '.');
      }
      const payload = await handler(req);
      res.statusCode = 200;
      res.end(JSON.stringify(payload));
    } catch (err) {
      if (err instanceof RequestError) {
        res.statusCode = err.status;
        res.end(JSON.stringify({ code: err.code, error: err.message }));
      } else {
        res.statusCode = 500;
        res.end(JSON.stringify({ code: 'SERVER_ERROR', error: 'The simulation is temporarily unavailable.' }));
      }
    }
  };
}

module.exports = { api, readInput };
