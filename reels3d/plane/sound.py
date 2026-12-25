"""Mix for "How Much Of A Plane Can You Lose?": voice, the project's own synthesised music, and engine, wind, blast and metal sounds made here.
python sound.py out.wav voice.wav timeline.json cuts.json"""
import sys, os, json, re, numpy as np, soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
from reelmaker import score as S
from scipy.signal import resample_poly, lfilter, butter, sosfilt
SR = S.SR; S.lowpass = lambda x, c: (lambda a: lfilter([1 - a], [1, -a], lfilter([1 - a], [1, -a], x)))(np.exp(-2 * np.pi * c / SR))
tl = json.load(open(sys.argv[3])); J = json.load(open(sys.argv[4])); C = J['cuts']; T = J['dur']
bare = lambda q: re.sub(r'[^a-z0-9]', '', q.lower())
w = lambda i, s=None: tl[i]['s'] if s is None else next(q[1] for q in tl[i]['words'] if bare(q[0]).startswith(s))
N = int(T * SR); tt = np.arange(N) / SR
v, r = sf.read(sys.argv[2]); v = resample_poly(v, SR // r, 1); v = np.pad(v, (0, max(0, N - len(v))))[:N]; v = v / np.abs(v).max() * .82
rng = np.random.default_rng(3)
def band(n, a, b): x = sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), rng.normal(0, 1, n)); return x / np.abs(x).max()
def env(a, b, i=.1, o=.2): return np.clip((tt - a) / i, 0, 1) * np.clip((b - tt) / o, 0, 1)
act = [w(2), w(8), w(21), w(28), w(30)]
fx = np.zeros(N); P = S.place
m = S.pulse(T, [w(2), w(5), w(8), w(13), w(16), w(21), w(25), w(28), w(33)], bpm=112) * .115 + S.pad(T) * .05
def ring(f, d=.9, a=5):
    t = np.arange(int(d * SR)) / SR; return sum(k * np.sin(2 * np.pi * f * q * t) for q, k in ((1, 1), (2.76, .6), (5.4, .35), (8.9, .18))) * np.exp(-t * a) * .5
def creak(d=.7):
    t = np.arange(int(d * SR)) / SR; return S.lowpass(np.sign(np.sin(2 * np.pi * np.cumsum(58 + 34 * np.sin(2 * np.pi * .8 * t) + 9 * np.sin(2 * np.pi * 6 * t)) / SR)), 700) * np.sin(np.pi * t / d)
def whine(d, f0, f1):                               # a turbine speeding up or running down
    t = np.arange(int(d * SR)) / SR; f = f0 * (f1 / f0) ** (t / d); p = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p) + .4 * np.sin(2.01 * p) + .2 * np.sin(3.02 * p)) * np.clip(t / .03, 0, 1) * np.clip((d - t) / .15, 0, 1) * .4
def screech(d=.45): n = int(d * SR); t = np.arange(n) / SR; return band(n, 1500, 5200) * np.exp(-t * 6)
def stamp(a): P(fx, S.boom(.9), a, -9); P(fx, S.thud(.35), a, -7)
def pop(a, g=-15): P(fx, S.pop(), a, g)
def blast(a, g=0): P(fx, S.boom(2.0), a, -5 + g); P(fx, S.thud(.6), a, -5 + g); P(fx, ring(230, 1.2, 4), a + .01, -14 + g)
jet = band(N, 160, 2400) * (.88 + .12 * np.sin(2 * np.pi * 11 * tt)); rum = S.lowpass(rng.normal(0, 1, N), 160); rum /= np.abs(rum).max(); air = band(N, 500, 3600) * (.8 + .2 * np.sin(2 * np.pi * .7 * tt))
e1, e2 = w(2, 'both'), w(2, 'engines') + .12; third = (w(2) - w(1)) / 3; end = T
# engines run in the hook and in the second and third flights; the first flight is only wind
fx += (jet * .10 + rum * .12) * (env(0, w(1), .05, .1) + env(w(1) + third, e2, .05, .3) + .9 * env(w(8), w(16), .1, .2) + .8 * env(w(16), w(20), .2, .3) + .9 * env(w(21), w(28), .1, .2) + .8 * env(w(31), w(33), .1, .1))
fx += air * (.045 * env(e2, w(8), .5, .15) + .09 * env(w(5, 'pushing') - .2, w(6), .3, .3) + .05 * env(w(28), w(30), .3) + .13 * env(w(29, 'air') - .1, w(30), .15, .2) + .1 * env(w(25), w(26, 'slowed'), 1., .8) + .06 * env(w(30), w(33), .1, .1))
fx += (jet * .30 + rum * .25 + air * .16) * env(w(33, 'speed') - .5, end, .45, .7)
fx += (jet * .16 + rum * .14) * env(w(13, 'power') - .05, w(14), .25, .15) + (jet * .10) * env(w(15), w(16), .2, .2)
for c in (0, *act): P(fx, S.whoosh(.5), max(0, c - .2), -14); P(fx, S.boom(1.2), c + .02, -10)
# the question
stamp(.02)
for q in (w(0, 'plane') - .05, w(0, 'lose') - .02, w(0, 'still') - .05): P(fx, ring(300, .4, 10), q, -14); pop(q, -12)
for i in range(3): P(fx, S.whoosh(.3), w(1) - .05 + i * third - .12, -14); stamp(w(1) - .05 + i * third)
# no engines
for q in (e1, e2): P(fx, whine(1.3, 900, 120), q, -15); P(fx, S.thud(.5), q, -9); pop(q)
stamp(w(3, '2001') - .05); pop(w(3, '306') - .05); stamp(w(3, 'fuel') - .1); pop(w(3, 'atlantic'))
P(fx, S.whoosh(1.0), w(4) + .05, -15); stamp(w(4, 'height') - .05); P(fx, S.whoosh(.8), w(5, 'nose') - .1, -15); P(fx, S.boom(1.4), w(5, 'gravity') - .05, -8); stamp(w(5, 'pushing') - .15)
a, b = w(6) + .05, w(6, 'forward') + .15
for i in range(1, 13): P(fx, S.tick(.06), a + (b - a) * (.5 - np.cos(np.arccos(1 - 2 * i / 12) if i < 12 else np.pi) / 2), -12)
stamp(w(6, 'twelve') - .05); td = w(7) + .17; P(fx, screech(), td, -13); P(fx, S.thud(.6), td, -6); stamp(w(7, 'lived') - .1)
# no controls
pop(w(9, 'engines') - .05); P(fx, whine(.7, 500, 90), w(9, 'lose') + .05, -15); stamp(w(9, 'lose') + .1)
stamp(w(10, '2003') - .05); mi, ht = w(10, 'missile') - .25, w(10, 'did') + .02; P(fx, S.riser(ht - mi), mi, -15); P(fx, S.whoosh(ht - mi), mi, -10); blast(ht, 3); stamp(w(10, 'cargo') - .05)
P(fx, creak(.8), w(11), -13); stamp(w(11, 'wouldnt') - .05); pop(w(12) + .1); pop(w(12, 'under') - .05, -12)
P(fx, whine(.7, 220, 620), w(13, 'power') - .05, -17); stamp(w(13, 'up') - .15); P(fx, whine(.7, 600, 200), w(14, 'less') - .05, -17); stamp(w(14, 'drops') - .15)
P(fx, whine(.8, 240, 640), w(15), -18); pop(w(15, 'left') - .1); P(fx, S.whoosh(.8), w(15, 'turn') - .3, -13); stamp(w(15, 'turn') - .1)
stamp(w(16)); P(fx, whine(.5, 240, 620), w(16) + .12, -17); la = w(17, 'late') - .05
for q in np.arange(w(16) + .5, la - .05, .17): P(fx, S.tick(.06), q, -12)
stamp(la); P(fx, S.whoosh(.8), la, -14)
P(fx, S.whoosh(1.1), w(18, 'up') - .5, -12); P(fx, S.whoosh(1.1), w(18, 'down') - .2, -12); stamp(w(18, 'rollercoaster') - .05)
a, b = w(19), w(20) - .1
for i in range(10): P(fx, S.tick(.06), a + (b - a) * (i + .5) / 10.6, -13)
td = w(20) + .25; P(fx, screech(), td, -12); P(fx, S.thud(.7), td, -5); stamp(w(20, 'landed') - .1)
# no wing
wg = w(22, 'wing') + .1; blast(wg, -3); P(fx, ring(420, .7), wg + .06, -15); P(fx, creak(.9), wg + .2, -13)
stamp(w(23, '1983') - .05); stamp(w(23, 'jet') - .1); pop(w(24, 'body') - .05); stamp(w(24, 'wide') - .05); P(fx, S.riser(1.0), w(25, 'body') - 1.05, -19); stamp(w(25, 'body') - .05)
P(fx, whine(1.2, 520, 150), w(26, 'slowed') - .15, -16); P(fx, creak(1.2), w(26, 'started') - .1, -11); P(fx, S.whoosh(1.0), w(26, 'roll') - .3, -10); stamp(w(26, 'roll') - .05)
td = w(27, 'landed') + .15; P(fx, screech(.6), td, -11); P(fx, S.thud(.7), td, -5); stamp(w(27, 'twice') - .08); stamp(w(27, 'normal') - .05)
# the pattern and the answer
stamp(w(28)); stamp(w(29, 'every') - .05); stamp(w(29, 'air') - .05); P(fx, S.whoosh(1.2), w(29, 'air') - .3, -9)
for i, q in ((30, w(30, 'engines') - .05), (31, w(31)), (32, w(32))): stamp(q); P(fx, S.whoosh(.3), w(i) - .17, -14)
stamp(w(33, 'never') - .05); sp = w(33, 'speed') - .06; P(fx, S.riser(.7), sp - .7, -14); blast(sp, 1); P(fx, S.boom(2.4), sp, -5)
for c in C[1:]: P(fx, S.whoosh(.35), max(0, c - .16), -21)
sp = np.abs(v); sp = lfilter([.0006], [1, -.9994], sp); duck = 1 - .55 * np.clip(sp / .12, 0, 1); x = v + (m + fx) * duck
f = int(.3 * SR); x[-f:] *= np.linspace(1, 0, f); x = np.tanh(x * 1.05) / 1.02; sf.write(sys.argv[1], x, SR); print(round(T, 2), 's')
