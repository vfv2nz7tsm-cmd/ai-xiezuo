// 本地开发代理：localhost:3899/api/* → 81.70.174.77:8898/api/*
const http = require('http');
const https = require('https');

const TARGET = { host: '81.70.174.77', port: 8898 };

http.createServer((req, res) => {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Headers', '*');
  if (req.method === 'OPTIONS') { res.writeHead(204); res.end(); return; }

  // 静态文件：直接读本地
  if (!req.url.startsWith('/api/') && !req.url.startsWith('/footer')) {
    const fs = require('fs'), path = require('path');
    let fp = path.join(__dirname, req.url === '/' ? 'index.html' : req.url.split('?')[0]);
    try { res.end(fs.readFileSync(fp)); } catch { res.writeHead(404); res.end('Not found'); }
    return;
  }

  // API 请求：转发到生产
  const proxy = http.request({ ...TARGET, path: req.url, method: req.method, headers: { ...req.headers, host: TARGET.host } }, pr => {
    res.writeHead(pr.statusCode, pr.headers);
    pr.pipe(res);
  });
  proxy.on('error', e => { res.writeHead(502); res.end(e.message); });
  req.pipe(proxy);
}).listen(3899, () => console.log('代理服务器已启动 http://localhost:3899'));
