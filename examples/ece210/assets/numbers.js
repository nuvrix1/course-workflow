(() => {
    "use strict";

    const constants = new Map([["pi", Math.PI], ["π", Math.PI], ["e", Math.E]]);
    const functions = new Map([
        ["sqrt", Math.sqrt], ["abs", Math.abs], ["exp", Math.exp],
        ["ln", Math.log], ["log10", Math.log10],
        ["sin", Math.sin], ["cos", Math.cos], ["tan", Math.tan],
        ["asin", Math.asin], ["acos", Math.acos], ["atan", Math.atan]
    ]);
    const maxLength = 512, maxTokens = 128, maxDepth = 32;

    function finite(n) {
        if (!Number.isFinite(n)) throw new RangeError();
        return n;
    }

    function pair(real, imaginary = 0) {
        return [finite(real), finite(imaginary)];
    }

    function multiply([a, b], [c, d]) {
        if (!b && !d) return pair(a * c);
        return pair(a * c - b * d, a * d + b * c);
    }

    function divide([a, b], [c, d]) {
        if (!d) return pair(a / c, b / c);
        // Normalize the divisor before squaring to avoid overflow and underflow.
        const scale = Math.max(Math.abs(c), Math.abs(d));
        const x = c / scale, y = d / scale;
        const norm = x * x + y * y;
        return pair(((a / scale) * x + (b / scale) * y) / norm,
            ((b / scale) * x - (a / scale) * y) / norm);
    }

    function polar(radius, angle) {
        return pair(radius * Math.cos(angle), radius * Math.sin(angle));
    }

    function logarithm([a, b]) {
        return pair(Math.log(Math.hypot(a, b)), Math.atan2(b || 0, a));
    }

    function power(base, exponent, complex) {
        const [a, b] = base, [c, d] = exponent;
        if (!a && !b && (d || c <= 0)) throw new RangeError();
        if (!complex || (!b && !d && (a >= 0 || Number.isInteger(c)))) return pair(a ** c);
        if (!d && Number.isSafeInteger(c)) {
            // At most 53 iterations. Integer powers of j remain exact.
            let result = pair(1);
            let factor = c < 0 ? divide(pair(1), base) : base;
            for (let n = Math.abs(c); n; n = Math.floor(n / 2)) {
                if (n % 2) result = multiply(result, factor);
                if (n >= 2) factor = multiply(factor, factor);
            }
            return result;
        }
        const [real, angle] = multiply(exponent, logarithm(base));
        return polar(Math.exp(real), angle);
    }

    function apply(name, [a, b], complex) {
        if (complex) {
            if (name === "abs") return pair(Math.hypot(a, b));
            if (name === "exp") return polar(Math.exp(a), b);
            if (name === "sqrt" && (b || a < 0)) {
                const t = Math.sqrt((Math.hypot(a, b) + Math.abs(a)) / 2);
                return a < 0 ? pair(Math.abs(b) / (2 * t), b < 0 ? -t : t) : pair(t, b / (2 * t));
            }
            if (name === "ln") return logarithm([a, b]);
            if (name === "log10" && (b || a < 0)) return divide(logarithm([a, b]), pair(Math.LN10));
            if (b) throw new RangeError();
        }
        return pair(functions.get(name)(a));
    }

    // Sticky matching rejects an unexpected character instead of skipping over it.
    function tokenize(text, complex) {
        const source = text.replace(/[−–﹣－]/g, "-").replace(/[×·⋅]/g, "*").replace(/÷/g, "/");
        const token = /\s+|(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?|[ij](?=[\d.]|pi|sqrt)|[a-z][a-z0-9]*|[π√()+*/^∠<°-]/iy;
        const tokens = [];
        while (token.lastIndex < source.length) {
            const match = token.exec(source);
            if (!match) throw new SyntaxError();
            const item = match[0];
            if (/^\s/.test(item)) continue;
            const value = /^[\d.]/.test(item) ? finite(Number(item)) : item.toLowerCase();
            // Permit 2π, 3sqrt(2) and phasors like 2e^(jπ). Reject truncated exponents.
            if (typeof tokens.at(-1) === "number" &&
                (value === "π" || value === "pi" || value === "√" || functions.has(value) ||
                 (complex && value === "e" && source[token.lastIndex] === "^"))) {
                tokens.push("*");
            }
            tokens.push(value);
            if (tokens.length > maxTokens) throw new RangeError();
        }
        return tokens;
    }

    function parse(text, complex) {
        if (typeof text !== "string" || text.length > maxLength) return null;
        try {
            const tokens = tokenize(text, complex);
            let pos = 0;
            function take(symbol) {
                if (tokens[pos] !== symbol) return false;
                pos++;
                return true;
            }
            function atom(depth) {
                if (depth > maxDepth) throw new RangeError();
                const item = tokens[pos++];
                if (typeof item === "number") return pair(item);
                if (constants.has(item)) return pair(constants.get(item));
                if (item === "√") return apply("sqrt", atom(depth + 1), complex);
                const fn = functions.has(item);
                if (item !== "(" && !(fn && take("("))) throw new SyntaxError();
                const value = sum(depth + 1);
                if (!take(")")) throw new SyntaxError();
                return fn ? apply(item, value, complex) : value;
            }
            function coefficient(depth) {
                // j2 and 2j are a single quantity, including in denominators.
                if (complex && (take("i") || take("j"))) {
                    const next = tokens[pos];
                    if (typeof next !== "number" && !constants.has(next) && !functions.has(next) &&
                        next !== "√" && next !== "(") return pair(0, 1);
                    return multiply(pair(0, 1), atom(depth));
                }
                const value = atom(depth);
                return complex && (take("i") || take("j")) ? multiply(value, pair(0, 1)) : value;
            }
            // Right-associative powers bind more tightly than a leading sign.
            function signedPower(depth) {
                if (depth > maxDepth) throw new RangeError();
                const negative = take("-");
                if (!negative) take("+");
                let value = coefficient(depth);
                if (take("^")) value = power(value, signedPower(depth + 1), complex);
                return negative ? [-value[0], -value[1]] : value;
            }
            function product(depth) {
                let value = signedPower(depth);
                while (tokens[pos] === "*" || tokens[pos] === "/") {
                    const op = tokens[pos++];
                    const right = signedPower(depth);
                    value = op === "*" ? multiply(value, right) : divide(value, right);
                }
                return value;
            }
            function phasor(depth) {
                const radius = product(depth);
                if (!complex || !(take("∠") || take("<"))) return radius;
                const angle = product(depth);
                if (radius[1] || angle[1]) throw new RangeError();
                return polar(radius[0], take("°") ? angle[0] * (Math.PI / 180) : angle[0]);
            }
            function sum(depth) {
                let value = phasor(depth);
                while (tokens[pos] === "+" || tokens[pos] === "-") {
                    const op = tokens[pos++];
                    const right = phasor(depth);
                    value = op === "+" ? pair(value[0] + right[0], value[1] + right[1]) :
                        pair(value[0] - right[0], value[1] - right[1]);
                }
                return value;
            }
            const value = sum(0);
            return pos === tokens.length ? value : null;
        } catch {
            return null;
        }
    }

    window.courseNumber = text => parse(text, false)?.[0] ?? NaN;
    // Inclusive decimal endpoints can round apart on subtraction. Keep the
    // allowance below one millionth of the band, even for large targets.
    window.courseNear = (value, target, tolerance) => {
        if (![value, target, tolerance].every(Number.isFinite) || tolerance < 0) return false;
        if (tolerance === 0) return value === target;
        const scale = Math.max(Math.abs(value), Math.abs(target), tolerance);
        const allowance = Math.min(2 * Number.EPSILON * scale, tolerance * 1e-6);
        return Math.abs(value - target) - tolerance <= allowance;
    };
    window.courseComplex = text => {
        const value = parse(text, true);
        return value && [value[0] || 0, value[1] || 0];
    };
})();
