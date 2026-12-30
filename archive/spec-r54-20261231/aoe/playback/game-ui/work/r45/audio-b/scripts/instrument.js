
(() => {
  if (window.__R44_INST__) return;
  const I = window.__R44_INST__ = { taps: [], errors: [], gains: 0, started: 0 };
  const OAC = window.AudioContext; I.hasOAC = typeof OAC === 'function';
  const oobs = BaseAudioContext.prototype.createBufferSource;
  const oos = BaseAudioContext.prototype.createScriptProcessor;
  const ooconn = AudioNode.prototype.connect;
  const oostart = AudioBufferSourceNode.prototype.start;
  BaseAudioContext.prototype.createBufferSource = function () { const s = oobs.call(this); I.baseSources = I.baseSources || []; I.baseSources.push(s); return s; };
  AudioBufferSourceNode.prototype.start = function (...a) { I.started++; return oostart.apply(this, a); };
  const tapTargets = new WeakSet();
  const ctxTag = new WeakMap(); let ctxSeq = 0;
  AudioNode.prototype.connect = function (dest, ...rest) {
    try {
      if (dest && this.context && dest === this.context.destination && this.context instanceof AudioContext && !tapTargets.has(this)) {
        const ctx = this.context;
        if (!ctxTag.has(ctx)) ctxTag.set(ctx, ctxSeq++);
        const tap = oos.call(ctx, 4096, 2, 2);
        tapTargets.add(tap);
        const rec = { id: I.taps.length, ctxTag: ctxTag.get(ctx), ctxSampleRate: ctx.sampleRate, from: (this.constructor && this.constructor.name) || '?', chunks: [], peak: 0, signalChunks: 0, sumSq: 0, sumN: 0, openedAt: performance.now(), closed: false };
        I.taps.push(rec);
        tap.onaudioprocess = (ev) => {
          if (rec.closed) return;
          const ib = ev.inputBuffer, ob = ev.outputBuffer;
          let sum = 0, peak = 0, n = 0;
          for (let c = 0; c < ib.numberOfChannels; c++) {
            const d = ib.getChannelData(c);
            for (let i = 0; i < d.length; i++) { const v = d[i]; sum += v * v; if (Math.abs(v) > peak) peak = Math.abs(v); n++; }
          }
          const rms = Math.sqrt(sum / Math.max(1, n));
          rec.chunks.push({ at: ctx.currentTime, rms, peak });
          if (rms > 1e-7) { rec.signalChunks++; rec.sumSq += rms * rms; rec.sumN++; }
          if (peak > rec.peak) rec.peak = peak;
          // pass silence onward: the tap is passive; original signal already goes direct to destination
          for (let c = 0; c < ob.numberOfChannels; c++) ob.getChannelData(c).fill(0);
        };
        const zero = oos === undefined ? null : ctx.createGain(); zero.gain.value = 0; tapTargets.add(zero);
        ooconn.call(this, tap); ooconn.call(tap, zero); ooconn.call(zero, dest);
      }
    } catch (e) { I.errors.push('tap: ' + (e && e.message || e)); }
    return ooconn.call(this, dest, ...rest);
  };
  window.__R44_TAP__ = (id) => {
    const t = I.taps[id]; if (!t) return null;
    const c = t.chunks;
    return { id, from: t.from, ctxTag: t.ctxTag, sampleRate: t.ctxSampleRate, chunks: c.length, signalChunks: t.signalChunks, rms: t.sumN ? Math.sqrt(t.sumSq / t.sumN) : 0, peak: t.peak, rmsDb: t.sumN ? 20 * Math.log10(Math.sqrt(t.sumSq / t.sumN)) : null, peakDb: t.peak ? 20 * Math.log10(t.peak) : null, firstAt: c.length ? c[0].at : null, lastAt: c.length ? c[c.length - 1].at : null, openedAt: t.openedAt };
  };
  window.__R44_LAST__ = (id, k) => {
    const t = I.taps[id]; if (!t) return null;
    const c = t.chunks.filter(x => x.rms > 1e-7); const tail = c.slice(-k);
    if (!tail.length) return { k, chunks: c.length, rms: 0, peak: 0, rmsDb: null };
    let s = 0, pk = 0; for (const x of tail) { s += x.rms * x.rms; pk = Math.max(pk, x.peak); }
    const rms = Math.sqrt(s / tail.length);
    return { k: tail.length, chunks: c.length, rms, peak: pk, rmsDb: 20 * Math.log10(rms), peakDb: 20 * Math.log10(pk) };
  };
  window.__R44_TAPS__ = () => I.taps.map((t, i) => window.__R44_TAP__(i));
  window.__R44_TS__ = () => ({ at: performance.now(), ctxs: Array.from(new Set(I.taps.map(t => t.ctx))).map(c => ({ state: c.state, currentTime: c.currentTime, sampleRate: c.sampleRate, baseLatency: c.baseLatency })), started: I.started, gains: I.gains, errors: I.errors });
  window.__R44_CTX__ = () => { const m = window.__R33_MUSIC__, v = window.__VOICE__; return { musicCtx: m && m.audio && m.audio.ctx ? { state: m.audio.ctx.state, currentTime: m.audio.ctx.currentTime, sampleRate: m.audio.ctx.sampleRate } : null, voiceCtx: v && v.audio && v.audio.ctx ? { state: v.audio.ctx.state, currentTime: v.audio.ctx.currentTime } : null }; };
})();
