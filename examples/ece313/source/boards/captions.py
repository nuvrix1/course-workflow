"""Set caption line breaks and durations using the board's word positions."""
import math
def timestamp(milliseconds):
    seconds, millis = divmod(milliseconds, 1000)
    minutes, second = divmod(seconds, 60)
    hours, minute = divmod(minutes, 60)
    return f"{hours:02}:{minute:02}:{second:02}.{millis:03}"
NUMBERS = set("""zero one two three four five six seven eight nine ten eleven twelve thirteen
             fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty
             seventy eighty ninety hundred thousand point half quarter thirds quarters tenth tenths
             eighth eighths third sixth sixths ninth ninths eleventh twelfth twelfths
             fifth fifths seventh sevenths fifteenth sixteenths sixteenth fifteenths
             twentieth thirteenths fourteenths eighteenth eighteenths hundredths thousandths""".split())
UNITS = set("""volt volts watt watts ohm ohms kilohm kilohms amp amps ampere amperes milliamp
            milliamps milliwatt milliwatts hertz kilohertz radian radians degree degrees second
            seconds millisecond milliseconds percent squared microfarad microfarads farad farads
            henry henries millihenry millihenries cycle cycles joule joules
            samples trials readings minutes hours days packets attempts arrivals
            cars successes failures degrees tokens steps pairs outcomes points
            cubed factorial dollars dollar grams percent tests rows columns seconds
            volts squared minutes cards dice trials bits measurements links meters
            hours boxes games items positions tickets paths observations signs""".split())
CONNECTORS = set("""a an the of in to by and or at each its with that this from through into between
                 as is are over times minus plus divided greater less equal which have we our so
                 for their an your there's we'll we've that's you're they're it's let's""".split())


# Prefer a break before a technical term to splitting the name over two lines.
TERMS = {"thévenin", "op", "ideal", "internal", "angular", "negative", "positive",
         "imaginary", "real", "fundamental", "plus", "minus", "input", "output",
         "impulse", "root", "square", "sampling", "feedback", "cosine", "sine"}
TERM_PAIRS = {tuple(pair.split()) for pair in """
voltage follower, voltage divider, open circuit, time constant, series resistance, load resistance,
meter needs, current source, power supplies, current rule, voltage rule, fourier transform,
fourier series, voltage amplitude, source voltage, load voltage, load current, load power,
initial voltage, initial current, dependent source, resistor current, time delay, frequency response,
angular frequency, frequency omega, voltage source, unit step, step response, divided by,
open port, negative feedback, root mean, mean square, complex conjugate, omega naught,
operational amplifier, input resistance, peak current, peak voltage, source resistance, voltage drop,
capacitor voltage, inductor current, terminal voltage, controlled source, independent voltage,
independent current, node voltage, voltage gain, carrier frequency, cutoff frequency, corner frequency,
transfer function, unit impulse, absolute value, sampling rate, sampling frequency, capacitive reactance,
inductive reactance, inverse tangent, phase shift, closed loop, open loop, low pass, high pass,
upper limit, lower limit, left sided, right sided, laplace transform, squared magnitude,
reactive power, average power, power factor, current limit, time domain, frequency domain,
impulse response, phase angle, frequency axis, time axis, linear range, delta tau,
input signal, phase slope, time invariance, steady state, time invariant, sine wave, cosine wave,
angular speed, half cycle, unilateral transform, bilateral transform, sign convention,
test source, potential difference, current phasor, voltage phasor, frequency band,
open terminals, feedback path, square wave, pass band, low frequency, high frequency,
power supply, minus input, plus input, first harmonic, second harmonic, third harmonic,
common period, initial value, final value, upper edge, lower edge, sensor voltage, output voltage,
load impedance, source impedance, output current, extra current, left edge, right edge,
two pi, angular velocity, number one, summing junction, too low, too high, too small, too large,
j omega, b sub, h evaluated, per second, all time, current one, current two,
sample space, sample mean, sample proportion, sample variance, expected value, second moment,
equally likely, mutually exclusive, conditional probability, probability mass, continuous distribution,
joint distribution, cumulative distribution, distribution function, mass function, probability density,
joint density, density function, standard deviation, standard deviations, standard error, standard normal,
random variable, random variables, independent trials, independent readings, jointly gaussian,
false alarm, false alarms, null hypothesis, alternative hypothesis, maximum likelihood,
likelihood ratio, log likelihood, posterior probability, prior probability, prior odds,
normal curve, normal distribution, gaussian distribution, normal approximation, gaussian approximation,
binomial distribution, negative binomial, geometric distribution, exponential distribution,
poisson process, poisson counts, poisson count, poisson probability, poisson probabilities,
erlang density, confidence interval, central limit, limit theorem, geometric series, linear prediction,
mean squared, squared error, squared distance, positive correlation, negative correlation,
squared degrees, squared minutes, squared volts, squared hours, squared grams, squared millimeters,
conditional mean, conditional variance, least squares, best linear, coefficient of,
real line, horizontal axis, vertical axis, upper bound, lower bound, cube root,
p hat, x bar, y bar, x squared, y squared, sigma squared, p squared, lambda squared,
phi of, q of, theta hat, one minus, raised to, less than, more than, at most, at least,
equal to, square root, sample size, joint probability, joint mass,
normal density, conditional density, squared dollars, poisson distribution, point mass,
lower tail, upper tail, right tail, left tail, confidence level, true positive, false positive,
false negative, mean absolute, squared difference, ceiling function, tail area, null model,
long run, nonnegative variable, mean wait, vertical slice, horizontal slice, weighted average
""".split(",")}
RESULT_WORDS = {"so", "gives", "equals", "or", "which", "plus", "and", "then",
                "giving", "is", "about", "implies", "leaving", "for"}


def caption_pages(line, word_ms, reveals=(), answers=(), linger=0):
    """Break at a phrase, keeping quantities together on two short lines."""
    words = line.split()
    n = len(words)
    if (not n or len(word_ms) != n+1 or word_ms[0] < 0
            or any(a>b for a,b in zip(word_ms,word_ms[1:]))
            or any(type(i) is not int or not 0 <= i < n for i in reveals)):
        raise ValueError(f"Bad word timings for {line}")

    def boundary(i):
        if i == n:
            return 0
        prev, following = words[i-1].lower(), words[i].lower().rstrip(".,?!")
        # Give a question its own caption when the next sentence fits.
        if prev.endswith("?"):
            return -30
        if prev.endswith("."):
            return -10
        if prev.endswith(","):
            return -3
        if following in {"squared","cubed","factorial"} and (
                len(prev)==1 or prev in {"lambda","sigma","epsilon","rho","theta","mu","minutes"}):
            return 140
        if all(part in NUMBERS for part in prev.split("-")) and following in NUMBERS | UNITS:
            return 120
        for s in range(max(0,i-3),min(i,n-3)):
            if (words[s].lower() in NUMBERS and words[s+1:s+3] == ["and","a"]
                    and words[s+3].rstrip(",.?!") in {"half","quarter"}):
                return 120
        if prev in {"minus","plus","negative","positive"} and following in NUMBERS:
            return 70
        if ((prev,following) in {("half","an"), ("upper","frequency"), ("lower","frequency")}
                or prev == "rms" and following in {"current","voltage","meter","value"}):
            return 80
        if prev in TERMS or (prev, following) in TERM_PAIRS:
            return 320
        if prev in {"the","a","an","in","into","to","from"}:
            return 170
        if prev in CONNECTORS or following == "than":
            return 68
        if ((len(prev) == 1 and following in {"of","to","sub","theta"})
                or prev in {"sub","delta","j","per"}):
            return 16
        if prev in {"greater","less","than","e","equals","over","across","has","must",
                    "will","was","can","let","now","whose","where","but","he","is","little","also"}:
            return 3
        if following in {"when","so","then","but","since","because","if","and","or","with","while","as","which"}:
            return -1
        return 0

    # An ordinary break can move by at most 200 ms. A predicted result
    # stays at its onset. Keep a short connective on the result
    # page when it falls inside the same timing window.
    word_ms=list(word_ms)
    anchors=set()
    for p in answers:
        anchor=p
        while anchor>0 and word_ms[p]-word_ms[anchor-1]<=200:
            previous=words[anchor-1].lower()
            if anchor>1 and (words[anchor-2].lower(),previous) in TERM_PAIRS:
                break
            if previous not in CONNECTORS|RESULT_WORDS|{"we","be"}:
                break
            if p+5<n and words[p+1:p+3]==["and","a"] and words[p+4]=="squared":
                break
            if previous=="we" and words[anchor-2:anchor]!=["and","we"]:
                break
            anchor-=1
            word_ms[anchor]=word_ms[p]
        anchors.add(anchor)
    breaks=[0]+[boundary(i) for i in range(1,n+1)]
    # A state is a word boundary and the time it would become visible.
    # Compare time and phrasing together. This lets a dense caption borrow
    # room from both neighbors without revealing an answer or losing a word.
    best={n:{word_ms[n]+delta:(delta/400,[]) for delta in (0,100,200,300,400,500,600,700,800) if delta<=linger}}
    for i in reversed(range(n)):
        if i and word_ms[i]==word_ms[i-1] and i not in anchors:
            continue
        if i==0 or i in anchors:
            starts=[word_ms[i]]
        else:
            starts=[word_ms[i]+d for d in (0,-40,40,-80,80,-120,120,-160,160,-200,200)]
        candidates=[]
        for j in range(i+1,n+1):
            if i+1<j and j-1 in anchors:
                break
            if j not in best:
                continue
            phrase=" ".join(words[i:j])
            length=len(phrase)
            if length>77:
                break
            line_cost=0
            if length>38:
                wraps=[]
                for k in range(i+1,j):
                    left,right=" ".join(words[i:k])," ".join(words[k:j])
                    if max(len(left),len(right))>38:
                        continue
                    balance=abs(len(left)-len(right))/6
                    # If an unusually long number must span both lines,
                    # "one hundred / forty six point three four" keeps a
                    # multiplier and the decimal part intact. This preference
                    # never makes it cheaper to turn the page mid-number.
                    if words[k-1].lower() in {"hundred","thousand"} and breaks[k]==120:
                        balance-=10
                    if words[k].lower() in {"hundred","thousand","point"} and breaks[k]==120:
                        balance+=16
                    if min(k-i,j-k)==1:
                        balance+=16
                    if min(len(left),len(right))<11:
                        balance+=4
                    wraps.append((balance+max(-4,breaks[k]),left+"\n"+right))
                if not wraps:
                    continue
                line_cost,phrase=min(wraps)
            lead=max((word_ms[p] for p in reveals if i<p<j),default=0)
            join=5+breaks[j]+.75*line_cost
            if any(w.endswith((".","?")) for w in words[i:j-1]):
                join+=3
            if j-i==1:
                join+=26
            if i in anchors or (i in reveals and words[i].lower() in RESULT_WORDS):
                join-=4
            candidates.append((j,length,phrase,lead,join))
        table={}
        for start in starts:
            drift=abs(word_ms[i]-start)
            own=(drift/85)**2+(5 if start>word_ms[i]+100 and i in reveals else 0)
            score=float("inf")
            path=None
            for j,length,phrase,lead,join in candidates:
                preview=max(0,(lead-start)/1000)
                overhead=own+join+7*max(0,preview-.6)+140*max(0,preview-1.25)**2
                for end,(rest,tail) in best[j].items():
                    ms=end-start
                    if ms<1200 or ms>5900 or length*1000>20*ms:
                        continue
                    secs=ms/1000
                    cost=overhead+rest+(secs-3)**2+340*max(0,1.42-secs)**2
                    cost+=5*max(0,length/secs-17.4)**2+60*max(0,length/secs-18)**2
                    if cost<score:
                        score=cost
                        path=[(start,end,phrase),*tail]
            if path:
                table[start]=(score,path)
        if table:
            best[i]=table
    if 0 not in best:
        raise ValueError(f"Cannot fit caption: {line}")
    return best[0][word_ms[0]][1]


def cue_captions(cue,timing):
    """Use the same aligned word onsets and reveal point in both builds."""
    times=[round(1000*x) for x in timing['words']+[timing['reading_end']]]
    events=(*timing.get("ink",()),*timing.get("labels",()))
    reveals=tuple(sorted({e["word"] for e in events}))
    answers=tuple(sorted({e["word"] for e in events if e["result"]}))
    if not reveals and timing.get("reveal") is not None:
        index=timing["words"].index(timing["reveal"])
        reveals=(index,)
    if answers:
        # A sentence can end on a brief fraction. Let it linger briefly in
        # the existing pause, preserving silence before the next passage.
        answer=answers[-1]
        times[-1]=max(times[-1],min(times[answer]+1510,
                     round(1000*timing["end"])-500,times[-1]+950))
    linger=min(round(1000*timing["reading_end"])+950,round(1000*timing["end"])-500)-times[-1]
    return caption_pages(cue["say"],times,reveals,answers,linger)


def blocks(cue,timing):
    return ''.join(f'{timestamp(a)} --> {timestamp(b)}\n{phrase}\n\n'
                   for a,b,phrase in cue_captions(cue,timing))
