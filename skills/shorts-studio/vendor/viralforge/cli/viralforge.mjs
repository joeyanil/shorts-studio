#!/usr/bin/env node
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { publishVariant } from '../mcp/publish.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');
const CASES = [
  { id: 'glow', title: '熬夜脸，还有救', category: '美妆 · 护肤', duration: 15 },
  { id: 'tote', title: '装得下电脑，还不像去上班', category: '鞋包 · 配饰', duration: 14 },
  { id: 'lamp', title: '30 块，把出租屋变成样板间', category: '家居 · 氛围', duration: 13 },
];

function help() {
  console.log(`viralforge 0.1.0 — deconstruct, replicate and variant short videos

Usage:
  viralforge analyze <video> [--out dna.json]   Local structural analysis
  viralforge report <dna.json>                  Print a Markdown report card
  viralforge cases                              List demo cases
  viralforge render <case-id>                   Re-render a demo film (needs dev server)
  viralforge publish <video> --variant <id> --title <hook> --platforms tiktok,youtube
                     [--description <text>] [--schedule <ISO-8601>] [--timezone <IANA>]
                     [--private] [--yes]          Optional: publish one variant via Upload-Post
  viralforge help

Notes:
  · analyze uses OpenCV + numpy; no API key required.
  · render requires FFmpeg and a running Vite dev server (npm run dev).
  · This CLI never downloads platform videos; pass a local file you own.
  · publish is optional and off by default: it needs UPLOAD_POST_API_KEY and UPLOAD_POST_USER,
    prints a preview, and only posts with --yes. Posts ask for the AI-generated disclosure
    (effect per platform in the preview). --private is TikTok/YouTube only.
`);
}

function analyze(args) {
  const outIndex = args.indexOf('--out');
  const out = outIndex >= 0 ? args[outIndex + 1] : null;
  if (outIndex >= 0 && (!out || out.startsWith('-'))) {
    console.error('Missing value for --out. Try: viralforge analyze ./video.mp4 --out dna.json');
    process.exit(2);
  }
  const input = args.find((arg, index) => !arg.startsWith('-') && (outIndex < 0 || index !== outIndex + 1));
  if (!input) {
    console.error('Missing video path. Try: viralforge analyze ./video.mp4');
    process.exit(2);
  }
  const python = spawnSync('python3', [path.join(ROOT, 'scripts', 'analyze.py'), input, ...(out ? ['--out', out] : [])], {
    stdio: 'inherit',
  });
  process.exit(python.status ?? 1);
}

function report(args) {
  const file = args[0];
  if (!file || !fs.existsSync(file)) {
    console.error('Missing dna.json. Run: viralforge analyze ./video.mp4 --out dna.json');
    process.exit(2);
  }
  let dna;
  try {
    dna = JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch {
    console.error(`Invalid dna.json: ${file}. Re-run: viralforge analyze ./video.mp4 --out dna.json`);
    process.exit(2);
  }
  const shots = dna.shots ?? [];
  const audio = dna.audio ?? {};
  const lines = [
    `# 爆款基因报告 · ${path.basename(file)}`,
    '',
    `- 时长：${dna.meta?.duration ?? '—'}s`,
    `- 分辨率：${dna.meta?.width ?? '—'}×${dna.meta?.height ?? '—'}`,
    `- 镜头：${shots.length} 个 · 平均 ${dna.structure?.averageShot ?? '—'}s · ${dna.structure?.pacing ?? '—'}`,
    `- BPM：${audio.bpm ?? '—'}`,
    `- 节拍锚点：${(audio.beats ?? []).slice(0, 8).join(', ') || '—'}`,
    '',
    '## 逐镜',
    '',
    '| # | 起止 | 时长 | 标签 |',
    '| --- | --- | --- | --- |',
    ...shots.map(
      (shot, index) =>
        `| ${index + 1} | ${shot.start}s–${shot.end}s | ${shot.duration}s | ${shot.label ?? '—'} |`,
    ),
    '',
    '## 可迁移公式（待补）',
    '',
    '> 钩子类型、情绪曲线与话术标注需要 WhisperX / 多模态模型；',
    '> 本地结构分析已完成。Web 工作台提供完整预置案例。',
    '',
  ];
  console.log(lines.join('\n'));
}

function render(args) {
  const id = args[0];
  if (!CASES.some((item) => item.id === id)) {
    console.error(`Unknown case: ${id}. Try one of ${CASES.map((item) => item.id).join(', ')}`);
    process.exit(2);
  }
  const result = spawnSync('npm', ['run', 'render', '--', '--case', id], { cwd: ROOT, stdio: 'inherit' });
  process.exit(result.status ?? 1);
}

async function publish(args) {
  const flag = (name) => {
    const index = args.indexOf(name);
    if (index < 0) return undefined;
    const value = args[index + 1];
    if (!value || value.startsWith('--')) {
      console.error(`Missing value for ${name}.`);
      process.exit(2);
    }
    return value;
  };
  const valued = new Set(['--variant', '--title', '--platforms', '--description', '--schedule', '--timezone']);
  const video = args.find((arg, index) => !arg.startsWith('--') && !valued.has(args[index - 1]));
  let result;
  try {
    result = await publishVariant({
      video,
      variantId: flag('--variant'),
      title: flag('--title'),
      description: flag('--description'),
      platforms: (flag('--platforms') ?? '').split(',').filter(Boolean),
      scheduledDate: flag('--schedule'),
      timezone: flag('--timezone'),
      visibility: args.includes('--private') ? 'private' : undefined,
      confirm: args.includes('--yes'),
    });
  } catch (err) {
    console.error(err?.message ?? err);
    process.exit(2);
  }
  if (result.status === 'preview') {
    console.log(JSON.stringify(result.plan, null, 2));
    console.log('\nPreview only. Re-run with --yes to publish.');
    return;
  }
  console.log(JSON.stringify(result, null, 2));
  if (['rejected', 'rate_limited', 'failed', 'unknown'].includes(result.status)) process.exit(1);
}

function main() {
  const [, , command = 'help', ...args] = process.argv;
  if (command === 'analyze') return analyze(args);
  if (command === 'report') return report(args);
  if (command === 'render') return render(args);
  if (command === 'publish') return publish(args);
  if (command === 'cases') {
    for (const item of CASES) {
      console.log(`${item.id.padEnd(6)} ${item.category.padEnd(10)} ${item.title} (${item.duration}s)`);
    }
    return;
  }
  if (command === 'version' || command === '--version') {
    console.log('0.1.0');
    return;
  }
  help();
}

main();
