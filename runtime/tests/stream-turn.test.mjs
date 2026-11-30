import assert from 'node:assert/strict';
import test from 'node:test';
import { cancelTurn, streamTurn } from '../lib/stream-turn.mjs';

test('forwards visible deltas before completion and keeps reasoning private', async () => {
  const events = [];
  const response = {
    writeHead() {},
    write: line => events.push(JSON.parse(line)),
    end() {},
  };
  const session = {end: async () => {}, cancel: async () => {}};
  let createRequest;
  let resolveStream;
  const barrier = new Promise(resolve => { resolveStream = resolve; });
  let visible;
  const observed = new Promise(resolve => { visible = resolve; });
  const delivery = {
    async *stream() {
      yield {type: 'content.delta', data: {partId: 'r', kind: 'reasoning', delta: 'private'}};
      yield {type: 'content.delta', data: {partId: 'r', delta: ' reasoning'}};
      yield {type: 'content.delta', data: {partId: 'a', kind: 'text', delta: 'first'}};
      visible();
      await barrier;
      yield {type: 'content.delta', data: {partId: 'a', delta: ' text'}};
    },
    result: async () => ({status: 'completed', reply: 'first text'}),
  };
  const client = {sessions: {create: async request => {
    createRequest = request;
    return {session, delivery};
  }}};
  const payload = {
    message: 'synthetic', context: {recent: []}, personality: {tone: 'warm'},
    identity: {schema_version: 1, assistant_name: 'Burito'},
    owner_profile: {schema_version: 1, owner_name: 'Synthetic Owner'},
  };
  const turn = streamTurn(client, payload, response, {});
  await observed;
  assert.deepEqual(events[0], {type: 'thinking'});
  assert.deepEqual(events[1], {type: 'context', breakdownBytes: {
    conversationReference: Buffer.byteLength(JSON.stringify(payload.context)),
    identity: Buffer.byteLength(JSON.stringify(payload.identity)),
    communicationPreferences: Buffer.byteLength(JSON.stringify(payload.personality)),
    ownerProfile: Buffer.byteLength(JSON.stringify(payload.owner_profile)),
  }});
  assert.deepEqual(events[2], {type: 'delta', text: 'first'});
  resolveStream();
  await turn;
  assert.deepEqual(createRequest.clientContext, {
    conversation_reference_data: payload.context,
    communication_preferences: payload.personality,
    burito_identity: payload.identity,
    owner_profile: payload.owner_profile,
  });
  assert.equal(events.at(-1).reply, 'first text');
  assert.equal(events.at(-1).status, 'completed');
});

test('stop targets the actual Eve turn', async () => {
  const calls = [];
  const turn = {turnId: 'synthetic', session: {cancel: async argument => calls.push(argument)}};
  await cancelTurn(turn);
  assert.deepEqual(calls, [{turnId: 'synthetic'}]);
  assert.equal(turn.stopRequested, true);
});
