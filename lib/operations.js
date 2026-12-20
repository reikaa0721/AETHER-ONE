'use strict';

const { randomUUID } = require('node:crypto');
const HOUR = 3_600_000;
const DAY = 24 * HOUR;
const EPOCH = Date.UTC(2078, 0, 1);
const route = Object.freeze({
  origin: 'PZ0', destination: 'GEO', distanceKm: 35786, durationHours: 144
});
const mod = (n, m) => ((n % m) + m) % m;
const two = n => String(n).padStart(2, '0');
const iso = n => new Date(n).toISOString();

// Service AE 01 is the launch shown on the boarding pass in the film.
function schedule(env = process.env) {
  const int = (key, fallback, allowed) => {
    const n = Number(env[key] ?? fallback);
    if (!Number.isInteger(n) || !allowed(n)) throw Error('Invalid setting ' + key);
    return n;
  };
  const hour = int('AETHER_ANCHOR_HOUR', 8, n => n >= 0 && n <= 23);
  const every = int('AETHER_INTERVAL_HOURS', 6, n => [3, 4, 6, 8, 12].includes(n));
  const count = int('AETHER_BOARD_SIZE', 8, n => n >= 6 && n <= 48);
  return {
    anchor: Date.UTC(2078, 5, 21, hour),
    interval: every * HOUR, count
  };
}

// A one-year fictional exhibit clock. It advances at normal speed.
function simulationTime(ms = Date.now()) {
  return EPOCH + mod(ms - Date.UTC(2026, 0, 1), 365 * DAY);
}

function status(now = simulationTime(), cfg = schedule()) {
  const { anchor, interval, count } = cfg;
  const next = Math.floor((now - anchor) / interval) + 1;
  function flight(index) {
    const departure = anchor + index * interval;
    return {
      id: 'PZ0-' + departure,
      service: 'AE ' + two(1 + mod(index, 96)),
      gate: two(1 + mod(index + 6, 8)),
      departure: iso(departure),
      arrival: iso(departure + route.durationHours * HOUR)
    };
  }

  // Follow one climber from the port to GEO. On arrival, follow the next
  // six-day cycle. Three-hour linear ramps keep the speed continuous.
  const T = route.durationHours;
  const ramp = 3;
  const cycle = Math.floor((now - anchor) / (T * HOUR));
  const t = mod(now - anchor, T * HOUR) / HOUR;
  const peak = route.distanceKm / (T - ramp);
  const remaining = T - t;
  const altitudeKm = t < ramp ? peak * t * t / (2 * ramp)
    : remaining < ramp ? route.distanceKm - peak * remaining * remaining / (2 * ramp)
    : peak * (t - ramp / 2);
  const speedKmh = peak * Math.min(t / ramp, 1, remaining / ramp);
  const tracking = flight(cycle * T * HOUR / interval);
  return {
    simulated: true, now: iso(now), ...route, intervalHours: interval / HOUR,
    climber: {
      ...tracking, altitudeKm: +altitudeKm.toFixed(4), speedKmh: +speedKmh.toFixed(2),
      progress: +(altitudeKm / route.distanceKm).toFixed(8)
    },
    departures: Array.from({ length: count }, (_, i) => flight(next + i))
  };
}

class RequestError extends Error {
  constructor(status, code, message) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

function issue(input, board = status()) {
  if (!input || typeof input !== 'object' || Array.isArray(input)) {
    throw new RequestError(400, 'INVALID_BODY', 'A JSON object is required.');
  }
  const name = typeof input.name === 'string' ? input.name.normalize('NFC').trim().replace(/ +/g, ' ') : '';
  if (!/^[\p{L}\p{N}][\p{L}\p{N}\p{M} .’'·-]{0,31}$/u.test(name)) {
    throw new RequestError(400, 'INVALID_NAME', 'Use a name or alias of 1–32 characters.');
  }
  const seat = typeof input.seat === 'string' ? input.seat.trim().toUpperCase() : '';
  if (!/^(0[1-9]|1[0-2])[A-D]$/.test(seat)) {
    throw new RequestError(400, 'INVALID_SEAT', 'Choose a seat from 01A to 12D.');
  }
  const flight = board.departures.find(item => item.id === input.flightId);
  if (!flight) {
    throw new RequestError(409, 'FLIGHT_UNAVAILABLE', 'Refresh the departure board and choose a listed departure.');
  }
  return { simulated: true, id: randomUUID(), name, seat, flight, issuedAt: board.now };
}

module.exports = { issue, status, simulationTime, schedule, RequestError };
