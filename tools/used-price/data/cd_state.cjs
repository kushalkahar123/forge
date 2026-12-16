// Usage: node cd_state.cjs <in.html> <out.json>  — pulls CarDekho's window.__INITIAL_STATE__ = JSON.parse('...')
const fs = require('fs');
const s = fs.readFileSync(process.argv[2], 'utf8');
const k = s.indexOf("window.__INITIAL_STATE__ = JSON.parse('");
if (k < 0) { console.error('no state'); process.exit(1); }
let i = k + "window.__INITIAL_STATE__ = JSON.parse('".length, j = i;
while (j < s.length) { if (s[j] === '\\') { j += 2; continue; } if (s[j] === "'") break; j++; }
const lit = s.slice(i, j);
const str = Function('"use strict";return \'' + lit + '\'')();
fs.writeFileSync(process.argv[3], JSON.stringify(JSON.parse(str)));
console.log('ok', str.length);
