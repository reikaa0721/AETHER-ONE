'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { createServer } = require('node:http');
const serve = require('../lib/dev');
const { schedule, simulationTime, status, issue } = require('../lib/operations');

const cfg = schedule({});
const hour = 3600000;
const before = status(cfg.anchor - 1000, cfg);
const input = { name: '林 小宇', seat: '04A', flightId: before.departures[0].id };

test('schedule matches film and rolls forward at launch', () => {
  const [first, second] = before.departures;
  assert.equal(before.departures.length, 8);
  assert.equal(first.service, 'AE 01');
  assert.equal(first.gate, '07');
  assert.equal(first.departure, '2078-06-21T08:00:00.000Z');
  assert.equal(Date.parse(first.arrival) - Date.parse(first.departure), 144 * hour);
  assert.equal(Date.parse(second.departure) - Date.parse(first.departure), 6 * hour);
  const at = status(cfg.anchor, cfg);
  assert.deepEqual(at.departures[0], second);
  assert.throws(() => issue(input, at), { status: 409 });
});

test('telemetry integrates positive speed to the full route and resets after six days', () => {
  for (const interval of [3, 4, 6, 8, 12]) {
    const config = schedule({ AETHER_INTERVAL_HOURS: interval, AETHER_BOARD_SIZE: 12 });
    for (const sign of [-1, 1]) {
      const start = config.anchor + sign * 144 * hour;
      const frames = Array.from({ length: 145 }, (_, i) => status(start + i * hour, config));
      assert.equal(frames[0].climber.progress, 0);
      assert.equal(frames[72].climber.altitudeKm, 17893);
      assert.equal(frames[144].climber.speedKmh, 0);
      assert.equal(frames[0].departures.length, 12);
      assert.equal(frames[0].departures[0].id, 'PZ0-' + (start + interval * hour));
      for (let i = 1; i < 144; i++) {
        assert.ok(frames[i].climber.progress > frames[i-1].climber.progress);
        assert.equal(frames[i].climber.id, frames[0].climber.id);
      }
      assert.notEqual(frames[144].climber.id, frames[0].climber.id);
      assert.ok(Math.abs(frames.reduce((sum, f) => sum + f.climber.speedKmh, 0) - 35786) < 1);
    }
  }
});

test('simulation year remains 2078 and timetable values are bounded', () => {
  for (const year of [2021, 2025, 2026, 2028, 2039]) {
    assert.equal(new Date(simulationTime(Date.UTC(year, 0))).getUTCFullYear(), 2078);
  }
  assert.throws(() => schedule({ AETHER_INTERVAL_HOURS: 7 }));
  assert.throws(() => schedule({ AETHER_BOARD_SIZE: 99 }));
  assert.throws(() => schedule({ AETHER_ANCHOR_HOUR: -1 }));
});

test('aliases, seats and departures validated server-side', () => {
  for (const name of ['', ' ', 123, '<script>', 'A&B', 'J\nK', '航'.repeat(33)]) {
    assert.throws(() => issue({ ...input, name }, before), { code: 'INVALID_NAME' });
  }
  for (const seat of ['1A', '00A', '01E', '13D', '09A 11C', null]) {
    assert.throws(() => issue({ ...input, seat }, before), { code: 'INVALID_SEAT' });
  }
  for (const seat of ['01a', '12D']) {
    const pass = issue({ ...input, seat, departure: 'fake' }, before);
    assert.equal(pass.seat, seat.toUpperCase());
    assert.equal(pass.flight.departure, before.departures[0].departure);
  }
  assert.throws(() => issue({ ...input, flightId: 'fake' }, before), { code: 'FLIGHT_UNAVAILABLE' });
});

test('public endpoints serve JSON, protect pass responses and enforce request limits', async t => {
  const server = createServer(serve);
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  t.after(() => server.close());
  const base = 'http://127.0.0.1:' + server.address().port;
  const get = url => fetch(base + url);
  const post = (body, type = 'application/json') => fetch(base + '/api/pass', {
    method: 'POST', headers: { 'Content-Type': type }, body
  });
  const board = await (await get('/api/status')).json();
  const body = JSON.stringify({ ...input, name: "O'Neill", flightId: board.departures[1].id });
  const response = await post(body);
  assert.equal(response.status, 200);
  assert.match(response.headers.get('Cache-Control'), /no-store/);
  const pass = await response.json();
  assert.match(pass.svg, /O&#39;Neill/);
  assert.match(pass.svg, /NOT VALID FOR TRAVEL/);
  assert.notEqual(pass.id, (await (await post(body)).json()).id);
  assert.equal((await get('/api/pass')).status, 405);
  assert.equal((await post('{')).status, 400);
  assert.equal((await post(body, 'text/plain')).status, 415);
  assert.equal((await post('X'.repeat(2050))).status, 413);
  assert.equal((await get('/lib/dev.js')).status, 404);
  const clip = await fetch(base + '/zh-Hans.vtt', { headers: { Range: 'bytes=0-5' } });
  assert.equal(clip.status, 206);
  assert.equal(await clip.text(), 'WEBVTT');
});
