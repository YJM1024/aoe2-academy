import { compare } from './compare_png.mjs';
const [a,b]=process.argv.slice(2); const c=compare(a,b,true); console.log(JSON.stringify({identical:c.identical,ssimGray:c.ssimGray,diffPixels:c.diffPixels,diffPct:c.diffPct}));
