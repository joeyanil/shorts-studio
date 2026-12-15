/**
 * Optional publishing adapter: posts one rendered variant to social platforms via Upload-Post
 * (https://www.upload-post.com). Server/CLI side only: the key is read from the process env
 * (UPLOAD_POST_API_KEY) and never reaches the frontend. Without the key nothing changes.
 *
 * Safety rules:
 * - Nothing is published unless the caller passes confirm=true; otherwise a preview is returned.
 * - Every post asks for the AI-generated disclosure (is_ai_generated=true) and carries the variant
 *   id as external_id, so results can be traced back to the variant matrix. What that disclosure
 *   does differs per platform: see AI_DISCLOSURE below and
 *   https://docs.upload-post.com/guides/ai-content-labeling (the provider's contract).
 * - Private mode is only offered where the API has a private setting (PRIVATE_PLATFORMS); any other
 *   selection is rejected before a preview or a request.
 * - A deterministic request_id doubles as Idempotency-Key. Only 400/401/403/422 are a definitive
 *   rejection; a 5xx, a network error, a timeout or an unreadable 2xx is checked against the status
 *   endpoint and never retried blindly (that could publish twice).
 * - Every network call has a deadline (AbortController), so a stalled upload or status response
 *   cannot hang the MCP server or the CLI.
 */
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

export const PLATFORMS = ['tiktok', 'instagram', 'youtube', 'facebook', 'x', 'threads', 'linkedin', 'pinterest', 'bluesky'];
/** Platforms where Upload-Post exposes a private setting: TikTok privacy_level, YouTube privacyStatus. */
export const PRIVATE_PLATFORMS = ['tiktok', 'youtube'];
/**
 * What is_ai_generated=true does on each platform, per https://docs.upload-post.com/guides/ai-content-labeling
 * (and docs/api/upload-video). Facebook only has a Reels field, sent explicitly. Platforms marked
 * "none" have no API-level label: they may still label C2PA/IPTC-tagged media on their own.
 */
export const AI_DISCLOSURE = {
  tiktok: 'is_aigc: "Creator labeled as AI-generated" tag (Direct Post)',
  youtube: 'containsSyntheticMedia: altered/synthetic content disclosure',
  instagram: 'is_ai_generated flag stored on the post; Meta decides how the "AI info" label is shown',
  x: 'made_with_ai: AI-generated media disclosure',
  facebook: 'facebook_is_ai_generated: AI label on Reels only',
  threads: 'none (no API-level label)',
  linkedin: 'none (no API-level label; C2PA Content Credentials are auto-labeled)',
  pinterest: 'none (no API-level label; Pinterest detects IPTC/C2PA metadata)',
  bluesky: 'none (no API-level label)',
};
const REJECTED = new Set([400, 401, 403, 422]);
const ISO_DATE = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})(?::(\d{2})(?:\.\d+)?)?(Z|[+-]\d{2}:\d{2})?$/;
const MAX_SCHEDULE_MS = 365 * 24 * 3600 * 1000;
const DONE = new Set(['completed', 'failed']);

function apiBase(env) {
  return (env.UPLOAD_POST_API_URL || 'https://api.upload-post.com').replace(/\/+$/, '');
}

function isUrl(value) {
  return /^https?:\/\//i.test(value);
}

function fileDigest(file) {
  const hash = createHash('sha256');
  const fd = fs.openSync(file, 'r');
  const buffer = Buffer.alloc(1 << 20);
  try {
    let read;
    while ((read = fs.readSync(fd, buffer, 0, buffer.length, null)) > 0) hash.update(buffer.subarray(0, read));
  } finally {
    fs.closeSync(fd);
  }
  return hash.digest('hex');
}

function isValidTimeZone(timezone) {
  try {
    new Intl.DateTimeFormat('en-US', { timeZone: timezone });
    return true;
  } catch {
    return false;
  }
}

/** UTC milliseconds of a wall-clock time in an IANA zone (close enough for a range check). */
function zonedToUtc(parts, timezone) {
  const guess = Date.UTC(...parts);
  const wall = Object.fromEntries(
    new Intl.DateTimeFormat('en-US', { timeZone: timezone, hourCycle: 'h23', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit' })
      .formatToParts(new Date(guess))
      .map((part) => [part.type, Number(part.value)]),
  );
  const asUtc = Date.UTC(wall.year, wall.month - 1, wall.day, wall.hour, wall.minute, wall.second);
  return guess - (asUtc - guess);
}

/** Same rules as the Upload-Post API: ISO-8601, in the future, at most 365 days ahead. */
function checkSchedule(scheduledDate, timezone, now) {
  if (timezone && !scheduledDate) throw new Error('timezone only applies to scheduledDate; set both or neither.');
  if (!scheduledDate) return;
  const match = ISO_DATE.exec(scheduledDate);
  if (!match) throw new Error(`scheduledDate must be ISO-8601, e.g. "2030-01-01T10:00:00": got "${scheduledDate}".`);
  const [, year, month, day, hour, minute, second = '0', offset] = match;
  const parts = [Number(year), Number(month) - 1, Number(day), Number(hour), Number(minute), Number(second)];
  const calendar = new Date(Date.UTC(...parts));
  if (calendar.getUTCMonth() !== parts[1] || calendar.getUTCDate() !== parts[2] || parts[3] > 23 || parts[4] > 59 || parts[5] > 59) {
    throw new Error(`scheduledDate is not a valid date: "${scheduledDate}".`);
  }
  if (timezone && offset) throw new Error('scheduledDate already has a UTC offset; drop it or drop timezone.');
  if (timezone && !isValidTimeZone(timezone)) throw new Error(`timezone must be an IANA name such as "Asia/Shanghai": got "${timezone}".`);
  if (offset && offset !== 'Z' && (Number(offset.slice(1, 3)) > 23 || Number(offset.slice(4, 6)) > 59)) {
    throw new Error('scheduledDate has an invalid UTC offset.');
  }
  const at = offset ? Date.parse(scheduledDate) : timezone ? zonedToUtc(parts, timezone) : Date.UTC(...parts);
  if (!Number.isFinite(at)) throw new Error('scheduledDate is not a valid date.');
  if (at <= now) throw new Error(`scheduledDate must be in the future: "${scheduledDate}"${timezone ? ` (${timezone})` : offset ? '' : ' (UTC)'}.`);
  if (at - now > MAX_SCHEDULE_MS) throw new Error('scheduledDate must be at most 365 days ahead.');
}

/** Validate input and describe what would be published. Throws on invalid input. */
export function planPublish(input, env = process.env, now = Date.now()) {
  const video = String(input.video ?? '').trim();
  const variantId = String(input.variantId ?? '').trim();
  const title = String(input.title ?? '').trim();
  const platforms = [...new Set((input.platforms ?? []).map((item) => String(item).trim().toLowerCase()))];
  if (!video) throw new Error('video is required (a rendered variant file or an https URL).');
  if (!variantId) throw new Error('variantId is required; it is sent as external_id to trace results.');
  if (!title) throw new Error('title is required (use the variant hook).');
  if (!platforms.length) throw new Error(`platforms is required, e.g. ["tiktok","youtube"]. Supported: ${PLATFORMS.join(', ')}`);
  const unknown = platforms.filter((item) => !PLATFORMS.includes(item));
  if (unknown.length) throw new Error(`unsupported platform: ${unknown.join(', ')}. Supported: ${PLATFORMS.join(', ')}`);
  if (input.visibility && !['public', 'private'].includes(input.visibility)) {
    throw new Error('visibility must be "public" or "private".');
  }
  if (input.visibility === 'private') {
    const unsupported = platforms.filter((item) => !PRIVATE_PLATFORMS.includes(item));
    if (unsupported.length) {
      throw new Error(
        `private publishing is only supported on ${PRIVATE_PLATFORMS.join(', ')}; ${unsupported.join(', ')} would be public. ` +
          'Remove those platforms or publish publicly.',
      );
    }
  }
  const scheduledDate = input.scheduledDate ? String(input.scheduledDate).trim() : '';
  const timezone = input.timezone ? String(input.timezone).trim() : '';
  checkSchedule(scheduledDate, timezone, now);
  if (!isUrl(video)) {
    let stat;
    try {
      stat = fs.statSync(video);
    } catch {
      throw new Error(`video not found: ${video}`);
    }
    if (!stat.isFile()) throw new Error(`video must be a regular file: ${video}`);
  }

  const videoKey = isUrl(video) ? video : fileDigest(video);
  const requestId = `vf-${createHash('sha256')
    .update(
      JSON.stringify([
        videoKey,
        variantId,
        title,
        input.description ?? '',
        platforms,
        scheduledDate,
        timezone,
        input.visibility ?? 'public',
      ]),
    )
    .digest('hex')
    .slice(0, 32)}`;

  return {
    provider: 'upload-post',
    profile: env.UPLOAD_POST_USER || null,
    video,
    variantId,
    title,
    description: input.description || null,
    platforms,
    scheduledDate: scheduledDate || null,
    timezone: timezone || null,
    visibility: input.visibility || 'public',
    aiDisclosure: Object.fromEntries(platforms.map((item) => [item, AI_DISCLOSURE[item]])),
    requestId,
  };
}

async function buildForm(plan) {
  const form = new FormData();
  form.append('user', plan.profile);
  for (const platform of plan.platforms) form.append('platform[]', platform);
  if (isUrl(plan.video)) {
    form.append('video', plan.video);
  } else {
    form.append('video', await fs.openAsBlob(plan.video, { type: 'video/mp4' }), path.basename(plan.video));
  }
  form.append('title', plan.title);
  if (plan.description) form.append('description', plan.description);
  if (plan.scheduledDate) {
    form.append('scheduled_date', plan.scheduledDate);
    if (plan.timezone) form.append('timezone', plan.timezone);
  }
  if (plan.visibility === 'private') {
    // planPublish only allows private when every platform is in PRIVATE_PLATFORMS.
    if (plan.platforms.includes('tiktok')) form.append('privacy_level', 'SELF_ONLY');
    if (plan.platforms.includes('youtube')) form.append('privacyStatus', 'private');
  }
  form.append('is_ai_generated', 'true');
  // The cross-platform alias does not reach Facebook; its only documented label is for Reels.
  if (plan.platforms.includes('facebook')) form.append('facebook_is_ai_generated', 'true');
  form.append('external_id', plan.variantId);
  form.append('request_id', plan.requestId);
  form.append('async_upload', 'true');
  return form;
}

async function readJson(response) {
  try {
    return await response.json();
  } catch {
    return null;
  }
}

/**
 * fetch + JSON body with a hard deadline. Aborts the request (AbortController) and also stops
 * waiting on its own, so even a fetch that ignores the signal cannot hang the caller.
 * Resolves { response, body }; rejects on network error or timeout.
 */
async function fetchJson(fetch, url, init, timeoutMs) {
  const controller = new AbortController();
  let timer;
  const deadline = new Promise((_, reject) => {
    timer = setTimeout(() => {
      const err = new Error(`no response from Upload-Post within ${timeoutMs} ms`);
      controller.abort(err);
      reject(err);
    }, timeoutMs);
  });
  try {
    const response = await Promise.race([fetch(url, { ...init, signal: controller.signal }), deadline]);
    const body = await Promise.race([readJson(response), deadline]);
    return { response, body };
  } finally {
    clearTimeout(timer);
  }
}

function summarize(body) {
  return (body?.results ?? []).map((item) => ({
    platform: item.platform,
    success: item.success ?? item.status === 'completed',
    status: item.skipped ? 'skipped' : item.status ?? (item.success === true ? 'completed' : item.success === false ? 'failed' : null),
    url: item.post_url ?? item.url ?? null,
    error: item.error_message ?? item.error ?? null,
  }));
}

function unknownResult(plan, reason) {
  return {
    status: 'unknown',
    requestId: plan.requestId,
    externalId: plan.variantId,
    message: `${reason} Do not publish this variant again: check its status first (request_id ${plan.requestId}, Upload-Post dashboard history or GET /api/uploadposts/status?request_id=${plan.requestId}).`,
  };
}

async function pollStatus(plan, query, deps) {
  const { fetch, env, sleep, pollIntervalMs, timeoutMs, requestTimeoutMs } = deps;
  const url = `${apiBase(env)}/api/uploadposts/status?${new URLSearchParams(query)}`;
  const started = Date.now();
  let last = null;
  for (;;) {
    try {
      const { body } = await fetchJson(fetch, url, { headers: { Authorization: `Apikey ${env.UPLOAD_POST_API_KEY}` } }, requestTimeoutMs);
      if (body?.status && body.status !== 'not_found') last = body;
      if (last && DONE.has(last.status)) break;
    } catch {
      // transient or timed out: keep polling until the overall deadline
    }
    if (Date.now() - started >= timeoutMs) break;
    await sleep(pollIntervalMs);
  }
  return last;
}

/**
 * Publish (or preview) one variant. deps are injectable for tests:
 * { fetch, env, sleep, now, pollIntervalMs, timeoutMs, uploadTimeoutMs, requestTimeoutMs }.
 * timeoutMs bounds the whole status polling; uploadTimeoutMs and requestTimeoutMs bound each
 * upload and status request.
 */
export async function publishVariant(input, deps = {}) {
  const env = deps.env ?? process.env;
  const plan = planPublish(input, env, deps.now ?? Date.now());
  if (input.confirm !== true) {
    return {
      status: 'preview',
      plan,
      message: 'Nothing was published. Show this plan to the user and call again with confirm=true to publish.',
    };
  }
  if (!env.UPLOAD_POST_API_KEY) {
    throw new Error('Publishing is optional and disabled: set UPLOAD_POST_API_KEY (and UPLOAD_POST_USER) in the server/CLI env.');
  }
  if (!env.UPLOAD_POST_USER) throw new Error('Set UPLOAD_POST_USER to the Upload-Post profile name to publish with.');

  const options = {
    fetch: deps.fetch ?? globalThis.fetch,
    env,
    sleep: deps.sleep ?? ((ms) => new Promise((resolve) => setTimeout(resolve, ms))),
    pollIntervalMs: deps.pollIntervalMs ?? 5000,
    timeoutMs: deps.timeoutMs ?? 120000,
    uploadTimeoutMs: deps.uploadTimeoutMs ?? 300000,
    requestTimeoutMs: deps.requestTimeoutMs ?? 15000,
  };

  // Build the form first: a local file error here means nothing was sent, so it is a plain error.
  const form = await buildForm(plan);
  let response;
  let body = null;
  try {
    ({ response, body } = await fetchJson(
      options.fetch,
      `${apiBase(env)}/api/upload`,
      { method: 'POST', headers: { Authorization: `Apikey ${env.UPLOAD_POST_API_KEY}`, 'Idempotency-Key': plan.requestId }, body: form },
      options.uploadTimeoutMs,
    ));
  } catch {
    // Network error or timeout: the upload may have reached Upload-Post. Ask the status endpoint below.
    response = null;
    body = null;
  }

  if (response && REJECTED.has(response.status)) {
    return {
      status: 'rejected',
      httpStatus: response.status,
      requestId: plan.requestId,
      externalId: plan.variantId,
      message: body?.message ?? body?.error ?? `Upload-Post rejected the request (HTTP ${response.status}).`,
    };
  }
  if (response?.status === 429) {
    return {
      status: 'rate_limited',
      httpStatus: 429,
      requestId: plan.requestId,
      externalId: plan.variantId,
      message: body?.message ?? body?.error ?? 'Upload-Post plan limit reached (HTTP 429).',
      upgradeUrl: body?.upgrade_url ?? null,
    };
  }

  const accepted = Boolean(response?.ok && body);
  const requestId = body?.request_id ?? plan.requestId;
  if (accepted && body.job_id && plan.scheduledDate) {
    return {
      status: 'scheduled',
      requestId,
      jobId: body.job_id,
      externalId: plan.variantId,
      scheduledDate: plan.scheduledDate,
      message: `Scheduled. Track it with job_id ${body.job_id}.`,
    };
  }
  if (accepted && body.results && !Array.isArray(body.results)) {
    const results = Object.entries(body.results).map(([platform, item]) => ({
      platform,
      success: Boolean(item?.success),
      status: item?.skipped ? 'skipped' : item?.success ? 'completed' : 'failed',
      url: item?.url ?? null,
      error: item?.error ?? null,
    }));
    return { status: 'completed', requestId, externalId: plan.variantId, results };
  }

  // Accepted async, or outcome unknown (5xx / network error / unreadable 2xx): ask the status endpoint.
  const status = await pollStatus(plan, { request_id: requestId }, options);
  if (!status) {
    return unknownResult(
      plan,
      accepted ? 'Upload-Post accepted the request but has not reported progress yet.' : 'The upload outcome is unknown.',
    );
  }
  return {
    status: status.status,
    requestId,
    externalId: status.external_id ?? plan.variantId,
    results: summarize(status),
    ...(DONE.has(status.status)
      ? {}
      : { message: `Still ${status.status}. Do not publish again; check later with request_id ${requestId}.` }),
  };
}
