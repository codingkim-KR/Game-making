# 윤슬 — original soundtrack. Every track is composed here as data and rendered by synth.py.
# Leitmotif "새벽의 노래" (Song of Dawn) runs through the title, memory, final battle and ending.
import json, os, sys, time
import numpy as np
from synth import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'audio')

# ---------------------------------------------------------------- shared material
LEIT_A = "A4:2 F#4 | E4:2 D4 | E4 F#4 A4 | B4:3 | A4:2 F#4 | E4:2 D4 | B3 D4 E4 | D4:3"
LEIT_B = "F#4 A4 D5 | C#5:2 B4 | A4 B4 C#5 | D5:2 A4 | B4:2 G4 | A4:2 F#4 | E4 F#4 E4 | D4:3"
LEIT_CH_A = ['D', 'A/C#', 'Bm', 'G', 'D', 'A', 'G', 'D']
LEIT_CH_B = ['D', 'F#m', 'A', 'D', 'G', 'D/F#', 'A', 'D']


def tr(name, semis):
    """transpose a note name by semitones -> midi number"""
    return midi(name) + semis


def voicing(sym, octave=3):
    r, notes, b = chord(sym, octave)
    third = notes[1] - notes[0]
    fifth = notes[2] - notes[0]
    v = [r, r + fifth, r + 12, r + 12 + third, r + 12 + fifth, r + 24]
    if len(notes) > 3:
        v.insert(3, r + (notes[3] - r))
    return v, b


def melody(trk, inst, line, start_beat, octave_shift=0, vel=0.9, pan=0.0, rev=0.35, gain=1.0, transpose=0, legato=1.0, **kw):
    notes, end = parse_line(line)
    for b, n, d in notes:
        m = midi(n) + 12 * octave_shift + transpose
        f = hz(m)
        x = INSTR[inst](f, d * trk.spb * legato, vel * (0.92 + 0.16 * RNG.random()), **kw)
        trk.place(x, start_beat + b, pan, rev, gain)
    return end


def arp(trk, inst, chords, start_beat, beats_per_bar, pattern, step, octave=3, vel=0.6, pan=0.0, rev=0.35, gain=1.0, dur=None, transpose=0, accent=1.15):
    for i, sym in enumerate(chords):
        if sym in ('', '-'):
            continue
        v, _ = voicing(sym, octave)
        for j, idx in enumerate(pattern):
            if idx is None:
                continue
            beat = start_beat + i * beats_per_bar + j * step
            if j * step >= beats_per_bar:
                break
            m = v[idx % len(v)] + 12 * (idx // len(v)) + transpose
            vv = vel * (accent if j == 0 else 1.0) * (0.9 + 0.2 * RNG.random())
            x = INSTR[inst](hz(m), (dur or step) * trk.spb, vv)
            trk.place(x, beat, pan + RNG.uniform(-0.1, 0.1), rev, gain)


def pads(trk, inst, chords, start_beat, beats_per_bar, octave=3, vel=0.6, pan=0.0, rev=0.5, gain=1.0, top=False, transpose=0, **kw):
    for i, sym in enumerate(chords):
        if sym in ('', '-'):
            continue
        r, notes, b = chord(sym, octave)
        use = notes[:3] + ([notes[0] + 12] if top else [])
        for k, m in enumerate(use):
            x = INSTR[inst](hz(m + transpose), beats_per_bar * trk.spb, vel, **kw)
            trk.place(x, start_beat + i * beats_per_bar, pan + (k - 1) * 0.25, rev, gain, human=0.0)


def basses(trk, inst, chords, start_beat, beats_per_bar, pattern=((0, None),), octave=3, vel=0.8, gain=1.0, rev=0.15, transpose=0):
    """pattern: [(beat_offset, dur or None(=to next)), ...] ; plays the chord's bass note (fifth when offset marked by negative dur)"""
    for i, sym in enumerate(chords):
        if sym in ('', '-'):
            continue
        r, notes, b = chord(sym, octave)
        for k, (off, d) in enumerate(pattern):
            m = b
            if isinstance(d, tuple):
                d, kind = d
                if kind == 5:
                    m = b + 7
                elif kind == 8:
                    m = b + 12
            if d is None:
                d = (pattern[k + 1][0] if k + 1 < len(pattern) else beats_per_bar) - off
            x = INSTR[inst](hz(m + transpose), d * trk.spb * 0.95, vel)
            trk.place(x, start_beat + i * beats_per_bar + off, 0.0, rev, gain)


def perc(trk, fn, beats, pan=0.0, rev=0.2, gain=1.0, **kw):
    for b in beats:
        trk.place(fn(**kw), b, pan, rev, gain, human=0.003)


def finish(trk, rev_gain=1.0, peak=0.89, drive=1.05):
    return master(trk.mix(rev_gain), peak, drive)


# ================================================================ tracks
def t_title():
    bpm, bar = 76, 3
    T_ = Track(bpm, 32 * bar, rt60=3.0)
    ch = LEIT_CH_A + LEIT_CH_B
    # section 1: music box carries the song, harp underneath
    melody(T_, 'musicbox', LEIT_A + ' | ' + LEIT_B, 0, octave_shift=1, vel=0.85, pan=0.1, rev=0.45)
    arp(T_, 'harp', ch, 0, bar, [0, 1, 2, 3, 2, 1], 0.5, octave=3, vel=0.55, pan=-0.25, rev=0.4)
    pads(T_, 'pad', ch, 0, bar, octave=3, vel=0.45, rev=0.6, gain=0.7)
    basses(T_, 'bass', ch, 0, bar, ((0, 3),), octave=3, vel=0.55, gain=0.8)
    # section 2: flute takes the song, music box answers high
    melody(T_, 'flute', LEIT_A + ' | ' + LEIT_B, 48, octave_shift=1, vel=0.8, pan=-0.05, rev=0.45)
    arp(T_, 'harp', ch, 48, bar, [0, 1, 2, 3, 4, 3], 0.5, octave=3, vel=0.6, pan=-0.25, rev=0.4)
    arp(T_, 'musicbox', ch, 48, bar, [None, None, 4, None, 5, None], 0.5, octave=4, vel=0.35, pan=0.35, rev=0.5)
    pads(T_, 'strings', ch, 48, bar, octave=3, vel=0.5, rev=0.55, gain=0.8)
    basses(T_, 'bass', ch, 48, bar, ((0, 2), (2, (1, 5))), octave=3, vel=0.6, gain=0.8)
    for i in range(8, 16):
        T_.note('glock', ['D6', 'A5', 'B5', 'G5', 'D6', 'A5', 'G5', 'D6'][i - 8], 48 + i * bar, 1, vel=0.3, pan=0.4, rev=0.6)
    return finish(T_)


def t_home():
    bpm, bar = 68, 3
    T_ = Track(bpm, 16 * bar, rt60=2.6)
    ch = LEIT_CH_A + LEIT_CH_B
    melody(T_, 'celesta', LEIT_A + ' | ' + LEIT_B, 0, octave_shift=1, vel=0.7, pan=0.15, rev=0.45)
    arp(T_, 'musicbox', ch, 0, bar, [0, 2, 3, 2, 4, 2], 0.5, octave=4, vel=0.3, pan=-0.3, rev=0.5)
    pads(T_, 'pad', ch, 0, bar, octave=3, vel=0.4, rev=0.6, gain=0.6)
    basses(T_, 'pbass', ch, 0, bar, ((0, 3),), octave=3, vel=0.45, gain=0.7)
    return finish(T_)


def t_night():
    # prologue: B minor, felt piano, sparse and tender
    bpm, bar = 58, 3
    T_ = Track(bpm, 16 * bar, rt60=3.2, damp=5000)
    mel = "F#4:2 D4 | C#4:2 B3 | C#4 D4 F#4 | G4:3 | F#4:2 D4 | C#4:2 B3 | G3 B3 C#4 | B3:3 | " \
          "D4 F#4 B4 | A4:2 G4 | F#4 G4 A4 | B4:2 F#4 | G4:2 E4 | F#4:2 D4 | C#4 D4 C#4 | B3:3"
    ch = ['Bm', 'F#/A#', 'G', 'Em', 'Bm', 'F#', 'Em', 'Bm', 'Bm', 'D', 'D', 'Bm', 'Em', 'Bm/D', 'F#', 'Bm']
    melody(T_, 'piano', mel, 0, octave_shift=1, vel=0.62, pan=0.1, rev=0.45)
    arp(T_, 'piano', ch, 0, bar, [0, 1, 2], 1, octave=3, vel=0.32, pan=-0.15, rev=0.45, dur=2.5)
    pads(T_, 'pad', ch, 0, bar, octave=3, vel=0.32, rev=0.7, gain=0.55, bright=6)
    T_.note('bell', 'B2', 0, 3, vel=0.18, rev=0.8)
    T_.note('bell', 'F#2', 24, 3, vel=0.14, rev=0.8)
    return finish(T_, peak=0.8)


def t_bandi():
    # Bandi's theme: F major, 6/8 (counted in eighths)
    bpm, bar = 210, 6
    T_ = Track(bpm, 16 * bar, rt60=1.8)
    m1 = "C5 A4 C5 F5:2 E5 | D5 C5 A4 C5:3 | Bb4 D5 F5 A5:2 G5 | F5 E5 D5 C5:3 | C5 A4 C5 F5:2 G5 | A5:2 G5 F5 E5 D5 | C5 D5 E5 F5:2 C5 | F5:6"
    ch = ['F', 'Dm', 'Bb', 'C', 'F', 'C', 'C7', 'F'] * 2
    melody(T_, 'glock', m1, 0, vel=0.75, pan=0.2, rev=0.3)
    melody(T_, 'flute', m1, 48, vel=0.65, pan=-0.1, rev=0.35, legato=0.8)
    melody(T_, 'glock', m1, 48, octave_shift=1, vel=0.3, pan=0.3, rev=0.3)
    arp(T_, 'pluck', ch, 0, bar, [None, 2, 3, None, 2, 4], 1, octave=4, vel=0.45, pan=-0.3, rev=0.25)
    basses(T_, 'pbass', ch, 0, bar, ((0, 2), (3, (2, 5))), octave=3, vel=0.6)
    perc(T_, shaker, [b for b in range(0, 96) if b % 3 == 2], pan=0.3, gain=0.6)
    return finish(T_)


VIL_A = "D5:2 B4 G4 | A4:3 B4 | C5:2 E5 D5 | B4:4 | D5:2 B4 G4 | A4:2 B4 A4 | G4 A4 B4 E4 | D4:4"
VIL_B = "E4 G4 B4:2 | A4 G4 F#4:2 | G4 B4 D5:2 | C5 B4 A4:2 | B4:2 G4 E4 | F#4 A4 D5 C5 | B4 A4 G4 F#4 | G4:4"
VIL_CH_A = ['G', 'D', 'C', 'Em', 'G', 'D', 'C', 'D']
VIL_CH_B = ['Em', 'D', 'G', 'Am', 'Em', 'D', 'C', 'G']


def t_village(stem=None):
    bpm, bar = 88, 4
    T_ = Track(bpm, 24 * bar, rt60=2.3)
    ch = VIL_CH_A + VIL_CH_B + VIL_CH_A
    if stem is None:
        melody(T_, 'flute', VIL_A + ' | ' + VIL_B, 0, vel=0.75, pan=-0.05, rev=0.35)
        melody(T_, 'musicbox', VIL_A, 64, octave_shift=1, vel=0.6, pan=0.15, rev=0.45)
        arp(T_, 'harp', ch, 0, bar, [0, 1, 2, 1, 3, 1, 2, 1], 0.5, octave=3, vel=0.5, pan=-0.3, rev=0.35)
        pads(T_, 'pad', ch, 0, bar, octave=3, vel=0.35, rev=0.55, gain=0.6)
        basses(T_, 'pbass', ch, 0, bar, ((0, 2), (2, (2, 5))), octave=3, vel=0.6)
        # the frozen clock: tick-tock that sometimes holds its breath
        for b in range(0, 96):
            if (b // 4) % 4 == 3 and b % 4 >= 2:
                continue
            T_.place(tick(3400 if b % 2 == 0 else 2600, vel=0.45), b, 0.45, 0.25, 1.0, human=0.0)
        return finish(T_)
    if stem == 1:   # music box countermelody (offbeats, high)
        arp(T_, 'musicbox', ch, 0, bar, [None, 4, None, 3, None, 5, None, 3], 0.5, octave=4, vel=0.42, pan=0.35, rev=0.5)
    elif stem == 2:  # pizzicato strings
        arp(T_, 'pluck', ch, 0, bar, [None, 2, None, 3, None, 2, None, 4], 0.5, octave=3, vel=0.5, pan=-0.35, rev=0.3)
    elif stem == 3:  # glockenspiel sparkles
        for i, sym in enumerate(ch):
            if i % 2 == 1:
                v, _ = voicing(sym, 5)
                for k, idx in enumerate([2, 3, 4]):
                    T_.note('glock', v[idx], i * bar + 2 + k * 0.5, 0.5, vel=0.35, pan=0.5, rev=0.5)
    return finish(T_, peak=0.7)


FOR_A = "D4:2 F4 G4 | A4:3 C5 | B4:2 A4 G4 | A4:4 | F4:2 G4 A4 | C5:2 B4 G4 | A4 G4 F4 E4 | D4:4"
FOR_B = "A4:2 C5 D5 | E5:3 D5 | C5:2 B4 A4 | B4:4 | G4:2 A4 B4 | C5 D5 E5 C5 | D5 C5 B4 G4 | A4:4"
FOR_CH = ['Dm', 'Am', 'G', 'Am', 'F', 'C', 'G', 'Dm']


def t_forest(stem=None):
    bpm, bar = 80, 4
    T_ = Track(bpm, 24 * bar, rt60=2.8, damp=5200)
    ch = ['Dm', 'Dm', 'C', 'Dm'] + FOR_CH + ['Dm', 'G', 'Am', 'Dm', 'F', 'C', 'G', 'Am'] + ['Dm', 'C', 'G', 'Dm']
    ch = ch[:24]
    if stem is None:
        arp(T_, 'marimba', ch, 0, bar, [0, 2, 1, 3, 0, 2, 1, 2], 0.5, octave=3, vel=0.5, pan=0.25, rev=0.35)
        melody(T_, 'clarinet', FOR_A, 16, vel=0.7, pan=-0.15, rev=0.4)
        melody(T_, 'flute', FOR_B, 48, vel=0.65, pan=-0.05, rev=0.45)
        for b in range(0, 96, 8):
            T_.note('pad', 'D3', b, 8, vel=0.35, rev=0.6, gain=0.7)
            T_.note('pad', 'A3', b, 8, vel=0.25, rev=0.6, gain=0.7)
        T_.place(wind(T_.L / SR, vel=0.35), 0, 0.0, 0.4, 1.0, human=0.0)
        basses(T_, 'bass', ch, 0, bar, ((0, 3), (3, (1, 5))), octave=3, vel=0.45, gain=0.9)
        return finish(T_)
    if stem == 1:
        arp(T_, 'pluck', ch, 0, bar, [0, None, None, 2, None, 1, None, None], 0.5, octave=2, vel=0.55, pan=-0.3, rev=0.3)
    elif stem == 2:
        line = "r:16 | " + " | ".join(["A5:2 F5 E5 | D5:4", "C5:2 E5 G5 | A5:4", "r:4 | D5 E5 F5 A5", "G5:2 E5:2 | D5:4"]) + " | r:4 | " + \
               " | ".join(["F5:2 A5:2 | G5:4", "E5 D5 C5 D5 | A4:4", "r:8"])
        melody(T_, 'celesta', line, 0, vel=0.45, pan=0.4, rev=0.5)
    elif stem == 3:
        perc(T_, shaker, [b * 0.5 for b in range(192) if b % 2 == 1], pan=0.3, gain=0.8)
        for b in range(0, 96, 2):
            T_.place(tick(2200, vel=0.35), b + 1.5, -0.4, 0.3)
    return finish(T_, peak=0.7)


TOW_A = "A4 C5 E5:2 | D5 C5 B4:2 | C5 B4 A4 G#4 | A4:4 | E5:2 F5 E5 | D5:2 C5 B4 | C5 D5 E5 G#4 | A4:4"
TOW_B = "F4 A4 C5:2 | E5:2 D5 C5 | B4 C5 D5:2 | E5:4 | D5 C5 B4 A4 | G#4 A4 B4:2 | C5 B4 A4 G#4 | A4:4"
TOW_CH = ['Am', 'G', 'E', 'Am', 'C', 'G', 'E', 'Am', 'F', 'C', 'G', 'Am', 'Dm', 'E', 'Am', 'E']


def t_tower(stem=None):
    bpm, bar = 96, 4
    T_ = Track(bpm, 24 * bar, rt60=2.4)
    ch = ['Am', 'Am', 'F', 'E'] + TOW_CH + ['Am', 'F', 'Dm', 'E']
    if stem is None:
        arp(T_, 'pluck', ch, 0, bar, [0, 1, 2, 3, 2, 1, 0, 1], 0.5, octave=3, vel=0.5, pan=-0.25, rev=0.3)
        melody(T_, 'celesta', TOW_A, 16, vel=0.7, pan=0.2, rev=0.4)
        melody(T_, 'flute', TOW_B, 48, vel=0.65, pan=-0.05, rev=0.4)
        melody(T_, 'celesta', TOW_B, 48, octave_shift=1, vel=0.3, pan=0.35, rev=0.45)
        pads(T_, 'strings', ch, 0, bar, octave=3, vel=0.45, rev=0.5, gain=0.75)
        basses(T_, 'bass', ch, 0, bar, ((0, 2), (2, 2)), octave=3, vel=0.5)
        for b in range(0, 192):
            T_.place(tick(4200 if b % 2 == 0 else 3000, vel=0.35 if b % 2 else 0.45), b * 0.5, 0.4, 0.2, 1.0, human=0.0)
        for b in range(0, 96, 2):
            T_.place(tick(900, 0.05, vel=0.6), b, -0.2, 0.2, 1.0, human=0.0)
        return finish(T_)
    if stem == 1:
        arp(T_, 'pluck', ch, 0, bar, [4, 3, 5, 3, 4, 2, 3, 2], 0.5, octave=4, vel=0.35, pan=0.4, rev=0.35)
    elif stem == 2:
        for i, sym in enumerate(ch):
            if i % 2 == 0:
                r, notes, b = chord(sym, 5)
                T_.note('tubular', notes[0], i * bar, 4, vel=0.5, pan=-0.3, rev=0.5)
    elif stem == 3:
        basses(T_, 'pbass', ch, 0, bar, ((0, 1), (1.5, (0.5, 8)), (2, 1), (3, (1, 5))), octave=3, vel=0.55)
    return finish(T_, peak=0.7)


def t_boss():
    bpm, bar = 136, 4
    T_ = Track(bpm, 24 * bar, rt60=1.9)
    prog = ['Dm', 'Dm', 'Bb', 'Bb', 'Gm', 'Gm', 'A', 'A'] * 3
    # driving low strings ostinato
    for i, sym in enumerate(prog):
        r, notes, b = chord(sym, 3)
        for k in range(8):
            m = b + (12 if k in (2, 6) else 0)
            x = strings(hz(m), 0.45 * T_.spb, 0.7 if k % 2 == 0 else 0.55, attack=0.01, release=0.08)
            T_.place(x, i * bar + k * 0.5, -0.2, 0.2, 1.0, human=0.002)
    pads(T_, 'strings', prog, 0, bar, octave=4, vel=0.4, rev=0.4, gain=0.8)
    # leitmotif, minor, brassy strings
    mel = "A4:2 F4 E4 | D4:2 E4 F4 | A4:2 Bb4 A4 | G4:4 | A4:2 F4 E4 | D4:2 C#4 D4 | E4 F4 G4 E4 | A4:4"
    melody(T_, 'strings', mel, 32, octave_shift=1, vel=0.85, pan=0.1, rev=0.35, attack=0.04, release=0.2)
    melody(T_, 'flute', mel, 64, octave_shift=1, vel=0.7, pan=-0.1, rev=0.35)
    pads(T_, 'choir', prog[16:], 64, bar, octave=4, vel=0.6, rev=0.5)
    # percussion
    for i in range(24):
        base = i * bar
        T_.place(timpani(73 if prog[i][0] == 'D' else 58 if prog[i][0] == 'B' else 49 if prog[i][0] == 'G' else 55, vel=0.8), base, 0, 0.3)
        T_.place(kick(0.7), base + 2.5, 0, 0.1)
        T_.place(tom(140, 0.5), base + 3.5, 0.3, 0.25)
        if i % 4 == 3:
            for k, f in enumerate((180, 150, 120, 100)):
                T_.place(tom(f, 0.55), base + 2 + k * 0.5, -0.3 + k * 0.2, 0.25)
        T_.place(snare(0.25), base + 1, 0.1, 0.3)
        T_.place(snare(0.25), base + 3, 0.1, 0.3)
    for i in range(0, 24, 4):
        T_.note('tubular', 'D5', i * bar, 4, vel=0.4, pan=0.4, rev=0.5)
    for b in range(0, 96):
        T_.place(tick(3800, vel=0.25), b + 0.5, 0.5, 0.2, 1.0, human=0.0)
    return finish(T_, drive=1.3)


def t_final():
    bpm, bar = 112, 4
    T_ = Track(bpm, 32 * bar, rt60=2.6)
    prog = ['Dm', 'Bb', 'Gm', 'A', 'Dm', 'Bb', 'C', 'A'] * 2 + ['F', 'C', 'Dm', 'Bb', 'Gm', 'Dm/F', 'Eb', 'A'] + ['Bb', 'C', 'Dm', 'A', 'Bb', 'C', 'A', 'A']
    pads(T_, 'choir', prog, 0, bar, octave=4, vel=0.55, rev=0.55)
    pads(T_, 'strings', prog, 0, bar, octave=3, vel=0.45, rev=0.45, gain=0.8)
    for i, sym in enumerate(prog):
        r, notes, b = chord(sym, 3)
        for k in range(8):
            x = strings(hz(b + (12 if k % 4 == 2 else 0)), 0.45 * T_.spb, 0.6, attack=0.01, release=0.08)
            T_.place(x, i * bar + k * 0.5, -0.25, 0.2, 1.0, human=0.002)
        T_.place(timpani(73 if sym[0] == 'D' else 58 if sym[0] == 'B' else 65 if sym[0] == 'C' else 55, vel=0.75), i * bar, 0, 0.3)
        if i % 2 == 1:
            T_.place(timpani(55, vel=0.5), i * bar + 3, 0, 0.3)
    m4 = "A4:2 F4 E4 | D4:2 E4 F4 | G4:2 A4 Bb4 | A4:4 | A4:2 F4 E4 | D4:2 E4 F4 | E4 F4 G4 E4 | C#4:4"
    m4b = "F4 A4 C5:2 | E5:2 D5 C5 | A4 Bb4 C5:2 | D5:4 | Bb4:2 G4 Bb4 | A4:2 F4 A4 | G4 A4 Bb4 G4 | A4:4"
    melody(T_, 'strings', m4 + ' | ' + m4, 0, octave_shift=1, vel=0.8, pan=0.1, rev=0.35, attack=0.05)
    melody(T_, 'flute', m4b, 64, octave_shift=1, vel=0.75, pan=-0.1, rev=0.4)
    melody(T_, 'glock', m4b, 64, octave_shift=1, vel=0.3, pan=0.4, rev=0.4)
    melody(T_, 'strings', "D5:4 | C5:4 | D5:4 | E5:4 | F5:4 | G5:4 | E5:4 | C#5:4", 96, vel=0.7, pan=0.1, rev=0.4)
    for b in range(0, 128):
        T_.place(tick(3600 if b % 2 == 0 else 2700, vel=0.3), b, 0.45, 0.2, 1.0, human=0.0)
    for i in range(0, 32, 4):
        T_.note('bell', 'D3', i * bar, 4, vel=0.25, rev=0.6)
    return finish(T_, drive=1.25)


def t_memory():
    bpm, bar = 64, 3
    T_ = Track(bpm, 16 * bar, rt60=3.0, damp=5500)
    ch = LEIT_CH_A + LEIT_CH_B
    melody(T_, 'piano', LEIT_A + ' | ' + LEIT_B, 0, octave_shift=1, vel=0.65, pan=0.1, rev=0.45)
    arp(T_, 'piano', ch, 0, bar, [0, 1, 2, 3, 2, 1], 0.5, octave=3, vel=0.28, pan=-0.15, rev=0.45)
    pads(T_, 'strings', ch, 0, bar, octave=3, vel=0.35, rev=0.6, gain=0.6)
    melody(T_, 'musicbox', LEIT_B, 24, octave_shift=2, vel=0.25, pan=0.4, rev=0.6)
    return finish(T_, peak=0.82)


def t_ending():
    bpm, bar = 72, 3
    T_ = Track(bpm, 48 * bar, rt60=3.0)
    ch = LEIT_CH_A + LEIT_CH_B
    song = LEIT_A + ' | ' + LEIT_B
    # 1-16: piano alone, then strings join
    melody(T_, 'piano', song, 0, octave_shift=1, vel=0.62, pan=0.1, rev=0.45)
    arp(T_, 'piano', ch, 0, bar, [0, 1, 2, 3, 2, 1], 0.5, octave=3, vel=0.28, pan=-0.1, rev=0.45)
    pads(T_, 'strings', ch[8:], 24, bar, octave=3, vel=0.35, rev=0.6, gain=0.6)
    # 17-32: full ensemble
    melody(T_, 'flute', song, 48, octave_shift=1, vel=0.8, pan=-0.05, rev=0.4)
    melody(T_, 'musicbox', song, 48, octave_shift=2, vel=0.3, pan=0.35, rev=0.5)
    arp(T_, 'harp', ch, 48, bar, [0, 1, 2, 3, 4, 3], 0.5, octave=3, vel=0.55, pan=-0.3, rev=0.4)
    pads(T_, 'strings', ch, 48, bar, octave=3, vel=0.5, rev=0.5, gain=0.85)
    basses(T_, 'bass', ch, 48, bar, ((0, 2), (2, (1, 5))), octave=3, vel=0.6)
    # 33-48: up a step into E major, choir and bells — the sun is up
    melody(T_, 'strings', song, 96, octave_shift=1, vel=0.75, pan=0.05, rev=0.4, transpose=2, attack=0.1)
    melody(T_, 'glock', song, 96, octave_shift=1, vel=0.35, pan=0.4, rev=0.5, transpose=2)
    arp(T_, 'harp', ch, 96, bar, [0, 1, 2, 3, 4, 5], 0.5, octave=3, vel=0.55, pan=-0.3, rev=0.4, transpose=2)
    pads(T_, 'choir', ch, 96, bar, octave=4, vel=0.45, rev=0.55, transpose=2)
    basses(T_, 'bass', ch, 96, bar, ((0, 2), (2, (1, 5))), octave=3, vel=0.6, transpose=2)
    for i in range(32, 48, 2):
        T_.note('tubular', tr('D5', 2) if i % 4 == 0 else tr('A4', 2), i * bar, 3, vel=0.35, pan=0.3, rev=0.6)
    return finish(T_)


def s_solve():
    T_ = Track(120, 8, rt60=2.0)
    for k, n in enumerate(['D4', 'F#4', 'A4', 'D5', 'E5', 'F#5', 'A5', 'D6']):
        T_.note('harp', n, k * 0.15, 1.5, vel=0.6, pan=-0.3 + k * 0.08, rev=0.4)
    for n in ['D5', 'F#5', 'A5', 'E6']:
        T_.note('glock', n, 1.3, 2, vel=0.4, pan=0.2, rev=0.5)
    return finish(T_)


def s_card():
    T_ = Track(60, 6, rt60=3.0)
    for k, n in enumerate(['D4', 'A4', 'D5', 'F#5', 'A5']):
        T_.note('tubular' if k < 2 else 'glock', n, k * 0.12, 3, vel=0.45, pan=-0.3 + k * 0.15, rev=0.6)
    T_.place(swell(1.2, 0.6), 0, 0, 0.5)
    return finish(T_, peak=0.7)


TRACKS = {
    'title': (t_title, 0), 'home': (t_home, 0), 'night': (t_night, 0), 'bandi': (t_bandi, 0), 'village': (t_village, 3),
    'forest': (t_forest, 3), 'tower': (t_tower, 3), 'boss': (t_boss, 0), 'final': (t_final, 0), 'memory': (t_memory, 0),
    'ending': (t_ending, 0),
}
# playback gains, loudness-matched with ffmpeg's EBU R128 meter (track LUFS + 20*log10(gain)):
# gameplay tracks about -14.5 LUFS before the music volume setting, gentle scenes (night, memory) -15,
# title/boss/ending a little louder. Stems are scaled with their track so two echo layers stay below about -11.5.
GAIN = {'title': 0.55, 'home': 0.6, 'night': 0.72, 'bandi': 0.6, 'village': 0.62, 'forest': 0.64, 'tower': 0.72, 'boss': 0.76, 'final': 0.9, 'memory': 0.72, 'ending': 0.71}
STEM_GAIN = {'village': 0.66, 'forest': 0.68, 'tower': 0.77}


def apply_gains():
    # rewrite only the playback gains in the manifest (no re-render)
    man_path = os.path.join(OUT, 'manifest.json')
    man = json.load(open(man_path))
    for key in TRACKS:
        if key in man:
            man[key]['gain'] = GAIN.get(key, 0.85)
            if 'stems' in man[key]:
                man[key]['stemGain'] = STEM_GAIN.get(key, 0.85)
    json.dump(man, open(man_path, 'w'), indent=1)
    import sfx
    sfx.write_manifest_js()


def build(only=None):
    os.makedirs(OUT, exist_ok=True)
    man_path = os.path.join(OUT, 'manifest.json')
    man = json.load(open(man_path)) if os.path.exists(man_path) else {}
    for key, (fn, nstems) in TRACKS.items():
        if only and key not in only:
            continue
        t0 = time.time()
        RNG.bit_generator.state = np.random.default_rng(sum(ord(c) * (i + 7) for i, c in enumerate(key))).bit_generator.state
        x = fn() if nstems == 0 else fn(None)
        ls, le = export_loop(x, os.path.join(OUT, f'{key}.mp3'), kbps=96)
        entry = {'url': f'assets/audio/{key}.mp3', 'loopStart': ls, 'loopEnd': le, 'gain': GAIN.get(key, 0.85)}
        if nstems:
            entry['stems'] = []
            for s in range(1, nstems + 1):
                y = fn(s)
                export_loop(y, os.path.join(OUT, f'{key}_s{s}.mp3'), kbps=64)
                entry['stems'].append(f'assets/audio/{key}_s{s}.mp3')
            entry['stemGain'] = STEM_GAIN.get(key, 0.85)
        man[key] = entry
        print(f'{key}: {le - ls:.1f}s, {time.time() - t0:.1f}s render')
    for key, fn in (('solve', s_solve), ('card', s_card)):
        if only and key not in only:
            continue
        x = fn()
        write_mp3(x, os.path.join(OUT, f'sfx_{key}.mp3'), 96)
    json.dump(man, open(man_path, 'w'), indent=1)
    import sfx
    sfx.write_manifest_js()


if __name__ == '__main__':
    if sys.argv[1:] == ['--gains']:
        apply_gains()
    else:
        build(sys.argv[1:] or None)
