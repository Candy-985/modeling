import type { TimeOfDayKey } from '../types';

type AudioContextCtor = typeof AudioContext;

interface BellPartial {
  ratio: number;
  amplitude: number;
  decay: number;
}

/** 铜钟特征泛音列（含基频低八度 hum、小三度与五度泛音） */
const BELL_PARTIALS: BellPartial[] = [
  { ratio: 0.5, amplitude: 0.34, decay: 11.5 },
  { ratio: 1.0, amplitude: 1.0, decay: 9.5 },
  { ratio: 1.19, amplitude: 0.32, decay: 6.8 },
  { ratio: 1.5, amplitude: 0.4, decay: 6.2 },
  { ratio: 2.0, amplitude: 0.48, decay: 5.0 },
  { ratio: 2.52, amplitude: 0.2, decay: 3.6 },
  { ratio: 2.76, amplitude: 0.15, decay: 3.1 },
  { ratio: 3.01, amplitude: 0.17, decay: 2.7 },
  { ratio: 4.07, amplitude: 0.08, decay: 1.7 },
];

const BASE_CHIME_FREQ = 146.83; // D3，低沉悠远

function getAudioContextCtor(): AudioContextCtor | null {
  if (typeof window === 'undefined') return null;
  const win = window as Window & { webkitAudioContext?: AudioContextCtor };
  return window.AudioContext ?? win.webkitAudioContext ?? null;
}

/**
 * 纯 Web Audio API 程序化声景：零音频文件依赖。
 * - 默认关闭，仅在用户手势触发 setEnabled(true) 时创建并 resume AudioContext；
 * - 滤波粉噪合成山风与夏夜虫鸣，正弦扫频合成鸟鸣，泛音正弦包络合成钟声（带山谷回声）；
 * - 关闭时淡出主增益后停止全部源节点、断开所有节点并关闭 AudioContext，彻底释放资源。
 */
export class AmbientAudio {
  private ctx: AudioContext | null = null;
  private masterGain: GainNode | null = null;
  private birdBus: GainNode | null = null;
  private cricketBus: GainNode | null = null;
  private windFilter: BiquadFilterNode | null = null;
  private echoInput: GainNode | null = null;
  private footstepFilter: BiquadFilterNode | null = null;
  private footstepGain: GainNode | null = null;

  private readonly activeSources = new Set<AudioScheduledSourceNode>();
  private readonly managedNodes = new Set<AudioNode>();
  private readonly nodeCleanupTimers = new Set<number>();

  private birdTimer: number | null = null;
  private chimeTimer: number | null = null;
  private closeTimer: number | null = null;
  private pendingCloseCtx: AudioContext | null = null;

  private enabled = false;
  private disposed = false;
  private timeOfDay: TimeOfDayKey = 'sunset';

  setEnabled(enabled: boolean): void {
    if (this.disposed) return;
    if (!enabled) {
      if (this.enabled || this.ctx) this.teardownGraph(0.25);
      this.enabled = false;
      return;
    }

    // 若上一轮淡出关闭还在等待，先立即释放旧上下文再重建，避免泄漏
    this.flushPendingClose();

    if (this.ctx) {
      this.enabled = true;
      if (this.ctx.state === 'suspended') void this.ctx.resume().catch(() => {});
      return;
    }

    const Ctor = getAudioContextCtor();
    if (!Ctor) return;

    try {
      const ctx = new Ctor();
      this.ctx = ctx;
      this.enabled = true;

      this.buildGraph(ctx);
      if (ctx.state === 'suspended') void ctx.resume().catch(() => {});
      this.applyTimeOfDayMix(true);
      this.scheduleNextBird();
      this.scheduleNextChime();
    } catch {
      this.teardownGraph(0);
      this.enabled = false;
    }
  }

  setTimeOfDay(timeOfDay: TimeOfDayKey): void {
    const changed = this.timeOfDay !== timeOfDay;
    this.timeOfDay = timeOfDay;
    if (!this.ctx || !this.enabled) return;
    this.applyTimeOfDayMix(false);
    if (changed && timeOfDay === 'night') {
      this.triggerBell(0.42); // 入夜轻鸣一声远钟
    }
  }

  /** 手动敲一声翠亨钟（仅在声音开启时发声） */
  playChime(): void {
    if (!this.ctx || !this.enabled || this.disposed) return;
    if (this.ctx.state === 'suspended') void this.ctx.resume().catch(() => {});
    this.triggerBell(0.85);
  }

  playFootstep(sprint: boolean): void {
    const ctx = this.ctx;
    const filter = this.footstepFilter;
    const gain = this.footstepGain?.gain;
    if (!this.enabled || ctx?.state !== 'running' || !filter || !gain) return;

    const now = ctx.currentTime;
    filter.frequency.setValueAtTime((sprint ? 830 : 660) + Math.random() * 120, now);
    filter.frequency.exponentialRampToValueAtTime(280, now + 0.08);
    gain.setValueAtTime(0.0001, now);
    gain.linearRampToValueAtTime(sprint ? 0.12 : 0.088, now + 0.007);
    gain.exponentialRampToValueAtTime(0.0001, now + 0.095);
    gain.setValueAtTime(0, now + 0.10);
  }

  // ---------------------------------------------------------------- 图构建

  private buildGraph(ctx: AudioContext): void {
    const now = ctx.currentTime;

    const master = ctx.createGain();
    master.gain.setValueAtTime(0, now);
    master.gain.linearRampToValueAtTime(0.6, now + 1.6);
    master.connect(ctx.destination);
    this.masterGain = master;
    this.managedNodes.add(master);

    // 山谷回声（反馈延迟 + 低通柔化），供钟声与鸟鸣部分发送
    const echoInput = ctx.createGain();
    echoInput.gain.value = 1;
    const delay = ctx.createDelay(1.5);
    delay.delayTime.value = 0.43;
    const feedback = ctx.createGain();
    feedback.gain.value = 0.34;
    const echoFilter = ctx.createBiquadFilter();
    echoFilter.type = 'lowpass';
    echoFilter.frequency.value = 1650;
    const echoReturn = ctx.createGain();
    echoReturn.gain.value = 0.38;

    echoInput.connect(delay);
    delay.connect(echoFilter);
    echoFilter.connect(feedback);
    feedback.connect(delay);
    echoFilter.connect(echoReturn);
    echoReturn.connect(master);
    this.echoInput = echoInput;
    for (const node of [echoInput, delay, feedback, echoFilter, echoReturn]) this.managedNodes.add(node);

    // 3 秒立体声粉红噪声缓冲（Paul Kellet 滤波），供风声与虫鸣共用
    const noiseBuffer = this.createPinkNoiseBuffer(ctx, 3);

    // 脚步共用一条常驻噪声链，落脚只调增益包络，不创建新的音频节点。
    const footstepSource = ctx.createBufferSource();
    footstepSource.buffer = noiseBuffer;
    footstepSource.loop = true;
    const footstepFilter = ctx.createBiquadFilter();
    footstepFilter.type = 'lowpass';
    footstepFilter.Q.value = 0.65;
    const footstepGain = ctx.createGain();
    footstepGain.gain.value = 0;
    footstepSource.connect(footstepFilter);
    footstepFilter.connect(footstepGain);
    footstepGain.connect(master);
    footstepSource.start(now);
    this.trackPersistentSource(footstepSource);
    this.managedNodes.add(footstepFilter);
    this.managedNodes.add(footstepGain);
    this.footstepFilter = footstepFilter;
    this.footstepGain = footstepGain;

    // 1) 山间微风：循环粉噪 -> 低通 + 慢速 LFO 起伏
    const windSource = ctx.createBufferSource();
    windSource.buffer = noiseBuffer;
    windSource.loop = true;
    const windFilter = ctx.createBiquadFilter();
    windFilter.type = 'lowpass';
    windFilter.frequency.value = 380;
    windFilter.Q.value = 0.6;
    const windGain = ctx.createGain();
    windGain.gain.value = 0.22;

    const windLfo = ctx.createOscillator();
    windLfo.type = 'sine';
    windLfo.frequency.value = 0.075;
    const windLfoDepth = ctx.createGain();
    windLfoDepth.gain.value = 145;
    windLfo.connect(windLfoDepth);
    windLfoDepth.connect(windFilter.frequency);

    windSource.connect(windFilter);
    windFilter.connect(windGain);
    windGain.connect(master);
    windSource.start(now, Math.random() * 2);
    windLfo.start(now);
    this.trackPersistentSource(windSource);
    this.trackPersistentSource(windLfo);
    for (const node of [windFilter, windGain, windLfoDepth]) this.managedNodes.add(node);
    this.windFilter = windFilter;

    // 2) 鸟鸣总线（离散啁啾音符由定时器调度接入）
    const birdBus = ctx.createGain();
    birdBus.gain.value = 0;
    birdBus.connect(master);
    const birdEchoSend = ctx.createGain();
    birdEchoSend.gain.value = 0.3;
    birdBus.connect(birdEchoSend);
    birdEchoSend.connect(echoInput);
    this.birdBus = birdBus;
    this.managedNodes.add(birdBus);
    this.managedNodes.add(birdEchoSend);

    // 3) 夏夜虫鸣：两路窄带通粉噪 + 振翅幅度调制 + 慢速乐句包络，左右声道展开
    const cricketBus = ctx.createGain();
    cricketBus.gain.value = 0;
    cricketBus.connect(master);
    this.cricketBus = cricketBus;
    this.managedNodes.add(cricketBus);

    const cricketVoices = [
      { freq: 4250, amRate: 24.5, phraseRate: 0.37, pan: -0.55, offset: 0.1 },
      { freq: 4620, amRate: 27.2, phraseRate: 0.29, pan: 0.6, offset: 1.7 },
    ];
    for (const voice of cricketVoices) {
      const src = ctx.createBufferSource();
      src.buffer = noiseBuffer;
      src.loop = true;

      const band = ctx.createBiquadFilter();
      band.type = 'bandpass';
      band.frequency.value = voice.freq;
      band.Q.value = 16;

      const amGain = ctx.createGain();
      amGain.gain.value = 0.5;
      const amLfo = ctx.createOscillator();
      amLfo.type = 'sine';
      amLfo.frequency.value = voice.amRate;
      const amDepth = ctx.createGain();
      amDepth.gain.value = 0.5;
      amLfo.connect(amDepth);
      amDepth.connect(amGain.gain);

      const phraseGain = ctx.createGain();
      phraseGain.gain.value = 0.55;
      const phraseLfo = ctx.createOscillator();
      phraseLfo.type = 'sine';
      phraseLfo.frequency.value = voice.phraseRate;
      const phraseDepth = ctx.createGain();
      phraseDepth.gain.value = 0.42;
      phraseLfo.connect(phraseDepth);
      phraseDepth.connect(phraseGain.gain);

      const lowpass = ctx.createBiquadFilter();
      lowpass.type = 'lowpass';
      lowpass.frequency.value = 6200;

      src.connect(band);
      band.connect(amGain);
      amGain.connect(phraseGain);
      phraseGain.connect(lowpass);

      const voiceNodes: AudioNode[] = [band, amGain, amDepth, phraseGain, phraseDepth, lowpass];
      if (typeof ctx.createStereoPanner === 'function') {
        const panner = ctx.createStereoPanner();
        panner.pan.value = voice.pan;
        lowpass.connect(panner);
        panner.connect(cricketBus);
        voiceNodes.push(panner);
      } else {
        lowpass.connect(cricketBus);
      }

      src.start(now, voice.offset);
      amLfo.start(now);
      phraseLfo.start(now);
      this.trackPersistentSource(src);
      this.trackPersistentSource(amLfo);
      this.trackPersistentSource(phraseLfo);
      for (const node of voiceNodes) this.managedNodes.add(node);
    }
  }

  private createPinkNoiseBuffer(ctx: AudioContext, seconds: number): AudioBuffer {
    const length = Math.floor(ctx.sampleRate * seconds);
    const buffer = ctx.createBuffer(2, length, ctx.sampleRate);
    for (let channel = 0; channel < 2; channel += 1) {
      const data = buffer.getChannelData(channel);
      let b0 = 0;
      let b1 = 0;
      let b2 = 0;
      let b3 = 0;
      let b4 = 0;
      let b5 = 0;
      let b6 = 0;
      for (let i = 0; i < length; i += 1) {
        const white = Math.random() * 2 - 1;
        b0 = 0.99886 * b0 + white * 0.0555179;
        b1 = 0.99332 * b1 + white * 0.0750759;
        b2 = 0.969 * b2 + white * 0.153852;
        b3 = 0.8665 * b3 + white * 0.3104856;
        b4 = 0.55 * b4 + white * 0.5329522;
        b5 = -0.7616 * b5 - white * 0.016898;
        data[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + white * 0.5362) * 0.11;
        b6 = white * 0.115926;
      }
    }
    return buffer;
  }

  private trackPersistentSource(source: AudioScheduledSourceNode): void {
    this.activeSources.add(source);
    source.onended = () => {
      this.activeSources.delete(source);
      try {
        source.disconnect();
      } catch {
        // 已断开时忽略
      }
    };
  }

  /** 一次性声源：在自然结束时自动断开自身及下游专属节点 */
  private trackOneShot(source: AudioScheduledSourceNode, extraNodes: AudioNode[]): void {
    this.activeSources.add(source);
    this.managedNodes.add(source);
    for (const node of extraNodes) this.managedNodes.add(node);

    source.onended = () => {
      this.activeSources.delete(source);
      for (const node of [source, ...extraNodes]) {
        try {
          node.disconnect();
        } catch {
          // 已断开时忽略
        }
        this.managedNodes.delete(node);
      }
    };
  }

  // ---------------------------------------------------------------- 调度与合成

  private applyTimeOfDayMix(immediate: boolean): void {
    const ctx = this.ctx;
    if (!ctx) return;
    const now = ctx.currentTime;
    const timeConstant = immediate ? 0.08 : 1.1;

    const birdLevel =
      this.timeOfDay === 'morning'
        ? 0.85
        : this.timeOfDay === 'noon'
          ? 0.55
          : this.timeOfDay === 'sunset'
            ? 0.7
            : 0;
    const cricketLevel =
      this.timeOfDay === 'night' ? 0.24 : this.timeOfDay === 'sunset' ? 0.035 : 0;

    if (this.birdBus) this.birdBus.gain.setTargetAtTime(birdLevel, now, timeConstant);
    if (this.cricketBus) this.cricketBus.gain.setTargetAtTime(cricketLevel, now, timeConstant);
    if (this.windFilter) {
      const windFreq = this.timeOfDay === 'night' ? 300 : this.timeOfDay === 'sunset' ? 390 : 430;
      this.windFilter.frequency.setTargetAtTime(windFreq, now, timeConstant);
    }
  }

  private scheduleNextBird(): void {
    if (this.birdTimer !== null) window.clearTimeout(this.birdTimer);
    const delayMs = 2600 + Math.random() * 5400;
    this.birdTimer = window.setTimeout(() => {
      this.birdTimer = null;
      if (!this.enabled || !this.ctx || this.disposed) return;
      if (this.timeOfDay !== 'night') this.triggerBirdCluster();
      this.scheduleNextBird();
    }, delayMs);
  }

  private triggerBirdCluster(): void {
    const ctx = this.ctx;
    const bus = this.birdBus;
    if (!ctx || !bus) return;

    const notes = 2 + Math.floor(Math.random() * 3);
    const baseFreq = 2350 + Math.random() * 1100;
    const panValue = Math.random() * 1.4 - 0.7;
    let startTime = ctx.currentTime + 0.03;

    for (let i = 0; i < notes; i += 1) {
      const dur = 0.085 + Math.random() * 0.065;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';

      const peakFreq = baseFreq * (0.94 + Math.random() * 0.18);
      osc.frequency.setValueAtTime(peakFreq * 0.78, startTime);
      osc.frequency.exponentialRampToValueAtTime(peakFreq * 1.18, startTime + dur * 0.45);
      osc.frequency.exponentialRampToValueAtTime(peakFreq * 0.88, startTime + dur);

      const peakGain = 0.042 + Math.random() * 0.025;
      gain.gain.setValueAtTime(0.0001, startTime);
      gain.gain.linearRampToValueAtTime(peakGain, startTime + 0.016);
      gain.gain.exponentialRampToValueAtTime(0.0001, startTime + dur);

      osc.connect(gain);
      const nodes: AudioNode[] = [gain];
      if (typeof ctx.createStereoPanner === 'function') {
        const panner = ctx.createStereoPanner();
        panner.pan.value = Math.max(-0.9, Math.min(0.9, panValue + (i - notes / 2) * 0.08));
        gain.connect(panner);
        panner.connect(bus);
        nodes.push(panner);
      } else {
        gain.connect(bus);
      }

      this.trackOneShot(osc, nodes);
      osc.start(startTime);
      osc.stop(startTime + dur + 0.02);
      startTime += dur + 0.055 + Math.random() * 0.05;
    }
  }

  private scheduleNextChime(): void {
    if (this.chimeTimer !== null) window.clearTimeout(this.chimeTimer);
    const delayMs = 25000 + Math.random() * 15000;
    this.chimeTimer = window.setTimeout(() => {
      this.chimeTimer = null;
      if (!this.enabled || !this.ctx || this.disposed) return;
      this.triggerBell(0.7 + Math.random() * 0.25);
      this.scheduleNextChime();
    }, delayMs);
  }

  private triggerBell(strength: number): void {
    const ctx = this.ctx;
    const master = this.masterGain;
    if (!ctx || !master) return;

    const now = ctx.currentTime + 0.02;
    const bellBus = ctx.createGain();
    bellBus.gain.value = 0.28 * strength;
    bellBus.connect(master);

    const extraBusNodes: AudioNode[] = [];
    if (this.echoInput) {
      const echoSend = ctx.createGain();
      echoSend.gain.value = 0.55;
      bellBus.connect(echoSend);
      echoSend.connect(this.echoInput);
      extraBusNodes.push(echoSend);
    }
    this.managedNodes.add(bellBus);
    for (const node of extraBusNodes) this.managedNodes.add(node);

    const releaseBus = () => {
      for (const node of [bellBus, ...extraBusNodes]) {
        try {
          node.disconnect();
        } catch {
          // 已断开时忽略
        }
        this.managedNodes.delete(node);
      }
    };

    let maxEndTime = now;
    const detuneSeed = (Math.random() - 0.5) * 4;

    for (const partial of BELL_PARTIALS) {
      const osc = ctx.createOscillator();
      osc.type = 'sine';
      osc.frequency.value = BASE_CHIME_FREQ * partial.ratio;
      osc.detune.value = detuneSeed + (Math.random() - 0.5) * 2.5;

      const gain = ctx.createGain();
      const peak = Math.max(0.0002, partial.amplitude);
      gain.gain.setValueAtTime(0.0001, now);
      gain.gain.linearRampToValueAtTime(peak, now + 0.018);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + partial.decay);

      osc.connect(gain);
      gain.connect(bellBus);
      this.trackOneShot(osc, [gain]);
      osc.start(now);
      const stopAt = now + partial.decay + 0.05;
      osc.stop(stopAt);
      maxEndTime = Math.max(maxEndTime, stopAt);
    }

    // 敲钟木槌击打的短促瞬态
    const strikeOsc = ctx.createOscillator();
    strikeOsc.type = 'triangle';
    strikeOsc.frequency.setValueAtTime(BASE_CHIME_FREQ * 3.2, now);
    strikeOsc.frequency.exponentialRampToValueAtTime(BASE_CHIME_FREQ * 1.6, now + 0.06);
    const strikeGain = ctx.createGain();
    strikeGain.gain.setValueAtTime(0.0001, now);
    strikeGain.gain.linearRampToValueAtTime(0.16, now + 0.004);
    strikeGain.gain.exponentialRampToValueAtTime(0.0001, now + 0.09);
    strikeOsc.connect(strikeGain);
    strikeGain.connect(bellBus);
    this.trackOneShot(strikeOsc, [strikeGain]);
    strikeOsc.start(now);
    strikeOsc.stop(now + 0.12);

    // 最长泛音衰减结束后释放钟总线与回声发送
    const cleanupDelayMs = Math.max(100, (maxEndTime - ctx.currentTime) * 1000 + 200);
    const timerId = window.setTimeout(() => {
      this.nodeCleanupTimers.delete(timerId);
      releaseBus();
    }, cleanupDelayMs);
    this.nodeCleanupTimers.add(timerId);
  }

  // ---------------------------------------------------------------- 释放

  private clearTimers(): void {
    if (this.birdTimer !== null) {
      window.clearTimeout(this.birdTimer);
      this.birdTimer = null;
    }
    if (this.chimeTimer !== null) {
      window.clearTimeout(this.chimeTimer);
      this.chimeTimer = null;
    }
    for (const timerId of this.nodeCleanupTimers) window.clearTimeout(timerId);
    this.nodeCleanupTimers.clear();
  }

  private disconnectAllNow(ctx: AudioContext): void {
    for (const source of this.activeSources) {
      try {
        source.stop();
      } catch {
        // 已停止时忽略
      }
      try {
        source.disconnect();
      } catch {
        // 忽略
      }
      source.onended = null;
    }
    this.activeSources.clear();

    for (const node of this.managedNodes) {
      try {
        node.disconnect();
      } catch {
        // 忽略
      }
    }
    this.managedNodes.clear();

    if (ctx.state !== 'closed') void ctx.close().catch(() => {});
  }

  private teardownGraph(fadeSeconds: number): void {
    const ctx = this.ctx;
    const master = this.masterGain;
    this.ctx = null;
    this.masterGain = null;
    this.birdBus = null;
    this.cricketBus = null;
    this.windFilter = null;
    this.echoInput = null;
    this.footstepFilter = null;
    this.footstepGain = null;
    this.clearTimers();

    if (!ctx) return;

    this.flushPendingClose();

    if (fadeSeconds > 0 && master) {
      try {
        const now = ctx.currentTime;
        master.gain.cancelScheduledValues(now);
        master.gain.setValueAtTime(master.gain.value, now);
        master.gain.linearRampToValueAtTime(0, now + fadeSeconds);
      } catch {
        // 上下文状态异常时直接关闭
      }
      this.pendingCloseCtx = ctx;
      this.closeTimer = window.setTimeout(() => {
        this.closeTimer = null;
        this.pendingCloseCtx = null;
        this.disconnectAllNow(ctx);
      }, fadeSeconds * 1000 + 30);
    } else {
      this.disconnectAllNow(ctx);
    }
  }

  private flushPendingClose(): void {
    if (this.closeTimer !== null) {
      window.clearTimeout(this.closeTimer);
      this.closeTimer = null;
    }
    if (this.pendingCloseCtx) {
      const stale = this.pendingCloseCtx;
      this.pendingCloseCtx = null;
      this.disconnectAllNow(stale);
    }
  }

  dispose(): void {
    if (this.disposed) return;
    this.disposed = true;
    this.enabled = false;
    this.teardownGraph(0);
    this.flushPendingClose();
  }
}
