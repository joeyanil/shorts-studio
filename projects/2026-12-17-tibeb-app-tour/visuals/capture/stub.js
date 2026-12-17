// LOCAL TESTS ONLY (AI_STUB=1 in .dev.vars). A tiny rule-based writer so the whole flow can be tested without an AI key.
// It builds fill-in-the-word questions from sentences of the lesson. It is not used in production.
const between = (s, a, b) => { const i = s.indexOf(a); if (i < 0) return ''; const j = s.indexOf(b, i + a.length); return s.slice(i + a.length, j < 0 ? undefined : j).trim(); };
const sentences = t => (t.replace(/\n+/g, ' ').match(/[^.!?]+[.!?]/g) || []).map(x => x.trim()).filter(x => x.split(' ').length >= 8);

export async function stub({ user }) {
  const task = /^TASK:(\w+)/.exec(user)[1], text = between(user, '"""\n', '\n"""');
  if (task === 'concepts') return JSON.stringify({ title: 'Cell Division', concepts: ['Mitosis','Stages of Mitosis','Meiosis','Why It Matters'].map(n => ({ name: n, summary: n })) });
  if (task === 'note_section') { const name = (/section \d+ of \d+: "([^"]+)"/.exec(user) || [0, 'Mitosis'])[1]; return JSON.stringify({ heading: name, blocks: [ { t: 'p', text: 'Cells divide to make new cells. This is how living things grow and repair injuries.' }, { t: 'list', items: ['Mitosis makes two identical cells.','Meiosis makes the egg and the sperm.','Chromosomes are copied before mitosis.'] }, { t: 'tip', text: 'Say the four stages of mitosis aloud, in order.' } ] }); }
  if (false) {
    const heads = text.split('\n').map(x => x.trim()).filter((x, i, a) => x && x.split(' ').length <= 6 && !/[.!?:]$/.test(x) && a[i + 1]);
    return JSON.stringify({ title: heads[0] || 'Lesson', concepts: (heads.length ? heads : ['Main ideas']).slice(0, 6).map(n => ({ name: n, summary: n })) });
  }
  if (task === 'write') { const used=[...user.matchAll(/\* (.+)/g)].map(m=>m[1]); const n=+(/Write (\d+) multiple/.exec(user)||[0,6])[1]; return JSON.stringify({questions:[{"concept": "Mitosis", "text": "How many identical cells does mitosis make from one cell?", "options": ["Four", "Two", "Eight", "One"], "answer": 1, "quote": "Mitosis is the kind of cell division that makes two identical cells from one cell.", "why": "Mitosis is the kind of cell division that makes two identical cells from one cell."}, {"concept": "Mitosis", "text": "What happens to the chromosomes before the cell divides?", "options": ["They are copied", "They are removed", "They are halved", "They disappear"], "answer": 0, "quote": "The chromosomes are copied before the cell divides, so each new cell has the same number of chromosomes as the first one.", "why": "The chromosomes are copied before the cell divides, so each new cell has the same number of chromosomes as the first one."}, {"concept": "Stages", "text": "Which stage of mitosis comes first?", "options": ["Metaphase", "Anaphase", "Prophase", "Telophase"], "answer": 2, "quote": "The stages of mitosis are prophase, metaphase, anaphase and telophase, in that order.", "why": "The stages of mitosis are prophase, metaphase, anaphase and telophase, in that order."}, {"concept": "Meiosis", "text": "Which cells does meiosis make?", "options": ["Skin cells", "Blood cells", "Muscle cells", "Sex cells"], "answer": 3, "quote": "Meiosis is the kind of cell division that makes the sex cells, which are the egg and the sperm.", "why": "Meiosis is the kind of cell division that makes the sex cells, which are the egg and the sperm."}, {"concept": "Meiosis", "text": "How many chromosomes does a sex cell have?", "options": ["Double a body cell", "Half of a body cell", "Same as a body cell", "None at all"], "answer": 1, "quote": "Each sex cell has half the number of chromosomes of a body cell.", "why": "Each sex cell has half the number of chromosomes of a body cell."}, {"concept": "Why it matters", "text": "Why could a wound never heal without mitosis?", "options": ["No new skin cells", "No new egg cells", "No chromosomes copied", "No sperm cells"], "answer": 0, "quote": "Without mitosis a wound could never heal, because the body would not be able to make new skin cells to replace the damaged ones.", "why": "Without mitosis a wound could never heal, because the body would not be able to make new skin cells to replace the damaged ones."}].filter(q=>!used.includes(q.text)).slice(0,n)}); }
  if (task === 'rewrite') {
    const n = task === 'rewrite' ? 1 : +(/Write (\d+) multiple/.exec(user) || [0, 2])[1], used = [...user.matchAll(/\* (.+)/g)].map(m => m[1]);
    const ss = sentences(text), words = [...new Set(text.match(/[A-Za-z]{6,}/g) || [])], out = [];
    for (const s of ss) {
      if (out.length >= n) break;
      const w = (s.match(/[A-Za-z]{6,}/g) || [])[0]; if (!w) continue;
      const q = 'Fill in the missing word: ' + s.replace(w, '_____');
      if (used.includes(q) || out.some(o => o.text === q)) continue;
      const wrong = words.filter(x => x.toLowerCase() !== w.toLowerCase()).slice(out.length * 3, out.length * 3 + 3); if (wrong.length < 3) continue;
      const at = out.length % 4, options = wrong.slice(); options.splice(at, 0, w);
      out.push({ concept: (/"([^"]+)"/.exec(user) || [])[1] || '', text: q, options, answer: at, quote: s, why: 'The lesson says: ' + s });
    }
    return JSON.stringify(task === 'rewrite' ? { question: out[0] } : { questions: out });
  }
  if (task === 'twins') {
    const qs = JSON.parse(user.split('\n').find(l => l.startsWith('[{'))), words = [...new Set(text.match(/[A-Za-z]{6,}/g) || [])];
    return JSON.stringify({ twins: qs.map(q => { const w = q.options.indexOf(q.right) >= 0 ? q.right : q.options[0], wrong = words.filter(x => !q.options.includes(x) && x.toLowerCase() !== w.toLowerCase()).slice(0, 3);
      return { i: q.i, concept: q.concept, text: 'Which word belongs here? ' + q.text.replace(/^Fill in the missing word: /, ''), options: [w, ...wrong], answer: 0, quote: q.quote, why: 'The lesson says: ' + q.quote }; }) });
  }
  if (task === 'extras') {
    const qs = JSON.parse(user.split('\n').find(l => l.startsWith('[{'))), ss = sentences(text), words = [...new Set(text.match(/[A-Za-z]{6,}/g) || [])], quotes = new Set(qs.map(q => q.quote));
    const pool = ss.filter(x => !quotes.has(x)), out = [];
    qs.forEach((q, k) => {
      const s2 = pool[k % Math.max(1, pool.length)] || ss[(k + 1) % Math.max(1, ss.length)]; if (!s2) return;
      const w = (s2.match(/[A-Za-z]{6,}/g) || [])[0]; if (!w) return;
      const wrong = words.filter(x => x.toLowerCase() !== w.toLowerCase() && !q.options.includes(x)).slice(k * 3 + 5, k * 3 + 8); if (wrong.length < 3) return;
      out.push({ i: q.i, concept: q.concept, text: 'Complete this idea from the lesson: ' + s2.replace(w, '_____'), options: [wrong[0], wrong[1], w, wrong[2]], answer: 2, quote: s2, why: 'The word that fits is ' + w + '.' });
    });
    return JSON.stringify({ extras: out });
  }
  if (task === 'note_section') {
    const name = (/section \d+ of \d+: "([^"]+)"/.exec(user) || [0, 'Main ideas'])[1], ss = sentences(text), words = [...new Set(text.match(/[A-Za-z]{7,}/g) || [])];
    return JSON.stringify({ heading: name, blocks: [
      { t: 'p', text: 'This section explains ' + name + ' in simple words so that you can answer questions about it.' },
      { t: 'list', items: ss.slice(0, 4) },
      { t: 'terms', items: words.slice(0, 3).map(w => ({ term: w, meaning: 'An important word in this lesson that you should be able to explain.' })) },
      { t: 'tip', text: 'Read each point twice, then say it again in your own words without looking.' }] });
  }
  if (task === 'note_overview') {
    const ss = sentences(user);
    return JSON.stringify({ intro: 'This lesson covers the main ideas listed below. Read each section, then practise.', keyPoints: ['Read every section slowly.', 'Learn the words in the word list.', 'Say each key idea in your own words.', 'Practise until you answer without help.'], glossary: [] });
  }
  if (task === 'hints') {
    const qs = JSON.parse(user.split('\n').find(l => l.startsWith('[{')));
    return JSON.stringify({ hints: qs.map(q => ({ i: q.i, hints: q.options.map((o, k) => (k === q.right ? null : '“' + o + '” does not fit the sentence in the lesson.')) })) });
  }
  if (task === 'chat') {
    const m = /The teacher writes: "(.*)"/.exec(user)[1].toLowerCase(), r = /remove (?:question )?(\d+)/.exec(m), a = /add (\d+)/.exec(m);
    if (r) return JSON.stringify({ reply: 'I will remove question ' + r[1] + '.', actions: [{ type: 'remove_question', n: +r[1] }] });
    if (a) return JSON.stringify({ reply: 'I will add ' + a[1] + ' questions.', actions: [{ type: 'add_questions', count: +a[1] }] });
    return JSON.stringify({ reply: 'I can remove, add or rewrite questions. Tell me which.', actions: [] });
  }
  if (task === 'analyze') {
    const f = JSON.parse(user.split('\n').find(l => l.startsWith('{')));
    const ls = f.lessons || [], top = ls.slice().sort((a, b) => b.wrongAnswers - a.wrongAnswers)[0];
    return JSON.stringify({ overall: 'The class is doing well.', summary: top ? top.lesson + ' has the most wrong answers.' : 'Students are answering most questions right.', lessons: ls.map(l => ({ lesson: l.lesson, overall: 'This lesson needs a look.', note: 'Some students are getting answers wrong in this lesson.' })) });
  }
  throw new Error('unknown task');
}
