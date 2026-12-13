// Gemeinsame Zonen-Logik für Server (Worker) und Client.
// "size" ist beim Kreis der Radius, beim Viereck die halbe Seitenlänge (jeweils in Metern).

const M_PER_DEG = 111320;

export function toXY(origin, p) {
  const k = Math.cos((origin.lat * Math.PI) / 180);
  return { x: (p.lng - origin.lng) * M_PER_DEG * k, y: (p.lat - origin.lat) * M_PER_DEG };
}

export function fromXY(origin, x, y) {
  const k = Math.cos((origin.lat * Math.PI) / 180);
  return { lat: origin.lat + y / M_PER_DEG, lng: origin.lng + x / (M_PER_DEG * k) };
}

// Abstand im Sinne der Zonenform (Kreis: euklidisch, Viereck: Chebyshev)
export function shapeDist(shape, a, b) {
  const o = toXY(a, b);
  return shape === 'square' ? Math.max(Math.abs(o.x), Math.abs(o.y)) : Math.hypot(o.x, o.y);
}

export function inside(zone, p) {
  return shapeDist(zone.shape, zone, p) <= zone.size;
}

// Abstand bis zum Zonenrand (positiv = innen)
export function edgeDist(zone, p) {
  return zone.size - shapeDist(zone.shape, zone, p);
}

export function finalFits(shape, start, final) {
  if (!start || !final) return false;
  return shapeDist(shape, start, final) + final.size <= start.size + 0.5;
}

// Verschiebt die Endzone Richtung Startmitte, bis sie komplett in der Startzone liegt
export function clampFinal(shape, start, final) {
  const size = Math.min(final.size, start.size);
  const max = start.size - size;
  const o = toXY(start, final);
  const d = shape === 'square' ? Math.max(Math.abs(o.x), Math.abs(o.y)) : Math.hypot(o.x, o.y);
  if (d <= max) return { lat: final.lat, lng: final.lng, size };
  const f = d === 0 ? 0 : max / d;
  const p = fromXY(start, o.x * f, o.y * f);
  return { lat: p.lat, lng: p.lng, size };
}

// Zeitplan des Schrumpfens: Jede Phase hält erst 50 % ihrer Zeit, dann schrumpft die Zone
// linear zur nächsten Stufe. Die letzten 15 % der Jagdzeit bleibt die Endzone stehen.
export function shrinkInfo(game, t) {
  const phases = Math.max(1, game.phases || 1);
  const hunt = game.endAt - game.huntAt;
  const win = hunt * 0.85;
  const L = win / phases;
  const e = t - game.huntAt;
  if (e <= 0) {
    return { p: 0, k: 0, phases, shrinking: false, nextP: 1 / phases, shrinkStartAt: game.huntAt + 0.5 * L, shrinkEndAt: game.huntAt + L };
  }
  if (e >= win) return { p: 1, k: phases, phases, done: true };
  const k = Math.floor(e / L);
  const local = e - k * L;
  const f = Math.min(1, Math.max(0, (local - 0.5 * L) / (0.5 * L)));
  return {
    p: (k + f) / phases,
    k,
    phases,
    shrinking: f > 0,
    nextP: (k + 1) / phases,
    shrinkStartAt: game.huntAt + k * L + 0.5 * L,
    shrinkEndAt: game.huntAt + (k + 1) * L,
  };
}

// Lineare Interpolation garantiert: jede spätere Zone liegt komplett in jeder früheren.
export function zoneAtP(zone, p) {
  const s = zone.start, f = zone.final;
  return {
    shape: zone.shape,
    lat: s.lat + (f.lat - s.lat) * p,
    lng: s.lng + (f.lng - s.lng) * p,
    size: s.size + (f.size - s.size) * p,
  };
}

export function zoneAt(game, t) {
  return zoneAtP(game.zone, shrinkInfo(game, t).p);
}
