// Mesin suara karakter berbasis WebAudio + AudioWorklet (pitch tanpa ubah tempo) + analisis amplitudo bibir
import {VOICES} from './lines.js'
export const subtitle=(v,lang,i)=>(lang==='ja'?VOICES[v]?.ja:VOICES[v]?.lines)?.[i-1]||''

// Algoritma yang sama dengan pitch-worklet.js, dijalankan sekaligus pada seluruh klip
function shiftPitch(ctx, buf, semi) {
  if (Math.abs(semi) < 0.02) return buf;
  const inp = buf.getChannelData(0), res = ctx.createBuffer(1, inp.length, buf.sampleRate), out = res.getChannelData(0);
  const G = 1536, step = (1 - Math.pow(2, semi / 12)) / G;
  for (let i = 0, ph = 0; i < inp.length; i++, ph = (ph + step + 1) % 1) {
    for (let k = 0; k < 2; k++) {
      const p = (ph + k * 0.5) % 1, pos = i - 64 - p * G, j = Math.floor(pos), f = pos - j;
      const a = inp[j] || 0, b = inp[j + 1] || 0;
      out[i] += (a + f * (b - a)) * (0.5 - 0.5 * Math.cos(2 * Math.PI * p));
    }
  }
  return res;
}

export class VoiceEngine {
  constructor() {
    this.ctx = null;
    this.workletOk = false;
    this.cache = new Map();
    this.active = null;
    this.analyser = null;
    this.td = null;
    this.env = 0;
    this.playing = false;
    this.t = 0;
  }

  async ensureCtx() {
    if (!this.ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      this.ctx = new AC();
      this.analyser = this.ctx.createAnalyser();
      this.analyser.fftSize = 256;
      this.td = new Float32Array(this.analyser.fftSize);
      this.analyser.connect(this.ctx.destination);
      try {
        await this.ctx.audioWorklet.addModule(new URL('./pitch-worklet.js', import.meta.url));
        this.workletOk = true;
      } catch (e) {
        console.warn('AudioWorklet fallback:', e);
      }
    }
    if (this.ctx.state === 'suspended') await this.ctx.resume();
    return this.ctx;
  }

  async loadClip(voiceId, lineIdx, lang) {
    const key = `${lang}_${voiceId}_${lineIdx}`;
    if (this.cache.has(key)) return this.cache.get(key);
    const ctx = await this.ensureCtx();
    const res = await fetch(`assets/voice/${key}.wav`);
    if (!res.ok) throw new Error(`Audio hilang: ${key}`);
    const buf = await ctx.decodeAudioData(await res.arrayBuffer());
    this.cache.set(key, buf);
    return buf;
  }

  stop() {
    if (this.active) {
      try { this.active.src.stop(); } catch {}
      this.active.src.disconnect();
      if (this.active.shifter) this.active.shifter.disconnect();
      this.active = null;
    }
    this.playing = false;
    this.env = 0;
  }

  async play(voiceId, lineIdx = 1, { pitch = 0, speed = 1, lang = 'id' } = {}) {
    this.stop();
    const buf = await this.loadClip(voiceId, lineIdx, lang);
    const ctx = await this.ensureCtx();
    const src = ctx.createBufferSource();
    // AudioWorklet hanya ada di localhost/HTTPS. Di HP lewat alamat LAN, nada dihitung dulu di sini.
    const comp = pitch - 12 * Math.log2(Math.max(0.5, speed));
    src.buffer = this.workletOk ? buf : shiftPitch(ctx, buf, comp);
    src.playbackRate.value = speed;

    let shifter = null;
    if (this.workletOk) {
      shifter = new AudioWorkletNode(ctx, 'pitch-shift');
      // Kompensasi pergeseran nada akibat playbackRate agar pitch & tempo benar-benar terpisah
      shifter.parameters.get('semitones').setValueAtTime(comp, ctx.currentTime);
      src.connect(shifter).connect(this.analyser);
    } else {
      src.connect(this.analyser);
    }

    this.active = { src, shifter };
    this.playing = true;
    src.onended = () => {
      if (this.active?.src === src) {
        this.active = null;
        this.playing = false;
      }
    };
    src.start();
  }

  // Kembalikan bukaan mulut (v_aa, v_oh) dari amplitudo RMS audio yang sedang diputar
  mouthLevel(dt = 0.016) {
    this.t += dt;
    if (!this.playing || !this.analyser) {
      this.env *= Math.exp(-dt * 18);
      return this.env > 0.01 ? { v_aa: this.env * 0.7, v_oh: this.env * 0.25 } : null;
    }
    this.analyser.getFloatTimeDomainData(this.td);
    let sum = 0;
    for (let i = 0; i < this.td.length; i++) sum += this.td[i] * this.td[i];
    const rms = Math.sqrt(sum / this.td.length);
    const target = Math.min(1, rms * 5.2);
    const k = target > this.env ? 28 : 14;
    this.env += (target - this.env) * (1 - Math.exp(-dt * k));
    const mod = 0.5 + 0.5 * Math.sin(this.t * 11.5);
    return {
      v_aa: Math.min(0.95, this.env * (0.55 + 0.35 * mod)),
      v_oh: Math.min(0.65, this.env * (0.45 - 0.30 * mod)),
    };
  }
}
