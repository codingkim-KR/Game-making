# 검은 성전 — leitmotifs and arrangement helpers shared by all score_<id>.py files.
#
# Leitmotifs (written first as plain melodies; beats in 4/4 unless noted):
#  1. 성검 Holy Sword (Erne): D dorian/aeolian. Rising fourth D-G, then stepwise A-B-C up to D5 and back to the
#     dominant A; the answer repeats with Bb (aeolian shadow) and cadences on D. Corrupted form (demon king Erne):
#     same contour two octaves lower, A->Ab / B->Bb (tritone colour), tritone-substituted harmony, detuned brass.
#  2. 새벽도 Dawn City: G major 3/4 pastoral, pickup D4 then G-A-B-D rising (lute + flute + soft strings).
#  3. 로웬 Rowen: Bb major horn call with a warm rising sixth F3->D4 (fatherly); tragic form in G minor on cello.
#  4. 카르덴 Karden: C minor chorale with the phrygian Db and a Gb (tritone) in the answer; organ + low choir.
#  5. 애도 Grief: four-note falling figure A-G-F-E (descending tetrachord, lament bass), quarter-dotted rhythm.
import numpy as np
import orch
from orch import *

# ---------------------------------------------------------------- 1. Holy Sword
HOLY = "D4:2 G4:2 | A4 B4 C5:2 | D5:1.5 C5:0.5 B4 G4 | A4:4 | D4:2 G4:2 | A4 Bb4 C5:2 | Bb4:1.5 A4:0.5 G4 E4 | D4:4"
HOLY_CH = "Dm:2 G:2 | Am:2 C:2 | G:2 Em:2 | Asus4:2 A:2 | Dm:2 Gm:2 | F:4 | Gm:2 A7:2 | Dm:4"
HOLY_B = "F4:2 A4:2 | C5:2 Bb4:2 | A4:2 G4 F4 | G4:4 | A4:2 C5:2 | F5:2 E5:2 | D5:2 C#5:2 | D5:4"
HOLY_B_CH = "F:4 | Am:2 Gm:2 | Dm:2 Bb:2 | C:4 | F:2 Am:2 | Bb:2 A:2 | Gm:2 A:2 | D:4"
# corrupted (reversal / demon king Erne): same contour, A->Ab, B->Bb, tritone substitutions
HOLY_DARK = "D3:2 G3:2 | Ab3 Bb3 C4:2 | D4:1.5 C4:0.5 Bb3 G3 | Ab3:4 | D3:2 G3:2 | Ab3 Bb3 C4:2 | Bb3:1.5 Ab3:0.5 G3 Eb3 | D3:4"
HOLY_DARK_CH = "Dm:2 Gm:2 | Ab:2 Cm:2 | Gm:4 | Ab:4 | Dm:2 Gm:2 | Ab:2 Cm:2 | Eb7:4 | Dm:4"

# ---------------------------------------------------------------- 2. Dawn City (3/4)
DAWN = "G4:2 A4 | B4:2 D5 | C5 B4 A4 | B4:2 G4 | E4:2 F#4 | G4 A4 B4 | A4:3 | A4:2 D4 | " \
       "G4:2 A4 | B4:2 D5 | E5 D5 C5 | B4:2 G4 | C5 B4 A4 | G4 F#4 E4 | D4 E4 F#4 | G4:3"
DAWN_CH = "G:3 | G:3 | Am:3 | G:3 | Em:3 | C:3 | D:3 | D:3 | G:3 | G:3 | C:3 | G:3 | Am:3 | Em:3 | D:3 | G:3"

# ---------------------------------------------------------------- 3. Rowen (pickup F3 at beat -1)
ROWEN = "D4:2 C4 Bb3 | C4:2 F3:2 | Eb4:1.5 D4:0.5 C4 Bb3 | A3:2 F3:2 | G3 A3 Bb3 C4 | D4:2 Eb4 G4 | F4:1.5 Eb4:0.5 D4 C4 | Bb3:4"
ROWEN_CH = "Bb:4 | F:4 | Eb:2 Cm:2 | F:4 | Gm:2 Eb:2 | Bb:2 Eb:2 | Bb:2 Gm:1 F:1 | Bb:4"

# ---------------------------------------------------------------- 4. Karden
KARDEN = "C4:2 Eb4 D4 | Db4:3 C4 | Bb3:2 Ab3 G3 | C4:4 | Eb4:2 G4 F4 | Gb4:3 F4 | Eb4:2 Db4 C4 | B3:2 C4:2"
KARDEN_CH = "Cm:4 | Db:4 | Bbm:2 Fm:1 G:1 | Cm:4 | Cm:4 | Gb:4 | Ab:2 Fm:2 | G:2 Cm:2"

# ---------------------------------------------------------------- 5. Grief
GRIEF = "A4:1.5 G4:0.5 F4 E4"


# ---------------------------------------------------------------- helpers
def chseq(s, start=0.0):
    """'Dm:2 G:2 | Am:4' -> [(beat, sym, dur)]"""
    out = []
    b = start
    for tok in s.replace('|', ' ').split():
        sym, d = (tok.split(':') + ['4'])[:2] if ':' in tok else (tok, '4')
        d = float(eval(d))
        if sym not in ('r', '-'):
            out.append((b, sym, d))
        b += d
    return out


def mel(s, start=0.0, transpose=0, oct_=0):
    nl, end = notes(s, start, transpose, oct_)
    return nl


def shift(nl, beats):
    return [(b + beats, m, d) for b, m, d in nl]


def phrases(nl, gap=0.05):
    out, cur = [], []
    for i, n in enumerate(nl):
        if cur and n[0] - (cur[-1][0] + cur[-1][2]) > gap:
            out.append(cur)
            cur = []
        cur.append(n)
    if cur:
        out.append(cur)
    return out


MELODY_GAIN = 1.0   # per-track balance of all line() parts (themes/counter-lines) against the accompaniment


def line(m, nl, fn, vel=0.8, pan=0.0, gain=1.0, rev=0.3, send=None, legato_=1.0, width=1.0, accent=None, **kw):
    """legato instruments taking [(t, dur, midi, vel)] -> mono/stereo; split at rests"""
    for ph in phrases(nl):
        ln, b0 = to_line(ph, m.spb, vel, legato_, accent)
        x = fn(ln, **kw)
        m.add(x, b0, pan=pan, gain=gain * MELODY_GAIN, rev=rev, send=send, width=width)


def each(m, nl, fn, vel=0.8, pan=0.0, gain=1.0, rev=0.3, send=None, legato_=1.0, human=0.006, vamt=0.08, width=1.0, **kw):
    """per-note instruments fn(f, dur_sec, vel, **kw)"""
    for b, mm, d in nl:
        x = fn(hz(mm), d * m.spb * legato_, hv(vel, vamt), **kw)
        m.add(x, b, pan=pan, gain=gain, rev=rev, send=send, human=human, width=width)


def voicings(chs, lo, hi, nv=4, top=None):
    """voice-led chord voicings within [lo, hi] for a chseq list -> [(beat, [midi...], dur, sym)]"""
    out = []
    prev = None
    for b, sym, d in chs:
        pc = pcs(sym.split('/')[0])
        if prev is None:
            cands = [c for c in range(lo, hi + 1) if c % 12 in pc]
            # close position from the bottom of the range
            start = [c for c in cands if c >= lo + 3] or cands
            v = []
            for c in start:
                if len(v) < nv and (not v or c > v[-1]):
                    v.append(c)
            prev = v
        else:
            prev = voice_lead(prev, pc, lo, hi)
        out.append((b, list(prev), d, sym))
    return out


def bass_of(sym, octave=2):
    r, ns, b = chord(sym, octave + 1)
    return b


def pad(m, chs, fn, lo, hi, nv=4, vel=0.6, rev=0.4, send=None, gain=1.0, overlap=0.15, pan_spread=0.5, tie=True, **kw):
    """voice-led chords; with tie=True a voice that keeps its pitch into the next (adjacent) chord is held, not re-struck"""
    vs_list = voicings(chs, lo, hi, nv)
    held = {}   # voice index -> [start_beat, midi, dur]
    events = []
    for i, (b, vs, d, sym) in enumerate(vs_list):
        for k, mm in enumerate(vs):
            h = held.get(k)
            if tie and h and h[1] == mm and abs(h[0] + h[2] - b) < 1e-6:
                h[2] += d
            else:
                if h:
                    events.append((k, len(vs), h))
                held[k] = [b, mm, d]
    for k, h in held.items():
        events.append((k, nv, h))
    for k, nvv, (b, mm, d) in events:
        p = (k / max(1, nvv - 1) * 2 - 1) * pan_spread
        x = fn(hz(mm), (d + overlap) * m.spb, hv(vel, 0.05), **kw)
        m.add(x, b, pan=p, gain=gain, rev=rev, send=send, human=0.01)


def bassline(m, chs, fn, octave=2, vel=0.7, rev=0.3, send=None, gain=1.0, pattern=None, overlap=0.1, **kw):
    """pattern: list of (offset_beats, dur_beats, interval) per chord; default whole-chord root"""
    if pattern is None:     # hold repeated roots
        merged = []
        for b, sym, d in chs:
            if merged and bass_of(merged[-1][1], octave) == bass_of(sym, octave) and abs(merged[-1][0] + merged[-1][2] - b) < 1e-6:
                merged[-1] = (merged[-1][0], merged[-1][1], merged[-1][2] + d)
            else:
                merged.append((b, sym, d))
        chs = merged
    for b, sym, d in chs:
        root = bass_of(sym, octave)
        pat = pattern or [(0, d, 0)]
        for off, dd, iv in pat:
            if off >= d:
                continue
            dd = min(dd, d - off)
            x = fn(hz(root + iv), (dd + overlap) * m.spb, hv(vel, 0.06), **kw)
            m.add(x, b + off, pan=0.0, gain=gain, rev=rev, send=send, human=0.004)


def drum(m, beats, fn, vel=0.8, pan=0.0, gain=1.0, rev=0.2, send=None, vamt=0.1, human=0.004, **kw):
    for b in beats:
        v = vel[0](b) if isinstance(vel, tuple) else vel
        m.add(fn(vel=hv(v, vamt), **kw), b, pan=pan, gain=gain, rev=rev, send=send, human=human)


def chord_tones(sym, octave=3):
    """[bass, root, third, fifth, root+12, third+12, fifth+12, root+24]"""
    r, ns, b = chord(sym.split('/')[0], octave)
    t3, t5 = ns[1], ns[2]
    return [b, r, t3, t5, r + 12, t3 + 12, t5 + 12, r + 24]


def arp(m, chs, fn, pattern, step, octave=3, vel=0.6, pan=0.0, gain=1.0, rev=0.3, send=None, dur=None, accent=1.15, human=0.006, **kw):
    """pattern: indexes into chord_tones (None = rest), one per `step` beats, repeated through each chord"""
    for b, sym, d in chs:
        ct = chord_tones(sym, octave)
        k = 0
        while k * step < d - 1e-6:
            idx = pattern[k % len(pattern)]
            if idx is not None:
                v = vel * (accent if k % len(pattern) == 0 else 1.0)
                x = fn(hz(ct[idx]), (dur or step) * m.spb, hv(v, 0.1), **kw)
                m.add(x, b + k * step, pan=pan + orch.R.uniform(-0.08, 0.08), gain=gain, rev=rev, send=send, human=human)
            k += 1


# ====================================================================== second batch (appended; nothing above changed)
#  6. 아젤 Azel, the first hero / the wanderer: A dorian, 5/4 (3+2). A bare fifth A-E, a climb D-E-F# (the dorian
#     sixth), and its third bar is the Holy Sword's third bar (D-C-B-G) an octave down - the oldest form of the hero's
#     song. The answer starts on C and ends on the open fifth E (never quite home).
#  7. 성배 Grail / the royal cycle (the king): a chorale over the hexatonic cycle Ab-Abm-E-Em-C-Cm-Ab; the top voice
#     sinks by semitones (C5-Cb5-B4-G#4-G4 ... Eb4-C4-Ab3) and arrives where it began, an octave lower.
#  8. 네브 Neb (the rescued child): A minor pentatonic skipping tune; the first half hangs on D, the second resolves.
#  9. 왕국의 나팔 Royal fanfare: the ceremony trumpet call (A A D . F# F# A) as the kingdom's motif.
# 10. 로웬 (tragic) Rowen's theme mapped degree-for-degree into G minor (raised 7th F#), with its harmony.
AZEL = "A3:3 E4:2 | D4:1 E4:1 F#4:1 E4:2 | D4:1.5 C4:0.5 B3:1 G3:2 | A3:5 | C4:3 G4:2 | F#4:1 E4:1 D4:1 E4:2 | C4:1.5 B3:0.5 A3:1 B3:2 | E3:5"
AZEL_CH = "Am:5 | D:5 | G:3 Em:2 | Am:5 | C:3 G:2 | D:5 | Am:3 Em:2 | Em:5"
GRAIL = "C5:3 Bb4:1 | Cb5:3 Bb4:1 | B4:2 G#4:2 | G4:3 F#4:1 | G4:2 E4:2 | Eb4:3 D4:1 | Eb4:2 C4:2 | Ab3:4"
GRAIL_CH = "Ab:4 | Abm:4 | E:4 | Em:4 | C:4 | Cm:4 | Ab:4 | Ab:4"
NEB = "A4 C5 D5 C5 | A4:2 G4:2 | E4 G4 A4 C5 | D5:4 | E5 D5 C5 A4 | G4:2 A4:2 | C5 A4 G4 E4 | A4:4"
NEB_CH = "Am:4 | C:2 G:2 | Am:4 | G:4 | C:2 Am:2 | Em:2 Am:2 | C:2 G:2 | Am:4"
FANFARE = "A4:0.75 A4:0.25 D5:1 F#5:0.75 F#5:0.25 A5:2"
ROWEN_MIN = "Bb3:2 A3 G3 | A3:2 D3:2 | C4:1.5 Bb3:0.5 A3 G3 | F#3:2 D3:2 | Eb3 F#3 G3 A3 | Bb3:2 C4 Eb4 | D4:1.5 C4:0.5 Bb3 A3 | G3:4"
ROWEN_MIN_CH = "Gm:4 | D:4 | Cm:2 Adim:2 | D:4 | Eb:2 Cm:2 | Gm:2 Cm:2 | Gm:2 Eb:1 D:1 | Gm:4"

_PC_NAMES = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']


def tr_sym(sym, k):
    """transpose a chord symbol ('F#m/C#', 'Abm') by k semitones"""
    def one(s):
        i = 2 if len(s) > 1 and s[1] in '#b' else 1
        return _PC_NAMES[(midi(s[:i] + '4') + k) % 12] + s[i:]
    return '/'.join(one(p) for p in sym.split('/'))


def tchseq(s, start=0.0, k=0):
    """chseq with every chord transposed by k semitones"""
    return [(b, tr_sym(sym, k), d) for b, sym, d in chseq(s, start)]


def swing(nl, amt=2 / 3):
    """straight 8ths -> swung 8ths (off-beat 8th moved to `amt` of the beat); durations follow"""
    def sw(b):
        k = math.floor(b + 1e-9)
        f = b - k
        if abs(f - 0.5) < 1e-6:
            return k + amt
        return b
    out = []
    for b, m_, d in nl:
        s, e = sw(b), sw(b + d)
        out.append((s, m_, max(0.1, e - s)))
    return out
