'use strict';
// scenes.js - assembles Act 1..3, fixes each scene's start/end, and collects the SFX events (the single cue list the sound mix uses).
const N = require('./anim'), fs = require('fs'), path = require('path');
const S = [];
require('./scenes_a')(S);
if (fs.existsSync(path.join(__dirname, 'scenes_b.js'))) require('./scenes_b')(S);
const PRE = 0.12;                                            // picture cuts 0.12 s BEFORE the voice line so the viewer sees the new idea first
for (const s of S) s.from = s.at !== undefined ? s.at : N.LS(s.line) - PRE;
S.sort((a, b) => a.from - b.from);
S.forEach((s, i) => { s.to = i + 1 < S.length ? S[i + 1].from : N.TL.duration; s.i = i; });
const EVENTS = [];
for (const s of S) for (const e of s.events || []) EVENTS.push({ t: +e[0].toFixed(4), sfx: e[1], gain: e[2] === undefined ? -8 : e[2], scene: s.id });
for (const s of S) if (s.cut && s.cut !== 'hard') EVENTS.push({ t: +(s.from - (s.cut === 'tape' ? .13 : .1)).toFixed(4), sfx: s.cut === 'tape' ? 'tape' : 'whoosh', gain: -6, scene: s.id, transition: true });
EVENTS.sort((a, b) => a.t - b.t);
module.exports = { SCENES: S, EVENTS };
