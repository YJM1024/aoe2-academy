// Self-test for cand/sprites-r44-ref.mjs: checks every record against hand values
// derived from SpritesSLD_ps IL (168-182 tint, 188-220 damage) and the static
// float4 table bytes at VA 0x104d2fab8.
import { SPRITE_TINT_COLORS, spriteTintWeight, applySpriteTint, damageWeight, applySpriteDamage } from '../cand/sprites-r44-ref.mjs';
let fail = 0; const ok = (name, cond) => { if (!cond) { fail++; console.log('FAIL', name); } else console.log('ok  ', name); };
const near = (a, b, e = 1e-6) => Math.abs(a - b) <= e;

ok('table.length=8', SPRITE_TINT_COLORS.length === 8);
ok('idx0 [0,0,0,0]', JSON.stringify(SPRITE_TINT_COLORS[0]) === '[0,0,0,0]');
ok('idx1 [1,0,0,0.75]', near(SPRITE_TINT_COLORS[1][3], 0.75) && SPRITE_TINT_COLORS[1][0] === 1);
ok('idx5 rgb 1,1,0.2 a .45', near(SPRITE_TINT_COLORS[5][2], 0.2) && near(SPRITE_TINT_COLORS[5][3], 0.45));
ok('idx7 .3/.3/.3/.7', near(SPRITE_TINT_COLORS[7][0], 0.3) && near(SPRITE_TINT_COLORS[7][3], 0.7));

ok('tint idx0 off', spriteTintWeight(0, 12345) === 0);
ok('tint idx-1 off', spriteTintWeight(-1, 12345) === 0);
// idx 3 fixed k = a = 0.3 regardless of time
ok('tint idx3 fixed .3', spriteTintWeight(3, 0) === 0.3 && spriteTintWeight(3, 987654) === 0.3);
ok('tint idx4 fixed .15', spriteTintWeight(4, 500) === 0.15);
// pulsing idx1 at t where sin=1: (1+0.9)*0.27+0.4 = 0.913 ; *0.75 = 0.68475
const t1 = Math.PI / 2 / 0.0025;
ok('tint idx1 sin=1', near(spriteTintWeight(1, t1), 0.913 * 0.75, 1e-6));
// sin=-1: (-1+0.9)*0.27+0.4 = 0.373 ; *0.75 = 0.27975
const t2 = -Math.PI / 2 / 0.0025;
ok('tint idx1 sin=-1', near(spriteTintWeight(1, t2), 0.373 * 0.75, 1e-6));
// idx2 a=0.5 at sin=1 -> 0.4565
ok('tint idx2 sin=1', near(spriteTintWeight(2, t1), 0.913 * 0.5, 1e-6));
// apply: rgb=[1,1,1], idx3 k=.3 -> [1,1,1]*.7 + white*.3 = 1
const c3 = applySpriteTint([1, 1, 1], 3, 0); ok('tint apply white unchanged', near(c3[0], 1) && near(c3[1], 1));
const c1 = applySpriteTint([1, 1, 1], 1, t1); ok('tint apply red at k=.68475', near(c1[0], 1) && near(c1[1], 1 - 0.68475) && near(c1[2], 1 - 0.68475));

ok('damage d=0 -> 0', damageWeight(0, [1, 1, 1]) === 0);
// d=.5: R*sat(1)=1 + G*sat(.5)=.5 + B*sat(0)=0 -> 1.5, clamped to .65
ok('damage d=.5 [1,1,1] clamp', near(damageWeight(0.5, [1, 1, 1]), 0.65));
ok('damage clamp .65', near(damageWeight(1, [1, 1, 1]), 0.65));
// d=.2: R*sat(.4)=.4R, G*sat(2*(−.05))=0, B*0
ok('damage d=.2', near(damageWeight(0.2, [1, 0.5, 0.3]), 0.4));
// d=.35: R*sat(.7)=.7, G*sat(.2)=.2*.5=.1, B 0 -> .8 clamp .65
ok('damage d=.35 clamp', near(damageWeight(0.35, [1, 0.5, 0.3]), 0.65));
// d=.4: R sat(.8)=.8 G sat(.3)=.3*.5=.15 B sat(-.2->0) => .95 clamp .65
ok('damage d=.4', near(damageWeight(0.4, [1, 0.5, 0.3]), 0.65));
// d=.1: R sat(.2)=.2 *1 = .2
ok('damage d=.1', near(damageWeight(0.1, [1, 0.5, 0.3]), 0.2));
// apply damage
const d1 = applySpriteDamage([1, 1, 1], 0.1, [1, 0.5, 0.3]); ok('damage apply', near(d1[0], 0.8));
console.log(fail === 0 ? 'ALL PASS' : 'FAILURES: ' + fail);
process.exit(fail === 0 ? 0 : 1);
