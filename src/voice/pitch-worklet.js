// AudioWorkletProcessor: geser nada (pitch) tanpa mengubah tempo dengan dual-tap granular overlap-add
class PitchShiftProcessor extends AudioWorkletProcessor {
  static get parameterDescriptors() {
    return [{ name: 'semitones', defaultValue: 0, minValue: -12, maxValue: 12, automationRate: 'k-rate' }];
  }
  constructor() {
    super();
    this.N = 4096;
    this.MASK = 4095;
    this.G = 1536;
    this.buf = new Float32Array(this.N);
    this.wp = 0;
    this.ph = 0;
  }
  process(inputs, outputs, parameters) {
    const inp = inputs[0]?.[0];
    const out = outputs[0]?.[0];
    if (!out) return true;
    if (!inp) { out.fill(0); return true; }

    const semi = parameters.semitones[0];
    if (Math.abs(semi) < 0.02) {
      out.set(inp);
      for (let i = 0; i < inp.length; i++) {
        this.buf[this.wp] = inp[i];
        this.wp = (this.wp + 1) & this.MASK;
      }
      return true;
    }

    const r = Math.pow(2, semi / 12);
    const step = (1 - r) / this.G;
    const { buf, MASK, G } = this;

    for (let i = 0; i < inp.length; i++) {
      buf[this.wp] = inp[i];
      let sum = 0;
      for (let k = 0; k < 2; k++) {
        const p = (this.ph + k * 0.5) % 1;
        const w = 0.5 - 0.5 * Math.cos(6.28318530718 * p);
        const pos = this.wp - 64 - p * G;
        const idx = Math.floor(pos);
        const frac = pos - idx;
        const s0 = buf[idx & MASK];
        const s1 = buf[(idx + 1) & MASK];
        sum += (s0 + frac * (s1 - s0)) * w;
      }
      out[i] = sum;
      this.wp = (this.wp + 1) & MASK;
      this.ph = (this.ph + step + 1) % 1;
    }
    return true;
  }
}
registerProcessor('pitch-shift', PitchShiftProcessor);
