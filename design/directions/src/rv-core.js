// Right Variant logic, shared by the three direction prototypes. Same rules as tools/right-variant.
const RV = (D) => {
  const TR = D.trims, FEAT = D.features, V = D.variants;
  const FI = Object.fromEntries(FEAT.map(f => [f.id, f]));
  const GEAR = {MT: 'manual', iVT: 'CVT automatic', DCT: '7-speed DCT automatic', AT: 'automatic'};
  const GEAR_SHORT = {MT: 'Manual', iVT: 'CVT', DCT: 'DCT', AT: 'Automatic'};
  const ENG = {petrol: '1.5 petrol', turbo: '1.5 turbo petrol', diesel: '1.5 diesel'};
  const MAXB = 21;
  const EXAMPLE = {fuel: 'petrol', gear: 'auto', budget: 16, must: ['sunroof', 'rearcam', 'autoac', 'cruise']};
  const lakhShort = n => (Math.round(n / 1e3) / 100).toFixed(2);
  const lakh = n => '₹' + lakhShort(n) + ' lakh';
  const lc = s => /^[A-Z][A-Z0-9]|^Bose\b/.test(s) ? s : s.charAt(0).toLowerCase() + s.slice(1);
  const andList = a => a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1];
  const vname = v => v.name.replace(/ \(O\)/g, '(O)');
  const fuelOf = v => v.engine === 'diesel' ? 'diesel' : 'petrol';
  const isAuto = v => v.gear !== 'MT';
  const plain = v => !v.dt && !v.edition;
  const powertrain = v => ENG[v.engine] + ', ' + GEAR[v.gear];
  const PT = {'petrol MT': 'petrol manual', 'petrol iVT': 'petrol CVT', 'turbo DCT': 'turbo petrol DCT', 'diesel MT': 'diesel manual', 'diesel AT': 'diesel automatic'};
  const pt = v => PT[v.engine + ' ' + v.gear] || powertrain(v);
  const money = n => Math.abs(n) < 1e5 ? '₹' + Math.round(Math.abs(n)).toLocaleString('en-IN') : lakh(Math.abs(n));
  const noteOf = (id, v) => { const f = FI[id]; const n = f && f.note && f.note[TR.indexOf(v.trim)]; return n ? f.label + ' (' + n + ')' : (f ? f.label : id); };
  function has(v, id) {
    if (id === 'dualtone') return v.dt ? 1 : 0;
    if (id === 'rse') return v.edition === 'Lounge' ? 1 : 0;
    const f = FI[id];
    if (!f || !f.by[TR.indexOf(v.trim)]) return 0;
    if (f.cond) {
      if ((f.cond[v.trim] || []).includes(v.gear)) return 1;
      if (f.unsure && (f.unsure[v.trim] || []).includes(v.gear)) return 2;
      return 0;
    }
    return 1;
  }
  const meets = (v, must) => must.every(id => has(v, id) === 1);
  const missing = (v, must) => must.filter(id => has(v, id) !== 1);
  const byPrice = (a, b) => a.price - b.price || (plain(b) - plain(a)) || (b.kmpl - a.kmpl);
  const cheapest = list => list.slice().sort(byPrice)[0];
  const label = id => FI[id].label;
  const gains = (a, b) => FEAT.filter(f => has(b, f.id) === 1 && has(a, f.id) !== 1)
    .sort((x, y) => (y.popular ? 1 : 0) - (x.popular ? 1 : 0)).map(f => f.label);
  const list = (arr, n = 6) => arr.length <= n ? arr.join(', ') : arr.slice(0, n).join(', ') + ' and ' + (arr.length - n) + ' more';
  const pool = st => V.filter(v => (st.fuel === 'any' || fuelOf(v) === st.fuel) && (st.gear === 'any' || (st.gear === 'auto') === isAuto(v)));
  function solve(st) {
    const P = pool(st), must = st.must;
    const budget = st.budget >= MAXB ? Infinity : st.budget * 1e5;
    const fits = P.filter(v => meets(v, must));
    const pick = cheapest(fits.filter(v => v.price <= budget));
    const r = {P, fits, pick, must, budget};
    if (!pick) {
      r.over = cheapest(fits);
      const within = P.filter(v => v.price <= budget);
      r.near = within.slice().sort((a, b) => missing(a, must).length - missing(b, must).length || TR.indexOf(b.trim) - TR.indexOf(a.trim) || byPrice(a, b))[0];
      if (!fits.length) r.elsewhere = cheapest(V.filter(v => meets(v, must)));
      r.unsureFits = P.filter(v => must.every(id => has(v, id) > 0) && v.price <= budget);
      return r;
    }
    const same = V.filter(v => v.engine === pick.engine && v.gear === pick.gear && plain(v));
    const ti = TR.indexOf(pick.trim);
    r.up = same.filter(v => TR.indexOf(v.trim) > ti).sort((a, b) => TR.indexOf(a.trim) - TR.indexOf(b.trim) || byPrice(a, b))[0];
    r.top = same.slice().sort((a, b) => b.price - a.price)[0];
    const alt = cheapest(V.filter(v => meets(v, must) && v.price <= budget));
    if (alt && alt.price < pick.price && (alt.engine !== pick.engine || alt.gear !== pick.gear)) r.alt = alt;
    r.editions = V.filter(v => v.trim === pick.trim && v.engine === pick.engine && v.gear === pick.gear && v.edition && !v.dt);
    return r;
  }
  const poolName = st => [st.fuel === 'any' ? '' : st.fuel, st.gear === 'any' ? '' : st.gear === 'auto' ? 'automatic' : 'manual'].filter(Boolean).join(' ') || 'single';
  const budgetText = b => b >= MAXB ? 'No limit' : 'Up to ₹' + (Number.isInteger(b) ? b : b.toFixed(2).replace(/0$/, '')) + ' lakh';
  function summary(r) {
    const v = r.pick;
    const parts = [`Creta variant pick: ${vname(v)} (${powertrain(v)}) at ${lakh(v.price)} ex-showroom Delhi, Dec 2026.`];
    if (r.must.length) parts.push('Has: ' + r.must.map(label).join(', ') + '.');
    if (r.up) parts.push(`Next step up: ${vname(r.up)} at ${lakh(r.up.price)}.`);
    parts.push('Confirm features and price with the dealer.');
    return parts.join(' ');
  }
  function trims() {
    return TR.map((t, i) => {
      const vs = V.filter(v => v.trim === t);
      const lo = Math.min(...vs.map(v => v.price)), hi = Math.max(...vs.map(v => v.price));
      const pts = [...new Set(vs.map(pt))];
      const cq = f => { const g = (f.cond && f.cond[t]) || []; return !f.cond || g.includes('MT') ? '' : g.length === 1 && g[0] === 'iVT' ? ' (CVT only)' : ' (automatics only)'; };
      const add = i ? FEAT.filter(f => f.by[i] && !f.by[i - 1]).map(f => lc(f.label) + cq(f)) : [];
      const chg = [];
      if (i) FEAT.forEach(f => { const a = f.note && f.note[i - 1], b = f.note && f.note[i]; if (f.by[i] && f.by[i - 1] && b && b !== a && f.id !== 'touch') chg.push(lc(f.label) + ' (' + b + ')'); });
      const txt = i ? 'Adds ' + andList(add) + '.' + (chg.length ? ' Changes: ' + andList(chg) + '.' : '') : 'The base trim: halogen projector headlamps and 16-inch steel wheels, plus everything standard.';
      return {trim: t, lo, hi, pts, add, txt};
    });
  }
  return {D, TR, FEAT, V, FI, GEAR, GEAR_SHORT, ENG, MAXB, EXAMPLE, lakhShort, lakh, lc, andList, vname, fuelOf, isAuto, plain, powertrain, pt, money, noteOf, has, meets, missing, byPrice, cheapest, label, gains, list, pool, solve, poolName, budgetText, summary, trims};
};
