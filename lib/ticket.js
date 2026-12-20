'use strict';
const escapeText = s => s.replace(/[<>&"']/g, c => '&#' + c.charCodeAt(0) + ';');
const date = iso => new Date(iso).toLocaleDateString('en-GB', {
  day: '2-digit', month: 'short', year: 'numeric', timeZone: 'UTC'
}).toUpperCase() + '   /   ' + iso.slice(11, 16) + ' UTC';

module.exports = function ticket({ id, name, seat, flight }) {
  const man = escapeText(name);
  const width = [...name].reduce((sum, c) => sum + (c.codePointAt(0) < 128 ? .8 : 1.06), 0);
  const size = Math.min(38, Math.floor(598 / width));
  const serial = id.slice(0, 13).toUpperCase();
  const bars = id.replaceAll('-', '').split('').map((c, i) =>
    '<rect x="' + (1080 + i * 8) + '" y="557" width="' + (1 + parseInt(c,16) % 6) + '" height="65"/>'
  ).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="800" viewBox="0 0 1440 800">
<title>AETHER ONE · ${seat} · Souvenir</title>
<defs>
 <linearGradient id="alloy" x2="1" y2="1"><stop stop-color="#fff"/><stop offset=".5" stop-color="#eff6fc"/><stop offset="1" stop-color="#c3d4e6"/></linearGradient>
 <radialGradient id="sky" cx=".83" cy=".1" r=".9"><stop stop-color="#18365a"/><stop offset="1" stop-color="#020610"/></radialGradient>
</defs>
<rect width="1440" height="800" fill="url(#sky)"/>
<rect x="48" y="48" width="1344" height="656" rx="42" fill="url(#alloy)"/>
<path d="M1016 48V704" stroke="#7c96b4" stroke-width="2" stroke-dasharray="10 10"/>
<g fill="#081628" font-family="Arial,Helvetica,sans-serif">
 <g transform="translate(104,97) scale(.55)"><path d="M0 84 48 1V36L21 84 M112 84 64 1V36L91 84 M56 47 36 84H76"/></g>
 <text x="193" y="134" font-size="32" font-weight="bold" letter-spacing="6">AETHER ONE</text>
 <text x="1080" y="134" font-size="23" letter-spacing="3">BOARDING PASS</text>
 <path d="M104 182H955 M1080 182H1330 M104 423H955" stroke="#a5b5cb" stroke-width="2"/>
 <g font-size="146" letter-spacing="-6"><text x="100" y="331">PZ0</text><text x="596" y="331">GEO</text></g>
 <path d="M443 282H550 M514 246L550 282 514 318" stroke="#365986" stroke-width="5" fill="none"/>
 <g font-size="32"><text x="105" y="380">Pacific Zero</text><text x="603" y="380">Meridian</text></g>
 <g fill="#365986" font-size="18" font-weight="bold" letter-spacing="3">
  <text x="105" y="477">PASSENGER</text><text x="105" y="590">DEPARTURE</text>
  <text x="1080" y="244">SERVICE</text><text x="1080" y="368">SEAT</text><text x="1080" y="482">GATE</text>
 </g>
 <g font-size="48" font-weight="bold">
  <text x="1079" y="301">${flight.service}</text><text x="1079" y="423">${seat}</text><text x="1079" y="536">${flight.gate}</text>
 </g>
 <text x="105" y="526" font-size="${size}">${man}</text>
 <text x="105" y="644" font-size="37" xml:space="preserve">${date(flight.departure)}</text>
 ${bars}
 <text x="1080" y="660" font-family="monospace" font-size="21" letter-spacing="4">${serial}</text>
 <text x="52" y="758" font-size="18" letter-spacing="1.5" fill="#bdd0e8">AETHER ONE   /   FICTIONAL SOUVENIR   /   NOT VALID FOR TRAVEL</text>
 <text x="1390" y="758" text-anchor="end" font-size="19" fill="#bdd0e8">Space is now a destination.</text>
</g></svg>`;
};
