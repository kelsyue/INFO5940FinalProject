import { useEffect, useRef, useState } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import { CORNELL, groupPoints, MapPlace } from "./mapModel";
import { Icon } from "./Icon";

export function MapCanvas({
  places,
  routes,
  active,
  select,
  focus,
  areaSearch,
  origin,
}: {
  places: MapPlace[];
  routes: MapPlace[][];
  active?: string;
  select: (id: string) => void;
  focus?: { lat: number; lon: number };
  areaSearch: (p: { lat: number; lon: number }) => void;
  origin: string;
}) {
  const element = useRef<HTMLDivElement>(null),
    container = useRef<HTMLElement>(null);
  const map = useRef<L.Map | null>(null),
    markers = useRef<L.LayerGroup | null>(null);
  const [moved, setMoved] = useState(false),
    [style, setStyle] = useState("muted"),
    [tileError, setTileError] = useState(false),
    [notice, say] = useState("");
  const current = useRef({ places, routes, active, select });
  current.current = { places, routes, active, select };
  const renderMarkers = () => {
    const m = map.current,
      layer = markers.current;
    if (!m || !layer) return;
    const keepFocus =
      document.activeElement?.classList.contains("destination-pin");
    layer.clearLayers();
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
        const label = String(
          numbers.get(p.id) ||
            { nature: "N", food: "F", culture: "C" }[category],
        );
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
    ).addTo(m);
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
      m.remove();
      map.current = null;
    };
  }, []);
  useEffect(renderMarkers, [places, routes, active]);
  const routeKey = routes.map((r) => r.map((p) => p.id).join(",")).join("|");
  useEffect(() => {
    const points = routes.flat();
    if (map.current && points.length) {
      map.current.stop();
      map.current.fitBounds(L.latLngBounds(points.map((p) => [p.lat, p.lon])), {
        padding: [60, 60],
        maxZoom: 15,
        animate: false,
      });
    }
  }, [routeKey]);
  useEffect(() => {
    if (focus && map.current) {
      map.current.stop();
      map.current.setView([focus.lat, focus.lon], 13, { animate: false });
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
        {routes.some((r) => r.length > 1) && (
          <span className="route-disclaimer">
            Dotted lines connect stops, not verified street routes.
          </span>
        )}
      </div>
      {(tileError || notice) && (
        <p className="map-error" role="status">
          {notice ||
            "Map tiles are unavailable. Place lists and planning still work."}
        </p>
      )}
    </section>
  );
}
