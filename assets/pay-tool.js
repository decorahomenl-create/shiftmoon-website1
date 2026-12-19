(function () {
  'use strict';
  function decimal(raw, max) {
    if (!/^[0-9]+(?:[.,][0-9]{1,2})?$/.test(raw.trim())) return null;
    const value = Number(raw.trim().replace(',', '.'));
    return value <= max ? Math.round(value * 100) : null;
  }
  function estimate(rate, paid, premiumMinutes, percent) {
    const cents = decimal(rate, 100000), points = decimal(percent, 1000);
    if (cents === null || cents <= 0 || points === null ||
        !Number.isInteger(paid) || paid < 1 || paid > 1440 ||
        !Number.isInteger(premiumMinutes) || premiumMinutes < 0 || premiumMinutes > paid) return null;
    const base = Math.round(cents * paid / 60);
    const total = Math.round((cents * paid * 10000 + cents * premiumMinutes * points) / 600000);
    return {base, premium: total - base, total};
  }
  if (typeof module !== 'undefined') module.exports = {estimate};
  if (typeof document === 'undefined') return;
  const form = document.querySelector('#shift-pay-tool');
  if (!form) return;
  form.querySelector("button[type=submit]").disabled = false;
  const el = (name) => form.elements.namedItem(name);
  const number = (name) => {
    const s = el(name).value.trim();
    return /^[0-9]+$/.test(s) ? Number(s) : NaN;
  };
  const error = document.querySelector('#pay-error');
  const results = document.querySelector('#pay-results');
  function clear() { results.hidden = true; error.hidden = true; }
  form.addEventListener('input', clear);
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    clear();
    const res = estimate(el('rate').value, number('paid'), number('premiumMinutes'), el('percent').value);
    if (!res) { error.hidden = false; error.focus(); return; }
    const format = new Intl.NumberFormat(document.documentElement.lang, {style: 'currency', currency: el('currency').value});
    for (const [k,v] of Object.entries(res)) document.querySelector('#pay-' + k).textContent = format.format(v / 100);
    results.hidden = false;
    results.focus();
  });
}());
