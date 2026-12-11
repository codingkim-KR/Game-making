/* Keyboard + gamepad (+ touch later) -> per-tick input snapshots.
   Presses are latched until a simulation tick reads them (high refresh displays often
   render frames with no tick in between). */
'use strict';
(function (root) {
  const BC = root.BC;

  const KEYMAP = {
    l: ['KeyA', 'ArrowLeft'], r: ['KeyD', 'ArrowRight'], u: ['KeyW', 'ArrowUp'], d: ['KeyS', 'ArrowDown'],
    jump: ['Space', 'KeyZ'], atk: ['KeyJ', 'KeyX'], heavy: ['KeyK', 'KeyV'], dodge: ['ShiftLeft', 'ShiftRight', 'KeyC'],
    parry: ['KeyL', 'KeyB'], heal: ['KeyF'], s1: ['KeyQ'], s2: ['KeyE'], swap: ['KeyR'], act: ['KeyW', 'ArrowUp', 'KeyG'],
    menu: ['Escape', 'Tab'], ok: ['Enter', 'Space', 'KeyJ', 'KeyX', 'KeyZ'], back: ['Escape', 'Backspace', 'KeyK'],
  };
  // standard gamepad mapping
  const PAD = { jump: [0], dodge: [1], atk: [2], heavy: [3], heal: [4], parry: [5], s1: [6], s2: [7], swap: [8], menu: [9], u: [12], d: [13], l: [14], r: [15], ok: [0], back: [1], act: [12] };

  class Input {
    constructor() {
      this.down = {};          // logical button -> held
      this.pressed = {};       // latched presses (cleared when a tick reads them)
      this.released = {};
      this.codeDown = {};
      this.device = 'kb';
      this.padPrev = {};
      this.uiPressed = {};     // latched for menus (cleared by UI reads)
      const self = this;
      this.onKey = function (e, isDown) {
        let code = e.code;
        if (!code || code === 'Unidentified' || e.keyCode === 229) code = e.code || '';
        if (isDown && self.codeDown[code]) { if (['Space', 'ArrowUp', 'ArrowDown', 'Tab'].includes(code)) e.preventDefault(); return; }
        self.codeDown[code] = isDown;
        let hit = false;
        for (const k in KEYMAP) {
          if (KEYMAP[k].includes(code)) {
            hit = true;
            self.set(k, isDown);
          }
        }
        if (hit) { self.device = 'kb'; if (['Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Tab'].includes(code)) e.preventDefault(); }
      };
      window.addEventListener('keydown', e => this.onKey(e, true));
      window.addEventListener('keyup', e => this.onKey(e, false));
      window.addEventListener('blur', () => { for (const k in this.down) this.set(k, false); this.codeDown = {}; });
    }
    set(k, v) {
      const was = !!this.down[k];
      if (v && !was) { this.pressed[k] = true; this.uiPressed[k] = true; }
      if (!v && was) this.released[k] = true;
      this.down[k] = v;
    }
    pollPad() {
      const pads = navigator.getGamepads ? navigator.getGamepads() : [];
      let pad = null;
      for (const p of pads || []) if (p && p.connected) { pad = p; break; }
      if (!pad) return;
      const st = {};
      for (const k in PAD) st[k] = PAD[k].some(i => pad.buttons[i] && pad.buttons[i].pressed);
      const ax = pad.axes[0] || 0, ay = pad.axes[1] || 0;
      if (ax < -0.45) st.l = true; if (ax > 0.45) st.r = true;
      if (ay < -0.6) { st.u = true; st.act = true; } if (ay > 0.6) st.d = true;
      for (const k in st) {
        const was = !!this.padPrev[k];
        if (st[k] !== was) { this.set(k, st[k] || this.keyHeld(k)); if (st[k]) this.device = 'pad'; }
      }
      this.padPrev = st;
    }
    keyHeld(k) { return (KEYMAP[k] || []).some(c => this.codeDown[c]); }
    // snapshot for one sim tick
    snap() {
      const d = this.down, p = this.pressed, r = this.released;
      const s = {
        l: !!d.l, r: !!d.r, u: !!d.u, d: !!d.d, jump: !!d.jump, heavy: !!d.heavy,
        jumpP: !!p.jump, atkP: !!p.atk, heavyP: !!p.heavy, heavyR: !!r.heavy, dodgeP: !!p.dodge, parryP: !!p.parry,
        healP: !!p.heal, s1P: !!p.s1, s2P: !!p.s2, swapP: !!p.swap, actP: !!p.act,
      };
      this.pressed = {}; this.released = {};
      return s;
    }
    ui(k) { const v = !!this.uiPressed[k]; this.uiPressed[k] = false; return v; }
    clearUi() { this.uiPressed = {}; }
    clearAll() { this.pressed = {}; this.released = {}; this.uiPressed = {}; }
  }
  BC.Input = Input;
  BC.KEYNAME = {
    kb: { jump: 'Space', atk: 'J', heavy: 'K', dodge: 'Shift', parry: 'L', heal: 'F', s1: 'Q', s2: 'E', swap: 'R', act: 'W', menu: 'Esc' },
    pad: { jump: 'Ⓐ', atk: 'Ⓧ', heavy: 'Ⓨ', dodge: 'Ⓑ', parry: 'RB', heal: 'LB', s1: 'LT', s2: 'RT', swap: 'View', act: '↑', menu: 'Menu' },
  };
})(typeof window !== 'undefined' ? window : globalThis);
