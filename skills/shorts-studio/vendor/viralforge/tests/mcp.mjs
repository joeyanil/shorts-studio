import { spawn } from 'node:child_process';
import http from 'node:http';
import path from 'node:path';
import readline from 'node:readline';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

// Local mock of the Upload-Post API for publish_variant; no real network calls.
const uploads = [];
const mock = http.createServer((req, res) => {
  let body = '';
  req.on('data', (chunk) => {
    body += chunk;
  });
  req.on('end', () => {
    res.setHeader('content-type', 'application/json');
    if (req.method === 'POST' && req.url === '/api/upload') {
      uploads.push({ headers: req.headers, body });
      res.end(JSON.stringify({ success: true, request_id: 'mock-req-1' }));
      return;
    }
    res.end(
      JSON.stringify({
        status: 'completed',
        external_id: 'g3',
        results: [{ platform: 'tiktok', success: true, post_url: 'https://www.tiktok.com/@brand/video/1' }],
      }),
    );
  });
});
await new Promise((resolve) => mock.listen(0, '127.0.0.1', resolve));

const child = spawn('node', [path.join(ROOT, 'mcp', 'server.mjs')], {
  stdio: ['pipe', 'pipe', 'pipe'],
  env: {
    ...process.env,
    UPLOAD_POST_API_KEY: 'test-key',
    UPLOAD_POST_USER: 'brand',
    UPLOAD_POST_API_URL: `http://127.0.0.1:${mock.address().port}`,
  },
});
const rl = readline.createInterface({ input: child.stdout });
const pending = new Map();
let nextId = 1;

rl.on('line', (line) => {
  const message = JSON.parse(line);
  if (pending.has(message.id)) {
    pending.get(message.id)(message);
    pending.delete(message.id);
  }
});

function request(method, params) {
  return new Promise((resolve, reject) => {
    const id = nextId++;
    pending.set(id, resolve);
    child.stdin.write(`${JSON.stringify({ jsonrpc: '2.0', id, method, params })}\n`);
    setTimeout(() => reject(new Error(`timeout: ${method}`)), 15000);
  });
}

const assert = (name, ok, detail = '') => {
  console.log(`${ok ? '✓' : '✗'} ${name}${detail ? ` · ${detail}` : ''}`);
  if (!ok) process.exitCode = 1;
};

const init = await request('initialize', {
  protocolVersion: '2024-11-05',
  capabilities: {},
  clientInfo: { name: 'viralforge-test', version: '1.0.0' },
});
assert('initialize', init.result?.serverInfo?.name === 'viralforge');
assert('protocolVersion', Boolean(init.result?.protocolVersion), init.result?.protocolVersion);

const list = await request('tools/list', {});
const names = list.result?.tools?.map((tool) => tool.name) ?? [];
assert('tools/list', names.length === 5 && names.includes('publish_variant'), names.join(', '));

const cases = await request('tools/call', { name: 'list_cases', arguments: {} });
const text = cases.result?.content?.[0]?.text ?? '';
assert('list_cases', text.includes('glow') && text.includes('lamp'));

const analysis = await request('tools/call', {
  name: 'analyze_video',
  arguments: { path: path.join(ROOT, 'public', 'media', 'glow.mp4') },
});
const dna = analysis.result?.content?.[0]?.text ?? '';
assert('analyze_video', dna.includes('"shotCount": 5'), dna.includes('"bpm"') ? 'bpm present' : 'bpm missing');

const video = path.join(ROOT, 'public', 'media', 'glow.mp4');
const publishArgs = { video, variantId: 'g3', title: 'hook g3', platforms: ['tiktok'] };
const preview = await request('tools/call', { name: 'publish_variant', arguments: publishArgs });
const previewText = preview.result?.content?.[0]?.text ?? '';
assert('publish_variant preview', previewText.includes('"status": "preview"') && uploads.length === 0);

const published = await request('tools/call', { name: 'publish_variant', arguments: { ...publishArgs, confirm: true } });
const publishedText = published.result?.content?.[0]?.text ?? '';
const sent = uploads[0];
assert('publish_variant posts once', uploads.length === 1);
assert('publish_variant Apikey header', sent?.headers.authorization === 'Apikey test-key');
assert('publish_variant AI label + external_id', /name="is_ai_generated"\r\n\r\ntrue/.test(sent?.body) && /name="external_id"\r\n\r\ng3/.test(sent?.body));
assert('publish_variant result', publishedText.includes('"status": "completed"') && publishedText.includes('tiktok.com/@brand/video/1'));

child.kill('SIGTERM');
mock.close();
console.log('mcp checks complete');
