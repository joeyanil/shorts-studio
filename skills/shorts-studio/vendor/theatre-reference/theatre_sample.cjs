// theatre_sample.cjs: sample Theatre.js keyframe animation at exact times, headless (Node). Deterministic: value = f(t).
//   npm i @theatre/core@0.7.2        (Apache-2.0; tested in Node 22; project name must be 3-32 chars)
//   const { makeSheet } = require('./theatre_sample.cjs')
//   const s = makeSheet({ ball: { x: [[0,0],[1,10,'ease'],[2,0]], scale: [[0,1],[0.3,1.4],[0.6,1]] } }, 2, 30)
//   s.at(0.75)  ->  { ball: { x: 7.8.., scale: .. } }
// Keyframes are [timeSeconds, value, ease?]. ease: 'lin' (default) | 'ease' (smooth in/out) | 'in' | 'out' | [x1,y1,x2,y2] bezier handles for the segment.
// Output is plain numbers: feed them to the three3d film frame(t), an HTML scene, or ffmpeg expression tables.
// Studio (visual editor, AGPL) is NOT used here: it only designs the same state JSON; core replays it.
const { getProject, types } = require('@theatre/core');
const EASE = { lin: [0.5, 0.5, 0.5, 0.5], ease: [0.42, 0, 0.58, 1], in: [0.42, 0, 1, 1], out: [0, 0, 0.58, 1] };
let n = 0;
function makeSheet(spec, length = 2, fps = 30) {
  const tracksByObject = {}, ranges = {};
  for (const [obj, props] of Object.entries(spec)) {
    const trackData = {}, trackIdByPropPath = {};
    for (const [prop, kfs] of Object.entries(props)) {
      const id = `${obj}_${prop}`; trackIdByPropPath[JSON.stringify([prop])] = id;
      const vals = kfs.map((k) => k[1]); ranges[`${obj}.${prop}`] = [Math.min(...vals) - 1e3, Math.max(...vals) + 1e3];
      trackData[id] = { type: 'BasicKeyframedTrack', __debugName: id, keyframes: kfs.map((k, i) => {
        const prev = kfs[i - 1], segIn = prev ? (prev[2] ?? 'lin') : 'lin', segOut = k[2] ?? 'lin';
        const hin = Array.isArray(segIn) ? segIn : EASE[segIn], hout = Array.isArray(segOut) ? segOut : EASE[segOut];
        // Theatre stores per keyframe [leftX,leftY,rightX,rightY]; a segment is cubic-bezier(prev.right, cur.left) in 0..1 segment coordinates
        return { id: `${id}${i}`, position: k[0], value: k[1], type: 'bezier', connectedLeft: i > 0, connectedRight: i < kfs.length - 1,
          handles: [hin[2], hin[3], hout[0], hout[1]] };
      }) };
    }
    tracksByObject[obj] = { trackData, trackIdByPropPath };
  }
  const state = { sheetsById: { S: { staticOverrides: { byObject: {} }, sequence: { subUnitsPerUnit: fps, length, type: 'PositionalSequence', tracksByObject } } }, definitionVersion: '0.4.0', revisionHistory: [] };
  const proj = getProject('sample' + (++n) + '_proj', { state }), sheet = proj.sheet('S'), objs = {};
  for (const [obj, props] of Object.entries(spec)) {
    const cfg = {}; for (const p of Object.keys(props)) cfg[p] = types.number(0, { range: ranges[`${obj}.${p}`] });
    objs[obj] = sheet.object(obj, cfg);
  }
  const ready = proj.ready;
  return { ready, at(t) { sheet.sequence.position = t; const o = {}; for (const k in objs) o[k] = { ...objs[k].value }; return o; } };
}
module.exports = { makeSheet };
if (require.main === module) { // self-check: node theatre_sample.cjs
  const s = makeSheet({ ball: { x: [[0, 0, 'ease'], [1, 10, 'ease'], [2, 0]] } }, 2, 30);
  s.ready.then(() => { for (const t of [0, 0.25, 0.5, 0.75, 1, 1.5, 2]) console.log(t, s.at(t).ball.x.toFixed(3)); });
}
