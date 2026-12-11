// Smoke-test film: one deadpan guy at a desk, 4 s, camera pushes in. Proves the film layer works.
export default async function film(ctx) {
  const { V, lerp, eio, face, place, idle, look, FY, ZD } = ctx;
  const hero = ctx.character({ jacket: '#3d5a9c', jacket2: '#2d4478', details: ['hoodie'], hat: 'cap', hatCol: '#e43a2a', capBack: true });
  return { dur: 4, frame(t) {
    ctx.begin('dim');
    place(hero, 2.1, ZD - 0.55, 0.0, FY); idle(hero, t); face(hero, t < 2 ? 'calm' : 'wide');
    const u = eio(t / 4); look(V(lerp(3.2, 2.3, u), 1.55, ZD + lerp(3.2, 1.4, u)), V(2.1, 1.5, ZD - 0.55), lerp(45, 34, u));
    ctx.end(t, { dof: [lerp(3.4, 1.5, u), 0.01], sunAt: V(2.1, 1, ZD) }); } };
}
