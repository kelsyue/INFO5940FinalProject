import { useEffect, useRef, useState } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import { CORNELL, groupPoints, MapPlace } from "./mapModel";
import { Icon } from "./Icon";
import { Trees, Utensils, Landmark } from "lucide-react";
import { renderToStaticMarkup } from "react-dom/server";
import maplibreGL from "@maplibre/maplibre-gl-leaflet";
import { setWorkerUrl } from "maplibre-gl";
import mapWorkerUrl from "maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url";
import "maplibre-gl/dist/maplibre-gl.css";

setWorkerUrl(mapWorkerUrl);

export function watchMapLoad(map: { once: (type: "load", callback: () => void) => unknown; off: (type: "load", callback: () => void) => unknown }, fallback: () => void, ready: () => void) {
  const timer = setTimeout(fallback, 12000);
  const loaded = () => { clearTimeout(timer); ready(); };
  map.once("load", loaded);
  return () => { clearTimeout(timer); map.off("load", loaded); };
}

export function MapCanvas({
  places,
  routes,
  active,
  hovered,
  setHovered,
  select,
  focus,
  areaSearch,
  origin,
  fitRoute,
}: {
  places: MapPlace[];
  routes: MapPlace[][];
  active?: string;
  hovered?: string;
  setHovered?: (id?: string) => void;
  select: (id: string) => void;
  focus?: { lat: number; lon: number };
  areaSearch: (p: { lat: number; lon: number }) => void;
  origin: string;
  fitRoute?: boolean;
}) {
  const element = useRef<HTMLDivElement>(null),
    container = useRef<HTMLElement>(null);
  const map = useRef<L.Map | null>(null),
    markers = useRef<L.LayerGroup | null>(null);
  const markerRefs = useRef(new Map<string, L.Marker>());
  const [moved, setMoved] = useState(false),
    [style, setStyle] = useState("muted"),
    [tileError, setTileError] = useState(false),
    [notice, say] = useState("");
  const current = useRef({ places, routes, active, select, origin, setHovered });
  current.current = { places, routes, active, select, origin, setHovered };
  const renderMarkers = () => {
    const m = map.current,
      layer = markers.current;
    if (!m || !layer) return;
    const keepFocus =
      document.activeElement?.classList.contains("destination-pin");
    layer.clearLayers();
    markerRefs.current.clear();
    if (current.current.origin.trim().toLowerCase() === "cornell university") {
      L.circleMarker([CORNELL.lat, CORNELL.lon], {
        radius: 7, color: "#fff", weight: 2, fillColor: "#b31b1b", fillOpacity: 1,
      }).bindTooltip("Cornell University · starting point", { direction: "top" }).addTo(layer);
    }
    const {
      places: all,
      routes: paths,
      active: selected,
      select: choose,
    } = current.current;
    const ordered = paths.flat(),
      numbers = new Map(ordered.map((p, i) => [p.id, i + 1]));
    paths.forEach((path) => {
      // These are schematic connections, never represented as a navigable street route.
      if (path.length > 1)
        L.polyline(
          path.map((p) => [p.lat, p.lon]),
          { color: "#b31b1b", weight: 3, opacity: 0.65, dashArray: "5 8" },
        ).addTo(layer);
    });
    const unique = [
      ...new Map([...all, ...ordered].map((p) => [p.id, p])).values(),
    ];
    const groups =
      m.getZoom() < 14
        ? groupPoints(
            unique.filter((p) => p.id !== selected && !numbers.has(p.id)),
            (p) => m.project([p.lat, p.lon]),
            56,
          )
        : [];
    const clustered = new Set(
      groups
        .filter((g) => g.length > 1)
        .flat()
        .map((p) => p.id),
    );
    groups
      .filter((g) => g.length > 1)
      .forEach((g) => {
        const center: L.LatLngTuple = [
          g.reduce((n, p) => n + p.lat, 0) / g.length,
          g.reduce((n, p) => n + p.lon, 0) / g.length,
        ];
        L.marker(center, {
          icon: L.divIcon({
            className: "map-cluster",
            html: `<span>${g.length}</span>`,
            iconSize: [40, 40],
          }),
          keyboard: true,
          title: `${g.length} places. Zoom in to expand.`,
        })
          .addTo(layer)
          .on("click", () => m.setView(center, m.getZoom() + 2));
      });
    unique
      .filter((p) => !clustered.has(p.id))
      .forEach((p) => {
        const category = p.tags.some((t) => /nature|park|garden/.test(t))
          ? "nature"
          : p.tags.some((t) => /food|cafe|restaurant/.test(t))
            ? "food"
            : "culture";
        const number = numbers.get(p.id);
        const categoryIcon = category === "nature" ? <Trees size={16} /> : category === "food" ? <Utensils size={16} /> : <Landmark size={16} />;
        const label = number ? String(number) : renderToStaticMarkup(categoryIcon);
        const marker = L.marker([p.lat, p.lon], {
          icon: L.divIcon({
            className: `destination-pin ${category}${selected === p.id ? " selected" : ""}${numbers.has(p.id) ? " numbered" : ""}`,
            html: `<span><b>${label}</b></span>`,
            iconSize: [34, 40],
            iconAnchor: [17, 38],
          }),
          title: p.name,
          keyboard: true,
        }).addTo(layer);
        const tooltip = document.createElement("span");
        tooltip.textContent = p.name;
        marker.bindTooltip(tooltip, { direction: "top", offset: [0, -30] });
        marker.on("click", () => choose(p.id));
        marker.on("mouseover", () => current.current.setHovered?.(p.id));
        marker.on("mouseout", () => current.current.setHovered?.(undefined));
        markerRefs.current.set(p.id, marker);
        marker.getElement()?.classList.toggle("hovered", p.id === hovered);
        if (keepFocus && p.id === selected) marker.getElement()?.focus();
      });
  };
  useEffect(() => {
    if (!element.current) return;
    const m = L.map(element.current, {
      zoomControl: false,
      scrollWheelZoom: true,
      attributionControl: true,
    }).setView([CORNELL.lat, CORNELL.lon], 14);
    map.current = m;
    markers.current = L.layerGroup().addTo(m);
    const tiles = L.tileLayer(
      "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
      {
        maxZoom: 19,
        attribution:
          '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
      },
    );
    let vector: ReturnType<typeof maplibreGL> | undefined;
    let stopWatching: (() => void) | undefined;
    try {
      if (typeof WebGLRenderingContext === "undefined") throw new Error("WebGL unavailable");
      const probe = document.createElement("canvas");
      const context = probe.getContext("webgl2") || probe.getContext("webgl");
      if (!context) throw new Error("WebGL unavailable");
      context.getExtension("WEBGL_lose_context")?.loseContext();
      vector = maplibreGL({ style: "https://tiles.openfreemap.org/styles/positron", attributionControl: false });
      vector.addTo(m);
      m.attributionControl.addAttribution('© <a href="https://openfreemap.org">OpenFreeMap</a> © <a href="https://openmaptiles.org">OpenMapTiles</a> Data from <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>');
      const gl = vector.getMaplibreMap();
      // Preserve the provider's error in the browser console for diagnosis.
      // Individual tile errors are not necessarily fatal to the whole map.
      gl.on("error", (event) => console.warn("OpenFreeMap resource error:", event.error));
      // A missing individual tile or glyph is recoverable. Do not replace a
      // working map on the first resource error; fall back only if the map
      // never becomes usable.
      stopWatching = watchMapLoad(gl, () => {
        if (!m.hasLayer(tiles)) tiles.addTo(m);
        say("Light map did not finish loading; showing the OpenStreetMap fallback.");
      }, () => {
        if (m.hasLayer(tiles)) m.removeLayer(tiles);
        say("");
      });
    } catch (error) {
      console.warn("OpenFreeMap initialization failed:", error);
      if (vector && m.hasLayer(vector)) {
        // The adapter can throw after Leaflet registers a partially initialized layer.
        // Remove its event handlers without calling its onRemove on a missing GL map.
        const failed = vector;
        failed.onRemove = () => { failed.getContainer()?.remove(); return failed; };
        m.removeLayer(failed);
      }
      tiles.addTo(m);
      say("Light map unavailable; showing the OpenStreetMap fallback.");
    }
    tiles.on("tileerror", () => setTileError(true));
    tiles.on("load", () => setTileError(false));
    m.on("dragend", () => setMoved(true));
    m.on("zoomend", renderMarkers);
    m.on("moveend", () => {
      if (element.current) {
        const c = m.getCenter();
        element.current.dataset.center = `${c.lat.toFixed(5)},${c.lng.toFixed(5)}`;
        element.current.dataset.zoom = String(m.getZoom());
      }
    });
    const resize = new ResizeObserver(() => m.invalidateSize());
    resize.observe(element.current);
    renderMarkers();
    return () => {
      resize.disconnect();
      stopWatching?.();
      m.remove();
      map.current = null;
    };
  }, []);
  useEffect(renderMarkers, [places, routes, active, origin]);
  useEffect(() => {
    markerRefs.current.forEach((marker, id) => marker.getElement()?.classList.toggle("hovered", id === hovered));
  }, [hovered]);
  const routeKey = routes.map((r) => r.map((p) => p.id).join(",")).join("|");
  useEffect(() => {
    const points = routes.flat();
    if (map.current && points.length) {
      map.current.stop();
      map.current.fitBounds(L.latLngBounds(points.map((p) => [p.lat, p.lon])), {
        padding: [60, 60],
        maxZoom: 15,
        animate: !window.matchMedia?.("(prefers-reduced-motion: reduce)").matches,
      });
    }
  }, [routeKey, fitRoute]);
  useEffect(() => {
    if (focus && map.current && !routes.some((route) => route.length > 0)) {
      map.current.stop();
      map.current.setView([focus.lat, focus.lon], 13, { animate: !window.matchMedia?.("(prefers-reduced-motion: reduce)").matches });
      setMoved(false);
    }
  }, [focus?.lat, focus?.lon]);
  const selected = [...places, ...routes.flat()].find((p) => p.id === active);
  return (
    <section
      className={`map-stage map-style-${style}`}
      ref={container}
      aria-label="Interactive destination map"
    >
      <div
        ref={element}
        className="map-canvas"
        data-testid="workspace-map"
        data-focus={focus ? `${focus.lat},${focus.lon}` : undefined}
        aria-label="Map. Use arrow keys to pan and plus or minus to zoom."
      />
      <div className="map-context">
        <Icon name="map" />
        <span>
          {origin}
          <small>YOUR STARTING POINT</small>
        </span>
      </div>
      {moved && (
        <button
          className="search-area"
          onClick={() => {
            const p = map.current!.getCenter();
            areaSearch({ lat: p.lat, lon: p.lng });
            setMoved(false);
          }}
        >
          <Icon name="search" />
          Search this area
        </button>
      )}
      <div className="map-controls" aria-label="Map controls">
        <button aria-label="Zoom in" onClick={() => map.current?.zoomIn()}>
          <Icon name="plus" />
        </button>
        <button aria-label="Zoom out" onClick={() => map.current?.zoomOut()}>
          <Icon name="minus" />
        </button>
        <button
          aria-label="Recenter on Cornell University"
          onClick={() => {
            map.current?.setView([CORNELL.lat, CORNELL.lon], 14);
            setMoved(false);
          }}
        >
          <Icon name="locate" />
        </button>
        <button
          aria-label="Toggle map style"
          title="Switch muted / standard light map"
          aria-pressed={style === "standard"}
          onClick={() => setStyle(style === "muted" ? "standard" : "muted")}
        >
          <Icon name="layers" />
        </button>
        <button
          aria-label="Fullscreen map"
          onClick={async () => {
            try {
              if (document.fullscreenElement) await document.exitFullscreen();
              else if (container.current?.requestFullscreen)
                await container.current.requestFullscreen();
              else say("Fullscreen is unavailable in this browser.");
            } catch {
              say("Fullscreen is unavailable in this browser.");
            }
          }}
        >
          <Icon name="expand" />
        </button>
      </div>
      {selected && (
        <div className="map-preview">
          <span className="preview-dot" />
          <div>
            <strong>{selected.name}</strong>
            <span>
              {selected.tags.slice(0, 2).join(" · ")} ·{" "}
              {selected.estimated_duration ? "About " : ""}
              {selected.duration} min
            </span>
          </div>
          <button aria-label="Close map preview" onClick={() => select("")}>
            <Icon name="close" />
          </button>
        </div>
      )}
      <div className="map-legend">
        <span>
          <i className="legend-culture" />
          Culture
        </span>
        <span>
          <i className="legend-nature" />
          Outdoors
        </span>
        <span>
          <i className="legend-food" />
          Food
        </span>
        {origin.trim().toLowerCase() === "cornell university" && <span><i className="legend-origin" /> Starting point</span>}
        {routes.some((r) => r.length > 0) && <span><i className="legend-route" /> Numbered stops</span>}
        {routes.some((r) => r.length > 1) && (
          <span className="route-disclaimer">
            Approximate connections only — dotted lines are not verified street routes.
          </span>
        )}
      </div>
      {(tileError || notice) && (
        <p className="map-error" role="status">
          {tileError ? "Map tiles are unavailable. Place lists and planning still work." : notice}
        </p>
      )}
    </section>
  );
}
