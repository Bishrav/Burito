export function splitSentences(text, maxBytes = 1200) {
  const sentences = typeof Intl.Segmenter === 'function'
    ? [...new Intl.Segmenter('en', {granularity: 'sentence'}).segment(text)].map(item => item.segment.trim()).filter(Boolean)
    : text.match(/[^.!?]+[.!?]+|[^.!?]+$/gu)?.map(item => item.trim()).filter(Boolean) ?? [];
  const chunks = [];
  for (const sentence of sentences) {
    let chunk = '';
    for (const word of sentence.split(/\s+/u)) {
      if (new TextEncoder().encode(word).length > maxBytes) {
        for (const character of word) {
          if (chunk && new TextEncoder().encode(`${chunk}${character}`).length > maxBytes) {
            chunks.push(chunk);
            chunk = '';
          }
          chunk += character;
        }
        continue;
      }
      const candidate = chunk ? `${chunk} ${word}` : word;
      if (chunk && new TextEncoder().encode(candidate).length > maxBytes) {
        chunks.push(chunk);
        chunk = word;
      } else chunk = candidate;
    }
    if (chunk) chunks.push(chunk);
  }
  return chunks;
}

const SPEECH_PREFERENCE = 'burito-speak-responses';

export function loadSpeechPreference(storage) {
  try {
    return (storage ?? globalThis.localStorage)?.getItem(SPEECH_PREFERENCE) === 'enabled';
  } catch { return false; }
}

export function saveSpeechPreference(enabled, storage) {
  try {
    (storage ?? globalThis.localStorage)?.setItem(SPEECH_PREFERENCE, enabled ? 'enabled' : 'disabled');
  } catch { /* Chat still works without browser storage. */ }
}

export function queueCompletedResponse(player, event, enabled, volume, rate, streamedReply = '', requestId) {
  const reply = typeof event?.reply === 'string' && event.reply.trim() ? event.reply : streamedReply;
  if (event?.type !== 'done' || event.status !== 'completed' || !enabled
      || typeof reply !== 'string' || !reply.trim()) return false;
  return player.speak(reply, volume, rate, requestId ?? event.requestId, 'automatic') !== false;
}

function wavBytes(buffer) {
  if (!(buffer instanceof ArrayBuffer) || buffer.byteLength <= 44) return false;
  const view = new DataView(buffer);
  return String.fromCharCode(...new Uint8Array(buffer, 0, 4)) === 'RIFF'
    && String.fromCharCode(...new Uint8Array(buffer, 8, 4)) === 'WAVE'
    && view.getUint32(4, true) + 8 <= buffer.byteLength;
}

export class SpeechPlayer {
  constructor(fetcher = globalThis.fetch.bind(globalThis)) {
    this.fetcher = fetcher;
    this.queue = [];
    this.context = null;
    this.controller = null;
    this.source = null;
    this.finishPlayback = null;
    this.pumping = false;
    this.stopping = false;
    this.generation = 0;
    this.onError = () => {};
    this.onState = () => {};
    this.onIdle = () => {};
    this.onDiagnostic = () => {};
    this.activeRequestId = null;
    this.activeSource = null;
  }

  diagnostic(stage, requestId, details = {}) {
    this.onDiagnostic({stage, requestId, at: new Date().toISOString(), ...details});
  }

  start(context) {
    this.context = context;
  }

  get active() {
    return (this.pumping && !this.stopping) || this.queue.length > 0;
  }

  speak(text, volume, rate, requestId = globalThis.crypto?.randomUUID?.(), source = 'manual') {
    const sentences = splitSentences(text);
    if (!sentences.length) return false;
    requestId ??= `speech-${Date.now()}-${Math.random().toString(16).slice(2)}`;
    if (volume <= 0) {
      this.onState('muted');
      this.diagnostic('queue.rejected', requestId, {reason: 'muted', source});
      return false;
    }
    this.diagnostic('queue.added', requestId, {source, sentences: sentences.length, queuedBefore: this.queue.length});
    this.queue.push(...sentences.map((sentence, index) => ({sentence, volume, rate, requestId, index, source})));
    if (!this.pumping) void this.drain();
    return true;
  }

  stop() {
    const wasActive = this.active;
    this.diagnostic('playback.stop_requested', this.activeRequestId, {source: this.activeSource,
      wasActive, queued: this.queue.length});
    this.generation++;
    this.queue.length = 0;
    this.stopping = this.pumping;
    this.controller?.abort();
    try { this.source?.stop(); } catch { /* It may have already ended. */ }
    this.finishPlayback?.();
    if (wasActive) {
      this.onState('cancelled');
      this.onIdle('cancelled');
    }
  }

  async drain() {
    this.pumping = true;
    const generation = this.generation;
    let outcome = 'complete';
    try {
      while (this.queue.length && generation === this.generation) {
        const {sentence, volume, rate, requestId, index, source: speechSource} = this.queue.shift();
        this.activeRequestId = requestId;
        this.activeSource = speechSource;
        const controller = new AbortController();
        this.controller = controller;
        this.onState('generating');
        this.diagnostic('synthesis.requested', requestId, {source: speechSource, sentence: index + 1, remaining: this.queue.length,
          audioContextState: this.context?.state ?? 'unavailable'});
        const response = await this.fetcher('/api/synthesize', {
          method: 'POST', headers: {'Content-Type': 'application/json', 'X-Burito-Speech-Request': requestId},
          body: JSON.stringify({text: sentence}), signal: controller.signal,
        });
        this.diagnostic('synthesis.response', requestId, {status: response.status,
          contentType: response.headers?.get('content-type') ?? 'unknown'});
        if (!response.ok) {
          let message = `Speech synthesis failed (HTTP ${response.status}).`;
          try { message = (await response.json()).error || message; } catch { /* Keep the HTTP error. */ }
          throw Error(message);
        }
        this.onState('generated');
        const contentType = response.headers?.get('content-type');
        if (contentType && !contentType.toLowerCase().startsWith('audio/wav')) {
          throw Error(`Speech service returned ${contentType}, not WAV audio.`);
        }
        const bytes = await response.arrayBuffer();
        if (generation !== this.generation || controller.signal.aborted) break;
        if (!wavBytes(bytes)) throw Error('Speech service returned an empty or invalid WAV file.');
        this.diagnostic('wav.validated', requestId, {bytes: bytes.byteLength});
        this.onState('received');
        const buffer = await this.context.decodeAudioData(bytes);
        if (generation !== this.generation || controller.signal.aborted) break;
        if (!buffer?.duration || buffer.duration <= 0) throw Error('Decoded speech audio has no playable duration.');
        const audioDetails = {durationSeconds: Number(buffer.duration.toFixed(3)),
          sampleRate: buffer.sampleRate ?? null, channels: buffer.numberOfChannels ?? null};
        if (typeof buffer.getChannelData === 'function') {
          let peak = 0;
          for (const sample of buffer.getChannelData(0)) peak = Math.max(peak, Math.abs(sample));
          if (peak < 1e-5) throw Error('Decoded speech audio is silent. Check the local voice output.');
          this.onState('decoded', `${buffer.duration.toFixed(1)} s, ${buffer.sampleRate || 'unknown'} Hz, peak ${peak.toFixed(3)}`);
          audioDetails.peak = Number(peak.toFixed(5));
        } else this.onState('decoded', `${buffer.duration.toFixed(1)} s`);
        this.diagnostic('audio.decoded', requestId, audioDetails);
        if (this.context.state === 'suspended') {
          this.diagnostic('audio.resume_requested', requestId, {audioContextState: this.context.state});
          await this.context.resume();
        }
        if (this.context.state && this.context.state !== 'running') {
          throw Error(`Browser audio is ${this.context.state}. Click Test speaker to unlock audio playback.`);
        }
        this.diagnostic('audio.ready', requestId, {audioContextState: this.context.state ?? 'unknown'});
        if (generation !== this.generation) break;
        const source = this.context.createBufferSource();
        const gain = this.context.createGain();
        source.buffer = buffer;
        source.playbackRate.value = rate;
        gain.gain.value = volume;
        source.connect(gain);
        gain.connect(this.context.destination);
        this.source = source;
        await new Promise((resolve, reject) => {
          this.finishPlayback = resolve;
          source.onended = () => {
            this.diagnostic(generation === this.generation ? 'playback.completed' : 'playback.cancelled', requestId);
            resolve();
          };
          try {
            source.start();
            this.diagnostic('playback.started', requestId);
            this.onState('playing');
          } catch (error) { reject(error); }
        });
        this.source = null;
        this.finishPlayback = null;
      }
    } catch (error) {
      if (error.name === 'AbortError') outcome = 'cancelled';
      else {
        outcome = 'error';
        this.diagnostic('playback.failed', this.activeRequestId, {error: error.message});
        this.queue.length = 0;
        this.controller?.abort();
        try { this.source?.stop(); } catch { /* Playback may already be stopped. */ }
        this.onState('failed', error.message);
        this.onError(error);
      }
    } finally {
      this.controller = null;
      this.source = null;
      this.finishPlayback = null;
      this.pumping = false;
      this.stopping = false;
      this.activeRequestId = null;
      this.activeSource = null;
      if (generation === this.generation && !this.queue.length) {
        this.onState(outcome === 'error' ? 'failed' : 'completed');
        this.onIdle(outcome);
      }
      if (this.queue.length) void this.drain();
    }
  }
}
