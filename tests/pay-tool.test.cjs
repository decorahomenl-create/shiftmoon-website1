const assert = require('node:assert/strict');
const test = require('node:test');
const {estimate} = require('../assets/pay-tool.js');
test('unpaid time is excluded and premium applies only to entered eligible minutes', () => {
    assert.deepEqual(estimate('20', 450, 240, '25'), {base:15000,premium:2000,total:17000});
});
test('decimal comma and cent rounding', () => {
    assert.deepEqual(estimate('20,25', 432, 432, '12,5'), {base:14580,premium:1823,total:16403});
    assert.deepEqual(estimate('20.25', 432, 432, '12.5'), estimate('20,25',432,432,'12,5'));
});
test('200 percent total is a 100 percent additional premium', () => {
    assert.deepEqual(estimate('20', 480, 480, '100'), {base:16000,premium:16000,total:32000});
});
test('invalid input cannot yield an estimate', () => {
    for (const [rate,paid,eligible,pct] of [['20',400,401,'25'],['20',0,0,'0'],['20',480,0,'-1'],['2,000',480,0,'0'],['20',480,NaN,'25'],['20',1441,0,'0']])
        assert.equal(estimate(rate,paid,eligible,pct),null);
});
const {shiftTime, decimal} = require('../assets/pay-tool.js');
test('overnight shift and an unpaid break give the named 170 EUR example',()=>{
  const t=shiftTime('22:00','06:00','30');
  assert.deepEqual(t,{overnight:true,elapsed:480,paid:450});
  assert.equal(estimate('20',t.paid,240,'25').total,17000);
  assert.deepEqual(shiftTime('07:05','11:07',''),{overnight:false,elapsed:242,paid:242});
});
test('equal clocks, invalid clocks and invalid breaks never guess paid time',()=>{
  for(const [a,b,c,expected] of [['06:00','06:00','0','clock'],['24:00','06:00','0','clock'],['22:00','05:00','420','break'],['22:00','05:00','-10','break'],['22:00','05:00','10.5','break']])
    assert.equal(shiftTime(a,b,c).error,expected);
});
test('Arabic, Persian and full-width decimal inputs are accepted',()=>{
  assert.equal(decimal('٢٠٫٢٥',100),2025);
  assert.equal(decimal('۲۰٫۲۵',100),2025);
  assert.equal(decimal('２０．２５',100),2025);
  assert.equal(shiftTime('22:00','06:00','٣٠').paid,450);
  assert.equal(decimal('١٬٢٠٠',5000),null);
});
test('JPY/KRW-style whole currency units keep displayed lines additive',()=>{
  const r=estimate('18.25',90,25,'25',100);
  assert.equal(r.total%100,0);
  assert.equal(r.base%100,0);
  assert.equal(r.base+r.premium,r.total);
});
