(function () {
  'use strict';
  function digits(raw) {
    return String(raw).trim().replace(/[\u0660-\u0669\u06f0-\u06f9\uff10-\uff19]/g, c =>
      String(c.charCodeAt(0) - (c < '\u06f0' ? 0x660 : c < '\uff10' ? 0x6f0 : 0xff10)))
      .replace(/[\u066b\uff0e\uff0c]/g, '.');
  }
  function decimal(raw, max) {
    const s = digits(raw);
    if (!/^[0-9]+(?:[.,][0-9]{1,2})?$/.test(s)) return null;
    const value = Number(s.replace(',', '.'));
    return value <= max ? Math.round(value * 100) : null;
  }
  function minutes(raw) {
    const s = digits(raw);
    return /^[0-9]+$/.test(s) ? Number(s) : NaN;
  }
  function clock(raw) {
    if (!/^\d{2}:\d{2}$/.test(raw)) return NaN;
    const [h,m] = raw.split(':').map(Number);
    return h < 24 && m < 60 ? h * 60 + m : NaN;
  }
  function estimate(rate, paid, premiumMinutes, percent, increment = 1) {
    const cents = decimal(rate, 100000), points = decimal(percent, 1000);
    if (![1,100].includes(increment) || cents === null || cents <= 0 || points === null ||
        !Number.isInteger(paid) || paid < 1 || paid > 1440 ||
        !Number.isInteger(premiumMinutes) || premiumMinutes < 0 || premiumMinutes > paid) return null;
    const base = Math.round(cents * paid / (60 * increment)) * increment;
    const total = Math.round((cents * paid * 10000 + cents * premiumMinutes * points) / (600000 * increment)) * increment;
    return {base, premium: total - base, total};
  }
  function shiftTime(start, end, unpaid) {
    const a=clock(start), b=clock(end);
    if (!Number.isFinite(a) || !Number.isFinite(b) || a === b) return {error:'clock'};
    const overnight=b<a, elapsed=b-a+(overnight?1440:0);
    const breakMinutes = String(unpaid).trim() === '' ? 0 : minutes(unpaid);
    if (!Number.isInteger(breakMinutes) || breakMinutes < 0 || breakMinutes >= elapsed) return {error:'break'};
    return {overnight, elapsed, paid:elapsed-breakMinutes};
  }
  if (typeof module !== 'undefined') module.exports = {estimate, shiftTime, decimal};
  if (typeof document === 'undefined') return;
  const form=document.querySelector('#shift-pay-tool');
  if (!form) return;
  const el=id=>document.getElementById(id);
  const fields=['rate','start','end','break','percent','premiumMinutes','currency'];
  const error=el('pay-error'), result=el('pay-results'), empty=el('pay-empty');
  const locale=document.documentElement.lang;
  const numeric = new Intl.NumberFormat(locale);
  const timeLabel = v => {
    const fmt = new Intl.NumberFormat(locale,{style:'unit',unit:'minute',unitDisplay:'short'});
    const h = Math.floor(v/60), m = v%60;
    if (!h) return fmt.format(m);
    const hours = new Intl.NumberFormat(locale,{style:'unit',unit:'hour',unitDisplay:'short'}).format(h);
    return m ? hours + ' ' + fmt.format(m) : hours;
  };
  function clear() {
    error.hidden=true; result.hidden=true; empty.hidden=false;
    fields.forEach(id=>el(id).removeAttribute('aria-invalid'));
  }
  function fail(ids, report) {
    if (!report) return;
    ids.forEach(id=>el(id).setAttribute('aria-invalid','true'));
    const target=el(ids[0]);
    error.querySelector('a').href='#'+target.id;
    error.hidden=false; error.focus();
  }
  function refresh(report=false) {
    const t=shiftTime(el('start').value,el('end').value,el('break').value);
    const points=decimal(el('percent').value||'0',1000);
    const emptyMinutes=!el('premiumMinutes').value.trim();
    const eligible=points===0?0:emptyMinutes?t.paid:minutes(el('premiumMinutes').value);
    el('overnight').hidden = !(Number.isFinite(clock(el('start').value)) && clock(el('end').value)<clock(el('start').value));
    if (t.error==='clock') return fail(['start','end'],report);
    if(t.error==='break') return fail(['break'],report);
    if(decimal(el('rate').value,100000)===null || decimal(el('rate').value,100000)<=0) return fail(['rate'],report);
    if(points===null) return fail(['percent'],report);
    if(!Number.isInteger(eligible)||eligible<0||eligible>t.paid) return fail(['premiumMinutes'],report);
    const fmt = new Intl.NumberFormat(locale,{style:'currency',currency:el('currency').value});
    const increment=fmt.resolvedOptions().maximumFractionDigits===0?100:1;
    const value=estimate(el('rate').value,t.paid,eligible,el('percent').value||'0',increment);
    for(const [k,v] of Object.entries(value)) el('pay-'+k).textContent=fmt.format(v/100);
    el('pay-paid').textContent=timeLabel(t.paid);
    el('pay-eligible').textContent=timeLabel(eligible);
    el('pay-eligible-row').hidden=eligible===0;
    el('premiumMinutes').placeholder=numeric.format(t.paid).replace(/[\s\u00a0\u202f,.\u066c]/g,'');
    empty.hidden=true; result.hidden=false;
    if(report) result.focus();
  }
  form.querySelector('button[type=submit]').disabled=false;
  el('pay-example').disabled=false;
  let live=false;
  form.addEventListener('input',()=>{clear(); if(live) refresh(); else el('overnight').hidden=!(Number.isFinite(clock(el('start').value)) && clock(el('end').value)<clock(el('start').value));});
  form.addEventListener('submit',e=>{e.preventDefault();clear();live=true;refresh(true);});
  el('pay-example').addEventListener('click',()=>{
    for(const [id,value] of Object.entries({start:'22:00',end:'06:00',break:'30',rate:'20',percent:'25',premiumMinutes:'240',currency:'EUR'})) el(id).value=value;
    clear();live=true;refresh(true);
  });
  error.querySelector('a').addEventListener('click',e=>{e.preventDefault(); document.querySelector(e.currentTarget.getAttribute('href')).focus();});
}());
