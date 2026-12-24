"use strict";

const assert = require("node:assert/strict");
const test = require("node:test");
global.window = {};
require("../assets/numbers.js");
const parse = window.courseNumber;

test("inclusive decimal endpoints, exact counts and very small tolerances", () => {
    const near = window.courseNear;
    for (const [target, tolerance, lo, hi] of [
        [1, .005, .995, 1.005], [.5, .0005, .4995, .5005],
        [-2, 1e-9, -2.000000001, -1.999999999], [1e-24, 1e-27, 9.99e-25, 1.001e-24]
    ]) {
        assert.ok(near(lo, target, tolerance) && near(hi, target, tolerance));
        assert.ok(!near(lo - tolerance/100, target, tolerance));
        assert.ok(!near(hi + tolerance/100, target, tolerance));
    }
    assert.ok(near(0, 0, 0));
    assert.ok(!near(1 + Number.EPSILON, 1, 0));
    assert.ok(!near(1e16 + 2, 1e16, 1));
    assert.ok(!near(0, 1e-24, 1e-27));
    for (const bad of [NaN, Infinity, -Infinity]) {
        assert.ok(!near(bad, 1, .001) && !near(1, bad, .001) && !near(1, 1, bad));
    }
});

test("decimal and scientific inputs retain their value", () => {
    for (const input of ["-0", "+5", ".125", " 4. ", "1.e-2", "+.3E+03", "-1.05e-6", "5e-324"]) {
        assert.equal(parse(input), Number(input), input);
    }
    assert.equal(parse("−6.7E−3"), -6.7e-3);
    assert.equal(parse("–.25"), -0.25);
    assert.equal(parse("2.2 × 10^−6"), 2.2 * 10 ** -6);
});

test("signs, powers, arithmetic and grouping", () => {
    for (const [input, value] of [
        ["1+2*3", 7], ["(1+2)·3", 9], ["20÷5/2", 2], ["4−2−1", 1],
        ["2^-3", 0.125], ["-2^2", -4], ["(-2)^2", 4], ["2^3^2", 512],
        ["-2^-2", -0.25], ["2^-2^2", 1/16], ["3+-2", 1], ["7-(-2)", 9],
        ["1/(1/3+1/6)", 2], ["3e2 / (6 ⋅ 10^2)", 0.5]
    ]) assert.equal(parse(input), value, input);
});

test("named functions and engineering constants use radians", () => {
    for (const [input, value] of [
        ["2pi", 2 * Math.PI], ["2π/3", 2 * Math.PI / 3], ["3 PI", 3 * Math.PI],
        ["sqrt(3^2+4^2)", 5], ["√9", 3], ["2√(1+3)", 4], ["√√16", 2],
        ["2sin(pi/6)", 1], ["cos(π)", -1], ["tan(π/4)", 1],
        ["acos(0)+asin(1)", Math.PI], ["atan(1)", Math.PI / 4],
        ["2*e", 2 * Math.E], ["exp(-1)", 1 / Math.E], ["ln(e)", 1],
        ["20*log10(.1)", -20], ["abs(-4/3)", 4/3]
    ]) assert.ok(Math.abs(parse(input) - value) < 1e-12, input);
});

test("reject malformed, non-real and non-finite answers, including intermediate values", () => {
    for (const input of [
        "", " ", ".", "-", "--2", "1e", "1E+", "1e−", "2e 4", "1 2", "4.2.7",
        "1 +", "3*/4", "2**4", "(2", "1)", "()","3(4)", "pi2", "1,000", "5 V",
        "sin", "sin 2", "sin()", "abs(1,2)", "3i", "sqrt(-1)", "ln(0)", "acos(2)",
        "1/0", "1/(1/0)", "0/0", "0^0", "(-2)^.5", "1e999", "10^500", "exp(900)^0",
        "NaN", "Infinity", "0x10", null, [], {}, undefined, 42
    ]) assert.ok(Number.isNaN(parse(input)), String(input));
});

test("input is limited to arithmetic tokens", () => {
    for (const input of [
        "Math.sqrt(4)", "constructor(1)", "toString(1)", "__proto__", "window.x=42",
        "1;window.x=42", "pi[0]", "1/*comment*/+2", "0||3", "1\n2", "1\0"
    ]) assert.ok(Number.isNaN(parse(input)), input);
    assert.equal(window.x, undefined);
});

test("input, token and recursion budgets", () => {
    assert.equal(parse(" ".repeat(511) + "1"), 1);
    assert.equal(parse("1+".repeat(63) + "1"), 64);
    assert.equal(parse("(".repeat(32) + "2" + ")".repeat(32)), 2);
    for (const input of [
        " ".repeat(512) + "1", "1+".repeat(64) + "1", "1^".repeat(33) + "1",
        "√".repeat(33) + "1", "(".repeat(33) + "1" + ")".repeat(33)
    ]) assert.ok(Number.isNaN(parse(input)), input);
});

const complex = window.courseComplex;

function close(input, a, b) {
    const actual = complex(input);
    assert.ok(actual && Math.hypot(actual[0] - a, actual[1] - b) <= 1e-12 * Math.max(1, Math.hypot(a, b)),
        input + " gave " + JSON.stringify(actual));
}

test("engineering rectangular notation and real inputs", () => {
    for (const [input, a, b] of [
        ["0", 0, 0], ["-0", 0, 0], ["sqrt(9)/2", 1.5, 0],
        ["j", 0, 1], ["-I", 0, -1], ["+j2", 0, 2], ["2i", 0, 2],
        ["1+j", 1, 1], ["−1 − J 3.5", -1, -3.5], ["j.5+3e-2", .03, .5],
        ["2E-4 − 5e−3j", .0002, -.005], ["3 - i2e-3", 3, -.002],
        ["jπ", 0, Math.PI], ["jpi", 0, Math.PI], ["j(2+3)", 0, 5],
        ["(3+1)i", 0, 4], ["j√9 + sqrt(4)j", 0, 5]
    ]) assert.deepEqual(complex(input), [a, b], input);
});

test("fractions, products and powers of complex numbers", () => {
    for (const [input, a, b] of [
        ["(2-j)/3", 2/3, -1/3], ["(2 + 3i)/(1 - j)", -.5, 2.5],
        ["1/j2", 0, -.5], ["1/2j", 0, -.5], ["1/2*j", 0, .5],
        ["(-1+j)*(1+2i)", -3, -1], ["j^2", -1, 0], ["(1-j)^-2", 0, .5],
        ["j^9007199254740991", 0, -1], ["j^j", Math.exp(-Math.PI / 2), 0],
        ["abs(-3+j4)", 5, 0], ["ln(-1)", 0, Math.PI], ["sqrt(-4)", 0, 2],
        ["√(3-4j)", 2, -1], ["(-1)^.5", 0, 1], ["sqrt(-3-4j)", 1, -2],
        ["(1e200+j1e200)/(1e200-j1e200)", 0, 1],
        ["(1e-200+j1e-200)/(1e-200-j1e-200)", 0, 1]
    ]) close(input, a, b);
});

test("phasors in radians and degrees, with either angle symbol", () => {
    for (const input of ["4∠30°", "4 < pi/6", "4∠π/6", "4 < (60/2) °", "4*e^(j*pi/6)",
        "4 exp(j*pi/6)", "4e^(jπ/6)", "4*(cos(π/6)+j*sin(π/6))"]) close(input, 2*Math.sqrt(3), 2);
    close("e^(j*pi/6)", Math.sqrt(3)/2, .5);
    close("exp(j*pi/6)", Math.sqrt(3)/2, .5);
    close("2∠−90° + 1<pi", -1, -2);
    close("(4∠30°)/(2∠-60°)", 0, 2);
    close("exp(1-i*pi/2)", 0, -Math.E);
});

test("real mode rejects complex notation, even when the result would be real", () => {
    for (const input of ["j", "i", "j^2", "1+j-j", "abs(j)", "4<0", "4∠180°", "4e^(2)",
        "exp(j*0)", "sqrt(-1)^2", "(-2)^.5", "ln(-2)"]) assert.ok(Number.isNaN(parse(input)), input);
});

test("complex mode rejects invalid or unsafe expressions and nonfinite intermediates", () => {
    for (const input of [null, undefined, [], {}, 42, "", " ", ".", "j2j", "ij", "j i", "j3.2.4", "1e",
        "1e+j", "j+", "(1+j", "4∠", "∠30°", "1<2<3", "3∠j", "j∠3", "4∠30°°", "4°", "1<30deg",
        "j/(1-1)", "0^j", "0^0", "0^-1", "ln(0)", "1e900j", "j*exp(900)^0", "1/(j/0)",
        "Math.exp(j)", "window.x=42", "i;window.x=42", "constructor(1)", "1/*j*/+2", "1\0i",
        " ".repeat(512)+"j", "j+".repeat(64)+"j", "j^".repeat(33)+"1",
        "(".repeat(33)+"j"+")".repeat(33)]) assert.equal(complex(input), null, String(input));
    assert.equal(window.x, undefined);
});

test("combinations and factorials support engineering probability", () => {
    assert.equal(parse("choose(10,4)"), 210);
    assert.equal(parse("10!/(4!*6!)"), 210);
    assert.equal(parse("1-C(6,4)/binom(10,4)"), 13/14);
    assert.equal(parse("0!"), 1);
    assert.equal(parse("C(55,24)"), 2488589544741300);
    for (const bad of ["choose(2,3)", "C(1.5,1)", "binom(4,-1)", "(-2)!", "171!", "2!!"]) {
        assert.ok(Number.isNaN(parse(bad)), bad);
    }
});

test("Gaussian tails preserve small positive probabilities", () => {
    for (const [z, expected] of [[0,.5], [1,.15865525393145707], [4,.00003167124183311992], [10,7.61985302416047e-24]]) {
        for (const expr of ["Q("+z+")", "Phi(-"+z+")", "Φ(-"+z+")"]) {
            assert.ok(Math.abs(parse(expr) / expected - 1) < 1e-12, expr);
        }
    }
});
