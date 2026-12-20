# AETHER ONE · Operations simulation

This is an interactive exhibit set in 2078. A passenger can select a fictional departure and receive a custom SVG keepsake. Issuance never reserves a seat, collects payment or changes another visitor’s choices. The implementation runs as two stateless Node.js functions. No runtime package installation, external service, signing key or database is required.

## Local preview

Run these commands from the repository root with Node.js 22 or 24. If starting from a fresh checkout, first follow the repository instructions for assembling the video assets.

```sh
node --test tests/operations.test.js
PORT=3000 node lib/dev.js
```

Open http://127.0.0.1:3000. The local server serves only public assets and the two API paths, including byte-range requests for film playback. For a shared development preview, set HOST to 0.0.0.0. In production, Vercel serves the public assets directly and discovers the handlers under api/. The local preview server is unnecessary in production.

## Timetable settings

These optional server environment variables control the departure board. Update the values in Vercel and redeploy the application to apply changes. The default anchor matches the film’s 21 June 2078 launch of AE 01 at Gate 07.

| Variable | Default | Supported values |
| --- | --- | --- |
| AETHER_ANCHOR_HOUR | 8 | UTC launch hour, integer from 0 to 23 |
| AETHER_INTERVAL_HOURS | 6 | 3, 4, 6, 8 or 12 |
| AETHER_BOARD_SIZE | 8 | Number of scheduled departures shown, integer from 6 to 48 |

The server projects elapsed UTC time since 1 January 2026 onto a repeating 365-day year beginning on 1 January 2078. Times advance at normal speed. Departure and arrival timestamps can extend beyond the end of the exhibit year. Once the simulation wraps, earlier passes remain souvenirs and the board starts its annual cycle again.

The simulated trip covers 35,786 km in 144 hours. Speed increases linearly for three hours, holds near 253.8 km/h and decreases for three hours before arrival. The tracker switches to a departing climber every six days. Fleet numbers cycle every 96 launches and gates rotate every eight. This is an illustrative journey model.

## API

**GET /api/status** returns simulated UTC time in `now`, the route codes, distance, duration, interval, tracked climber and upcoming departures. Each departure includes an opaque ID, service, gate and ISO 8601 departure and arrival timestamps. The climber adds altitude in km, speed in km/h and progress as a fraction from 0 to 1.

**POST /api/pass** accepts JSON with `flightId` from the current board, an alias in `name` and `seat` from 01A through 12D. The alias supports 1–32 Unicode letters, numerals, combining marks, spaces, periods, apostrophes, middle dots and hyphens, starting with a letter or numeral. Use an alias to avoid submitting personal information. The response includes a unique UUID, the normalized alias, seat, validated flight, issuance time and self-contained SVG source. Save the SVG field as a Blob with MIME type image/svg+xml.

Both endpoints set private, no-store cache headers. Application code does not log or persist aliases and uses the submitted input only to produce that response. Hosting infrastructure may collect standard request metadata. The decorative printed bars do not encode identity or provide proof of travel.

| HTTP response | Meaning |
| --- | --- |
| 400 | Malformed object, alias or seat |
| 405 | Unsupported method |
| 409 | Flight unavailable. Refresh the board before choosing another flight. |
| 413 | Body exceeds 2048 bytes |
| 415 | Expected application/json |
| 500 | Simulation unavailable. Check timetable settings. |
