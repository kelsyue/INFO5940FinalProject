import { OnlinePlace, Trip, Venue } from "../contracts";
import coordinates from "../catalog-coordinates.json";

export const CORNELL = { lat: 42.447, lon: -76.483 };
export type MapPlace = Venue & { lat: number; lon: number };
export type SearchPlace = {
  id: string;
  name: string;
  lat: number;
  lon: number;
  category: string;
  detail?: string;
};
export function located(v: Venue): MapPlace | undefined {
  const p = (coordinates as Record<string, { lat: number; lon: number }>)[v.id];
  const lat = v.lat ?? p?.lat,
    lon = v.lon ?? p?.lon;
  return lat != null &&
    lon != null &&
    Number.isFinite(lat) &&
    Number.isFinite(lon)
    ? { ...v, lat, lon }
    : undefined;
}
export function onlineVenue(p: OnlinePlace | SearchPlace): MapPlace {
  return {
    ...p,
    tags: [p.category || "place"],
    zone: "OpenStreetMap",
    duration: "duration" in p ? p.duration : 60,
    estimated_duration: true,
    fee: null,
    hours: null,
    source: {
      url:
        "https://www.openstreetmap.org/" +
        p.id
          .replace(/^osm_/, "")
          .replace(/^(N|node)_/, "node/")
          .replace(/^(W|way)_/, "way/")
          .replace(/^(R|relation)_/, "relation/"),
      checked:
        "checked" in p ? p.checked : new Date().toISOString().slice(0, 10),
      status: "Unverified community data",
    },
  };
}
export function distance(
  a: { lat: number; lon: number },
  b: { lat: number; lon: number },
) {
  const rad = Math.PI / 180;
  const h =
    Math.sin(((b.lat - a.lat) * rad) / 2) ** 2 +
    Math.cos(a.lat * rad) *
      Math.cos(b.lat * rad) *
      Math.sin(((b.lon - a.lon) * rad) / 2) ** 2;
  return 12742 * Math.asin(Math.min(1, Math.sqrt(h)));
}
export function cityName(t: Trip) {
  return (
    t.destination_name ||
    ({ NYC: "New York City", DC: "Washington, DC" }[t.city] ?? t.city)
  );
}
export const money = (n: number) =>
  new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 2,
  }).format(n / 100);

// Grid cells at the current zoom: deterministic, disjoint membership, no lost markers.
export function groupPoints<T>(
  items: T[],
  project: (item: T) => { x: number; y: number },
  size: number,
): T[][] {
  const groups = new Map<string, T[]>();
  for (const item of items) {
    const p = project(item),
      key = `${Math.floor(p.x / size)}:${Math.floor(p.y / size)}`;
    groups.set(key, [...(groups.get(key) || []), item]);
  }
  return [...groups.values()];
}
