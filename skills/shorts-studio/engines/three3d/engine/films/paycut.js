// "Pay cut" - 15 s original deadpan office joke. Voice lines at 0.12-3.75 / 3.9-5.97 / 6.13-8.33 / 8.49-10.09, silent beat after.
export default async function film(ctx) {
  const { V, lerp, eio, clamp, face, place, idle, look, arm, Lw, FY, ZD, O, cast, SR, hips, yawTo, headC } = ctx;
  const ME = 2.1, BOSS = 6.2, CHZ = ZD - 0.55, MX = 4.15;
  O.children.filter(o => o.name === 'chairDesk' || o.name === 'modern_arm_chair_01').forEach(o => (o.visible = false));
  const hero = ctx.character({ jacket: '#3d5a9c', jacket2: '#2d4478', details: ['hoodie'], hat: 'cap', hatCol: '#e43a2a', capBack: true });
  const boss = cast.chief;
  const MZ = ZD + 0.9, mach = await ctx.put('kenney', 'kitchenCoffeeMachine', MX, MZ, 0, { k: 2.6 });
  // the machine gets the same deadpan drawn face as the people (a decal plane on its front)
  const fc = document.createElement('canvas'); fc.width = fc.height = 256; const g = fc.getContext('2d'); g.fillStyle = '#e9eef0'; g.fillRect(0, 0, 256, 256); g.strokeStyle = '#1a1210'; g.lineWidth = 10; g.lineCap = 'round';
  g.beginPath(); g.moveTo(40, 110); g.lineTo(100, 110); g.moveTo(156, 110); g.lineTo(216, 110); g.stroke(); g.beginPath(); g.moveTo(40, 92); g.lineTo(100, 100); g.moveTo(216, 92); g.lineTo(156, 100); g.stroke(); g.beginPath(); g.moveTo(88, 190); g.quadraticCurveTo(128, 170, 168, 190); g.stroke();
  const ft = new ctx.THREE.CanvasTexture(fc); ft.colorSpace = ctx.THREE.SRGBColorSpace;
  const decal = new ctx.THREE.Mesh(new ctx.THREE.PlaneGeometry(0.34, 0.34), new ctx.THREE.MeshBasicMaterial({ map: ft, toneMapped: false })); decal.visible = false; ctx.scene.add(decal);
  const type = (c, t) => { const a = 0.03 * Math.sin(t * 28), b = 0.03 * Math.sin(t * 31 + 1); arm(c, 'Left', Lw(c, 0.16, 0.97 + a, 0.52)); arm(c, 'Right', Lw(c, -0.16, 0.97 + b, 0.52)); };
  const stand = (c, x, ry, t) => { place(c, x, CHZ, ry, FY); idle(c, t); };
  const MC = V(4.575, 0.8, -22.535), MZ2 = MC.z;   // (re-measure with --eval after any machine change)   // machine centre measured with __dbg (its model origin is at a corner, so never trust the put() point)
  window.__dbg = () => { const THREE = ctx.THREE, bb = o => { const b = new THREE.Box3().setFromObject(o); return [b.min.toArray().map(v => +v.toFixed(2)), b.max.toArray().map(v => +v.toFixed(2))]; }; const r = {}; r.FY = FY; r.ZD = ZD; r.hero = hero.root.position.toArray(); const hc = headC(hero); r.heroHead = hc.toArray(); r.bossHead = headC(boss).toArray(); r.mach = mach && bb(mach); const d = O.children.filter(o => /desk/i.test(o.name) && !/chair/i.test(o.name)).slice(0, 6).map(o => [o.name, o.position.toArray(), bb(o)]); r.desks = d; return r; };
  return { dur: 15, frame(t) {
    ctx.begin('dim');
    [cast.thua, cast.ti, cast.hoodie, cast.vest, cast.polo, ...cast.extras].forEach(c => c && c.root && (c.root.visible = false));
    // hero: types, then raises a hand to volunteer (3.9-6), then slumps with relief/smug, finally hurt
    const up = eio(clamp((t - 4.0) / 0.5)) * (1 - eio(clamp((t - 6.0) / 0.5)));
    const tm = eio(clamp((t - 8.5) / 0.5)); stand(hero, ME, lerp(-0.25, yawTo(ME, CHZ, MC.x, MC.z), tm), t); if (t < 4.0) type(hero, t); else arm(hero, 'Right', Lw(hero, -0.25, 0.95 + 0.75 * up, 0.35));
    face(hero, t < 3.8 ? 'calm' : t < 6.1 ? 'smug' : t < 8.4 ? 'wide' : 'pale');
    // boss: stands behind his desk, turns his head to the hero then to the machine
    const bturn = eio(clamp((t - 6.1) / 0.4)); stand(boss, BOSS, yawTo(BOSS, CHZ, lerp(ME, MC.x, bturn), lerp(CHZ, CHZ, 0) + (t > 7.0 ? (MC.z - CHZ) * eio(clamp((t - 7.0) / 0.5)) : 0)), t);
    face(boss, t < 3.9 ? 'serious' : t < 6.1 ? 'listen' : t < 8.4 ? 'serioust' : 'serious');
    // machine: sways, sparks of a 'defiant' wobble when named
    if (mach) { mach.rotation.z = t > 6.9 && t < 8.3 ? 0.04 * Math.sin(t * 24) * (1 - (t - 6.9) / 1.4) : 0; mach.position.y = FY + (t > 7.0 && t < 7.2 ? 0.04 : 0); }
    decal.visible = true; decal.position.set(MC.x, MC.y + 0.12, MC.z + 0.22); decal.rotation.set(0, 0, mach ? mach.rotation.z : 0);
    // camera (heads sit ~2.2 m up: these characters are tall)
    let dofD = 0, dofA = 0; const HH = headC(hero), BH = headC(boss);
    if (t < 3.8) { const u = eio(t / 3.8); look(V(lerp(0.4, 1.9, u), lerp(2.2, 1.8, u), lerp(ZD + 6.4, ZD + 4.6, u)), V(lerp(2.4, ME + 0.1, u), 1.55, CHZ), lerp(44, 38, u)); dofD = lerp(6.8, 5.0, u); dofA = 0.006; }
    else if (t < 6.1) { const u = eio((t - 3.8) / 2.3); look(V(ME + 1.1 - u * 0.25, HH.y - 0.1, CHZ + 3.0 - u * 0.5), V(HH.x, HH.y - 0.35 + 0.25 * up, HH.z), 34); dofD = 3.0 - u * 0.4; dofA = 0.012; }
    else if (t < 8.4) { const u = eio((t - 6.1) / 2.3), w = eio(clamp((t - 6.95) / 0.55)); look(V(lerp(5.6, 5.2, u), 1.9, CHZ + 5.6), V(lerp(BH.x, MC.x, w), lerp(BH.y - 0.2, MC.y + 0.2, w), lerp(CHZ, MZ2, w)), lerp(38, 34, w)); dofD = lerp(5.7, 4.9, w); dofA = 0.008; }
    else { const u = eio(clamp((t - 8.4) / 6.6)), v = u * u * (3 - 2 * u); look(V(lerp(4.1, 3.9, v), lerp(1.9, 1.2, v), lerp(ZD + 6.6, MZ2 + 3.0, v)), V(lerp(4.1, MC.x, v), lerp(1.3, MC.y + 0.1, v), lerp(CHZ, MZ2, v)), lerp(66, 34, v)); dofD = lerp(7.5, 3.0, v); dofA = 0.006; }
    ctx.end(t, { dof: [dofD, dofA], sunAt: V(ME + 1, 1, ZD) });
  } };
}
