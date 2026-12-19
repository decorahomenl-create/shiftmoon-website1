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
