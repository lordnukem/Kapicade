// Builds a busy, finished-looking Skyrise tower for the promo capture and prints its save as JSON.
// Unlocks and the height cap are lifted for the picture only (in this process, not in the game).
//   node tools/skyrise-tower.mjs /path/to/skyrise > tower.json
const root = process.argv[2];
const C = await import(root + '/src/constants.js');
for (const k of Object.keys(C.UNLOCK_AT)) C.UNLOCK_AT[k] = 0;
for (let i = 0; i < C.FLOORS_AT_STARS.length; i++) C.FLOORS_AT_STARS[i] = 60;
const { SIM, newGame, place, dig, stepTick, serialize } = await import(root + '/src/sim.js');
SIM.events = false;
const s = newGame(); s.cash = 5e6;
const lob = s.structures.filter(x => x.type === 'lobby').map(x => x.col);
const a = Math.min(...lob), b = Math.max(...lob), bad = [];
const P = (t, c, f) => { const r = place(s, t, c, f); if (r && r.ok === false) bad.push(`${t}@${c},${f}: ${r.reason}`); };
// One floor: [left 4 cols] lift [middle 8 cols] lift [right 4 cols], units given as [type, width].
const row = (f, left, mid, right) => {
  let c = a - 5; for (const [t, w] of left) { P(t, c, f); c += w; }
  c = a; for (const [t, w] of mid) { P(t, c, f); c += w; }
  c = b + 2; for (const [t, w] of right) { P(t, c, f); c += w; }
};
const TOP = 16;
for (let f = 1; f <= TOP; f++) { P('elevator', a - 1, f); P('elevator', b + 1, f); }
dig(s, 0); P('parking', a, 0); P('parking', a + 4, 0);
row(1, [['shop', 2], ['shop', 2]], [], [['arcade', 2], ['shop', 2]]);
row(2, [['shop', 2], ['arcade', 2]], [['food', 3], ['shop', 2], ['food', 3]], [['shop', 2], ['shop', 2]]);
row(3, [['cinema', 4]], [['cinema', 4], ['hall', 4]], [['cinema', 4]]);
for (let f = 4; f <= 9; f++) row(f, [['flat', 2], ['flat', 2]], [['office', 3], ['office', 3], ['flat', 2]], [['flat', 2], ['flat', 2]]);
row(10, [['security', 2], ['clinic', 2]], [['plant', 3], ['housekeeping', 2], ['food', 3]], [['clinic', 2], ['security', 2]]);
for (let f = 11; f <= TOP; f++) row(f, [['hotel', 2], ['hotel', 2]], [['hotel', 2], ['hotel', 2], ['hotel', 2], ['hotel', 2]], [['hotel', 2], ['hotel', 2]]);
for (let h = 0; h < 110; h++) stepTick(s, Math.random);
while (s.tick % 24 !== 10) stepTick(s, Math.random);   // stop at 10:00, so the picture is in daylight
SIM.events = true;
if (bad.length) console.error(bad.join('\n'));
console.error(`structures ${s.structures.length}, population ${s.population}, rating ${s.rating}`);
console.log(JSON.stringify(serialize(s)));
