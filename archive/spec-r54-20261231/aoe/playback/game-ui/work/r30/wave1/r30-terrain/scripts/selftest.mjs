// R30-TER selftest: checks the constants/formulas embedded in snap/app.js against engine evidence values.
import fs from 'node:fs';
const src = fs.readFileSync(new URL('../snap/app.js', import.meta.url), 'utf8');
const ok = (c, m) => { if (!c) { console.error('FAIL', m); process.exitCode = 1; } else console.log('ok  ', m); };

ok(/const zLift = 48 \* Math\.sqrt\(1\.5\);/.test(src), 'zLift = 48*sqrt(1.5) (CAM-15)');
ok(/sy -= zLift \* \(el \* 0\.8426971\) \* s;/.test(src), 'terrain lift = zLift * elevLevel * 0.8426971 * s');
ok(/const elev = \(ST\.map && ST\.map\.initial && ST\.map\.initial\.elevLevel\) \|\| null;/.test(src), 'elevation comes from replay map initial.elevLevel');
ok(/bundles\.sort\(\(a, b\) => \(a\.dl - b\.dl\) \|\|/.test(src), 'scheduler orders page bundles by engine drawLevel first');
ok(/minDl: d\.dl/.test(src) && /if \(d\.dl < it\.minDl\) it\.minDl = d\.dl;/.test(src), 'page bundle tracks minimum drawLevel');
ok(/get\('terrain'\) === 'world'/.test(src), 'world UV is opt-in only (default thumbnails, TER-U2)');

// numeric checks at 1920x1080 camera centre: one elevation level raises a cell by 48*sqrt(1.5)*0.8426971 px at s=1
const L = 48 * Math.sqrt(1.5) * 0.8426971;
ok(Math.abs(L - 49.5392) < 0.01, `one elevation level = ${L.toFixed(4)} px at s=1`);
// per-corner solver is NOT implemented: no shape kernel table in terrain draw loop
ok(!/shapeKernel|cornerHeight|shapeMask/.test(src), 'no unverified per-corner slope kernel was added');
