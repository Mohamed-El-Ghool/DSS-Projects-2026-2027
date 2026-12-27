'use strict';

const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const { URL } = require('node:url');

const {
  openDb,
  getCatalog,
  getOverview,
  getSqlPresets,
  runSqlPreset,
  runOlapOperation
} = require('./sql_olap_service');
const { buildDecisionModel } = require('./decision_engine');

const PUBLIC_DIR = path.join(__dirname, 'public');

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png'
};

function sendJson(res, statusCode, payload) {
  const body = JSON.stringify(payload);
  res.writeHead(statusCode, {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store'
  });
  res.end(body);
}

function readJsonBody(req) {
  return new Promise((resolve, reject) => {
    let data = '';
    req.on('data', (chunk) => {
      data += chunk;
      if (data.length > 1024 * 1024) {
        reject(new Error('Request body too large'));
      }
    });
    req.on('end', () => {
      if (!data.trim()) {
        resolve({});
        return;
      }
      try {
        resolve(JSON.parse(data));
      } catch (err) {
        reject(new Error('Invalid JSON payload'));
      }
    });
    req.on('error', reject);
  });
}

function serveStatic(res, pathname) {
  const relPath = pathname === '/' ? 'index.html' : pathname.replace(/^\/+/, '');
  const resolved = path.resolve(PUBLIC_DIR, relPath);
  if (!resolved.startsWith(path.resolve(PUBLIC_DIR))) {
    sendJson(res, 403, { error: 'Forbidden' });
    return;
  }
  if (!fs.existsSync(resolved) || fs.statSync(resolved).isDirectory()) {
    sendJson(res, 404, { error: 'Not found' });
    return;
  }
  const ext = path.extname(resolved).toLowerCase();
  const contentType = MIME_TYPES[ext] || 'application/octet-stream';
  res.writeHead(200, { 'Content-Type': contentType });
  fs.createReadStream(resolved).pipe(res);
}

function createServer(db) {
  return http.createServer(async (req, res) => {
    try {
      const url = new URL(req.url, 'http://localhost');
      const pathname = url.pathname;

      if (pathname === '/api/health' && req.method === 'GET') {
        return sendJson(res, 200, { status: 'ok', service: 'Smart Inventory Replenishment DSS' });
      }

      if (pathname === '/api/catalog' && req.method === 'GET') {
        return sendJson(res, 200, getCatalog(db));
      }

      if (pathname === '/api/overview' && req.method === 'GET') {
        return sendJson(res, 200, getOverview(db));
      }

      if (pathname === '/api/sql/presets' && req.method === 'GET') {
        return sendJson(res, 200, { presets: getSqlPresets() });
      }

      if (pathname === '/api/sql/run' && req.method === 'GET') {
        const id = url.searchParams.get('id') || 'sql-1';
        return sendJson(res, 200, runSqlPreset(db, id));
      }

      if (pathname === '/api/olap' && req.method === 'POST') {
        const body = await readJsonBody(req);
        return sendJson(res, 200, runOlapOperation(db, body));
      }

      if (pathname === '/api/decision' && req.method === 'POST') {
        const body = await readJsonBody(req);
        return sendJson(res, 200, buildDecisionModel(db, body));
      }

      if (req.method === 'GET') {
        return serveStatic(res, pathname);
      }

      return sendJson(res, 404, { error: 'Endpoint not found' });
    } catch (err) {
      return sendJson(res, 400, { error: err.message || 'Bad request' });
    }
  });
}

if (require.main === module) {
  const db = openDb();
  const port = Number(process.env.DSS_PORT || 3000);
  const server = createServer(db);
  server.listen(port, '127.0.0.1', () => {
    console.log(`Smart Inventory Replenishment DSS running at http://127.0.0.1:${port}`);
    console.log('Press Ctrl+C to stop the server.');
  });
  process.on('SIGINT', () => {
    server.close(() => {
      db.close();
      process.exit(0);
    });
  });
}

module.exports = { createServer };
