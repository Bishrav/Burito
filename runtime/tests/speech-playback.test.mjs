import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import {loadSpeechPreference, queueCompletedResponse, saveSpeechPreference, SpeechPlayer, splitSentences} from '../../ui/speech.mjs';

function wav() {
  const bytes = new ArrayBuffer(48);
  const view = new DataView(bytes);
  for (const [offset, value] of [[0, 'RIFF'], [8, 'WAVE']]) {
    for (let i = 0; i < value.length; i++) view.setUint8(offset + i, value.charCodeAt(i));
  }
  view.setUint32(4, bytes.byteLength - 8, true);
  return bytes;
}

function context() {
  const sources = [];
  return {
    sources, destination: {}, state: 'running', decodeAudioData: async () => ({
      duration: 0.01, sampleRate: 22050, getChannelData: () => new Float32Array([0.2, -0.1]),
    }),
    resume: async function () { this.state = 'running'; },
    createBufferSource() {
      const source = {playbackRate: {}, connect() {}, start() { sources.push(this); }, stop() { this.stopped = true; this.onended?.(); }};
      return source;
    },
    createGain() { return {gain: {}, connect() {}}; },
  };
}

test('splits sentence boundaries and keeps speech requests bounded', () => {
  assert.deepEqual(splitSentences('Hello there. How are you?'), ['Hello there.', 'How are you?']);
  assert.ok(splitSentences(`${'word '.repeat(400)}.`, 1200).every(value => Buffer.byteLength(value) <= 1200));
});

test('speech starts unchecked and disabled until configured', async () => {
  const html = await readFile(new URL('../../ui/index.html', import.meta.url), 'utf8');
  const toggle = html.match(/<input id="speak-response"[^>]*>/)?.[0] ?? '';
  assert.match(toggle, /type="checkbox"/);
  assert.match(toggle, /disabled/);
  assert.doesNotMatch(toggle, /checked/);
  assert.match(html, /id="test-speaker"[^>]*>Test speaker/);
});

test('spoken-response preference persists locally but defaults off', () => {
  const values = new Map();
  const storage = {getItem: key => values.get(key), setItem: (key, value) => values.set(key, value)};
  assert.equal(loadSpeechPreference(storage), false);
  saveSpeechPreference(true, storage);
  assert.equal(loadSpeechPreference(storage), true);
  saveSpeechPreference(false, storage);
  assert.equal(loadSpeechPreference(storage), false);
  assert.equal(loadSpeechPreference({getItem() { throw Error('blocked'); }}), false);
});

test('only one nonempty completed assistant response is eligible for speech', () => {
  const replies = [];
  const player = {speak: (text, volume, rate) => replies.push({text, volume, rate})};
  const done = {type: 'done', status: 'completed', reply: 'The final answer.'};
  assert.equal(queueCompletedResponse(player, done, true, 0.8, 1.1), true);
  assert.equal(queueCompletedResponse(player, {...done, status: 'cancelled'}, true, 1, 1), false);
  assert.equal(queueCompletedResponse(player, {...done, reply: ''}, true, 1, 1), false);
  assert.equal(queueCompletedResponse(player, done, false, 1, 1), false);
  assert.deepEqual(replies, [{text: 'The final answer.', volume: 0.8, rate: 1.1}]);
});

test('automatic playback uses visible streamed text when an older backend omits the final reply field', () => {
  const replies = [];
  const player = {speak: (...args) => replies.push(args)};
  assert.equal(queueCompletedResponse(player, {type: 'done', status: 'completed'}, true, 1, 1,
    'The displayed final answer.', 'turn-42'), true);
  assert.deepEqual(replies, [['The displayed final answer.', 1, 1, 'turn-42', 'automatic']]);
});

test('conversation and transcription submission share the completed-response speech path', async () => {
  const source = await readFile(new URL('../../ui/app.js', import.meta.url), 'utf8');
  assert.match(source, /case 'done'/);
  assert.match(source, /queueAutomaticSpeech\(event, payload\.requestId, finalReply\)/);
  assert.match(source, /result\.identityResponse/);
  assert.match(source, /composer\.addEventListener\('submit'/);
  assert.match(source, /transcribeRecording\(blob\)/);
  assert.match(source, /byId\('speak-response'\)\.checked/);
  assert.match(source, /let speechQueued = false/);
  assert.match(source, /if \(!speechQueued\) speechQueued = queueAutomaticSpeech/);
  assert.match(source, /message\.submitted/);
  assert.match(source, /preference\.read/);
  assert.match(source, /completion\.received/);
  assert.match(source, /const replySource = typeof event\.reply/);
  assert.match(source, /reply\.extracted/);
  assert.match(source, /automatic_playback\.evaluated/);
});

test('current console marks a backend without brain readiness as requiring restart', async () => {
  const source = await readFile(new URL('../../ui/app.js', import.meta.url), 'utf8');
  assert.match(source, /hasOwnProperty\.call\(health, 'brainStatus'\)/);
  assert.match(source, /health\.runtimeVersion !== 'string'/);
  assert.match(source, /health\.sourceBuildId !== 'string'/);
  assert.match(source, /Backend is behind the current checkout; restart the Burito server/);
});

test('default fetch keeps the browser Window receiver', async () => {
  const originalFetch = globalThis.fetch;
  let called = false;
  globalThis.fetch = function () {
    assert.equal(this, globalThis);
    called = true;
    return Promise.resolve({ok: true, headers: new Headers({'Content-Type': 'audio/wav'}), arrayBuffer: async () => wav()});
  };
  try {
    const audio = context();
    audio.createBufferSource = () => ({playbackRate: {}, connect() {}, start() { this.onended(); }, stop() {}});
    const player = new SpeechPlayer();
    player.start(audio);
    player.speak('Receiver test.', 1, 1);
    await new Promise(resolve => setTimeout(resolve, 0));
    assert.equal(called, true);
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test('cancellation aborts synthesis, stops current playback, and clears queued sentences', async () => {
  let requests = 0;
  let rejectFetch;
  const player = new SpeechPlayer((_url, options) => {
    requests++;
    return new Promise((resolve, reject) => {
      rejectFetch = reject;
      options.signal.addEventListener('abort', () => reject(Object.assign(Error('aborted'), {name: 'AbortError'})));
    });
  });
  player.start(context());
  player.speak('First. Second. Third.', 1, 1);
  player.stop();
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.equal(requests, 1);
  assert.equal(player.queue.length, 0);
  assert.equal(player.pumping, false);
  void rejectFetch;
});

test('synthesizes and plays each sentence in order', async () => {
  const requests = [];
  const audio = context();
  const player = new SpeechPlayer(async (_url, options) => {
    requests.push(JSON.parse(options.body).text);
    return {ok: true, headers: new Headers({'Content-Type': 'audio/wav'}), arrayBuffer: async () => wav()};
  });
  audio.createBufferSource = function () {
    const source = {playbackRate: {}, connect() {}, start() { this.onended(); }, stop() { this.onended?.(); }};
    audio.sources.push(source);
    return source;
  };
  player.start(audio);
  player.speak('First sentence. Second sentence!', 0.8, 1.1);
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.deepEqual(requests, ['First sentence.', 'Second sentence!']);
  assert.equal(audio.sources.length, 2);
});

test('reports synthesis, receive, decode, playing and software completion states', async () => {
  const states = [];
  const diagnostics = [];
  const audio = context();
  audio.createBufferSource = () => ({playbackRate: {}, connect() {}, start() {
    audio.sources.push(this);
    queueMicrotask(() => this.onended());
  }, stop() {}});
  const player = new SpeechPlayer(async () => ({
    ok: true, headers: new Headers({'Content-Type': 'audio/wav'}), arrayBuffer: async () => wav(),
  }));
  player.start(audio);
  player.onState = state => states.push(state);
  player.onDiagnostic = event => diagnostics.push(event);
  player.speak('Synthetic reply text.', 1, 1, 'turn-42');
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.deepEqual(states, ['generating', 'generated', 'received', 'decoded', 'playing', 'completed']);
  assert.deepEqual(diagnostics.map(event => event.stage), [
    'queue.added', 'synthesis.requested', 'synthesis.response', 'wav.validated', 'audio.decoded',
    'audio.ready', 'playback.started', 'playback.completed',
  ]);
  assert.ok(diagnostics.every(event => event.requestId === 'turn-42'));
  assert.equal(JSON.stringify(diagnostics).includes('Synthetic reply text.'), false);
});

test('rejects empty, invalid, non-WAV and silent audio before playback', async () => {
  for (const [response, decoder, message] of [
    [{ok: true, arrayBuffer: async () => new ArrayBuffer(0)}, async () => ({}), /invalid WAV/],
    [{ok: true, headers: new Headers({'Content-Type': 'text/html'}), arrayBuffer: async () => wav()}, async () => ({}), /not WAV/],
    [{ok: true, arrayBuffer: async () => wav()}, async () => ({duration: 1, getChannelData: () => new Float32Array(16)}), /silent/],
  ]) {
    const audio = context();
    audio.decodeAudioData = decoder;
    const player = new SpeechPlayer(async () => response);
    player.start(audio);
    const errors = [];
    player.onError = error => errors.push(error.message);
    player.speak('Check audio.', 1, 1);
    await new Promise(resolve => setTimeout(resolve, 0));
    assert.match(errors.at(-1), message);
    assert.equal(audio.sources.length, 0);
  }
});

test('resumes a suspended AudioContext before playback', async () => {
  const audio = context();
  audio.state = 'suspended';
  let resumed = 0;
  audio.resume = async () => { resumed++; audio.state = 'running'; };
  audio.createBufferSource = () => ({playbackRate: {}, connect() {}, start() { audio.sources.push(this); this.onended(); }, stop() {}});
  const player = new SpeechPlayer(async () => ({ok: true, arrayBuffer: async () => wav()}));
  player.start(audio);
  player.speak('Resume audio.', 1, 1);
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.equal(resumed, 1);
  assert.equal(audio.sources.length, 1);
});

test('reports when a zero-volume test would be silent', () => {
  const player = new SpeechPlayer();
  const states = [];
  player.onState = state => states.push(state);
  const diagnostics = [];
  player.onDiagnostic = event => diagnostics.push(event);
  assert.equal(player.speak('Speaker diagnostic.', 0, 1, 'muted-turn'), false);
  assert.deepEqual(states, ['muted']);
  assert.equal(player.queue.length, 0);
  assert.deepEqual(diagnostics.map(event => [event.stage, event.requestId, event.reason]),
    [['queue.rejected', 'muted-turn', 'muted']]);
});

test('completed auto speech reports muted volume instead of silently claiming it was queued', async () => {
  const player = new SpeechPlayer(async () => assert.fail('muted speech must not request Piper audio'));
  player.start(context());
  assert.equal(queueCompletedResponse(player, {type: 'done', status: 'completed', reply: 'Muted fixture.'},
    true, 0, 1, '', 'muted-turn'), false);
  assert.equal(player.queue.length, 0);
});

test('reports suspended playback when AudioContext cannot resume', async () => {
  const audio = context();
  audio.state = 'suspended';
  audio.resume = async () => {};
  const player = new SpeechPlayer(async () => ({ok: true, arrayBuffer: async () => wav()}));
  player.start(audio);
  const failures = [];
  player.onError = error => failures.push(error.message);
  player.speak('Resume failure.', 1, 1);
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.match(failures[0], /Click Test speaker/);
  assert.equal(audio.sources.length, 0);
});

test('an old in-flight response cannot play after Stop and a new request', async () => {
  const replies = [];
  const audio = context();
  audio.createBufferSource = () => ({playbackRate: {}, connect() {}, start() { audio.sources.push(this); this.onended(); }, stop() {}});
  const player = new SpeechPlayer(() => new Promise(resolve => replies.push(resolve)));
  player.start(audio);
  player.speak('Old response.', 1, 1);
  await new Promise(resolve => setTimeout(resolve, 0));
  player.stop();
  player.speak('New response.', 1, 1);
  replies[0]({ok: true, arrayBuffer: async () => wav()});
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.equal(replies.length, 2);
  replies[1]({ok: true, arrayBuffer: async () => wav()});
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.equal(audio.sources.length, 1);
});

test('stops active playback and reports engine failures without throwing into chat', async () => {
  const audio = context();
  const player = new SpeechPlayer(async () => ({ok: true, arrayBuffer: async () => wav()}));
  player.start(audio);
  const failures = [];
  player.onError = error => failures.push(error.message);
  player.speak('One sentence.', 0.7, 1.2);
  await new Promise(resolve => setTimeout(resolve, 0));
  player.stop();
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.equal(audio.sources[0].stopped, true);
  assert.deepEqual(failures, []);

  const broken = new SpeechPlayer(async () => ({ok: false, json: async () => ({error: 'model unavailable'})}));
  broken.start(context());
  broken.onError = error => failures.push(error.message);
  broken.speak('A reply.', 1, 1);
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.equal(failures.at(-1), 'model unavailable');

  const brokenDecode = new SpeechPlayer(async () => ({ok: true, arrayBuffer: async () => wav()}));
  brokenDecode.start({decodeAudioData: async () => { throw Error('WAV decode failed'); }});
  brokenDecode.onError = error => failures.push(error.message);
  brokenDecode.speak('Decode failure test.', 1, 1);
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.equal(failures.at(-1), 'WAV decode failed');
  assert.equal(brokenDecode.queue.length, 0);

  const brokenDevice = new SpeechPlayer(async () => ({ok: true, arrayBuffer: async () => wav()}));
  brokenDevice.start({
    destination: {}, decodeAudioData: async () => ({duration: 1}), createGain: () => ({gain: {}, connect() {}}),
    createBufferSource: () => ({playbackRate: {}, connect() {}, start() { throw Error('audio device failed'); }}),
  });
  brokenDevice.onError = error => failures.push(error.message);
  brokenDevice.speak('Audio output test.', 1, 1);
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.equal(failures.at(-1), 'audio device failed');
});
