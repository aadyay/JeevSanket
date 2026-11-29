
(() => {
  "use strict";

  const NS = "http://www.w3.org/2000/svg";

  function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      '"': "&quot;",
      "'": "&#39;"
    })[char]);
  }

  function validCoordinate(value) {
    return value !== null &&
      value !== undefined &&
      value !== "" &&
      Number.isFinite(Number(value));
  }

  function normalizePoints(points) {
    return (Array.isArray(points) ? points : [])
      .filter(point =>
        validCoordinate(point.lat) &&
        validCoordinate(point.lon) &&
        Number(point.lat) >= -90 &&
        Number(point.lat) <= 90 &&
        Number(point.lon) >= -180 &&
        Number(point.lon) <= 180
      )
      .map((point, index) => ({
        ...point,
        lat: Number(point.lat),
        lon: Number(point.lon),
        label: point.label || point.name || `Location ${index + 1}`,
        level: String(point.level || "green").toLowerCase()
      }));
  }

  function markerColor(level) {
    if (level === "red") return "#c65b4b";
    if (level === "amber" || level === "yellow") return "#d49b35";
    return "#56865c";
  }

  function showEmpty(container, message) {
    container.innerHTML = `
      <div class="offline-map-empty" role="status">
        <span aria-hidden="true">⌖</span>
        <strong>Location map unavailable</strong>
        <p>${escapeHTML(message)}</p>
      </div>`;
  }

  function showPoints(containerId, points, options = {}) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const validPoints = normalizePoints(points);

    if (!validPoints.length) {
      showEmpty(
        container,
        "Village coordinates have not been provided for these cases."
      );
      return;
    }

    const width = 640;
    const height = 340;
    const padding = 65;

    const minLat = Math.min(...validPoints.map(p => p.lat));
    const maxLat = Math.max(...validPoints.map(p => p.lat));
    const minLon = Math.min(...validPoints.map(p => p.lon));
    const maxLon = Math.max(...validPoints.map(p => p.lon));

    const latRange = maxLat - minLat || 0.001;
    const lonRange = maxLon - minLon || 0.001;

    const pointsWithPosition = validPoints.map((point, index) => ({
      ...point,
      x: padding + ((point.lon - minLon) / lonRange) *
        (width - padding * 2),
      y: height - padding - ((point.lat - minLat) / latRange) *
        (height - padding * 2),
      number: index + 1
    }));


    
const routeLine = options.numbered && pointsWithPosition.length > 1
  ? `<polyline
      points="${pointsWithPosition.map(point =>
        point.x + "," + point.y
      ).join(" ")}"
      fill="none"
      stroke="#71866b"
      stroke-width="3"
      stroke-dasharray="7 6"
      stroke-linecap="round"
      stroke-linejoin="round"
      opacity=".8"/>`
  : "";

    const markers = pointsWithPosition.map(point => {
      const color = markerColor(point.level);
      const label = escapeHTML(point.label);
      const count = Math.max(1, Number(point.count) || 1);
      const isCluster = count > 1;

      const clusterRing = isCluster
        ? `<circle cx="${point.x}" cy="${point.y}" r="23"
            fill="none" stroke="${color}" stroke-width="2.5"
            opacity=".8" stroke-dasharray="5 4"/>`
        : "";

      const number = options.numbered
        ? `<text x="${point.x}" y="${point.y + 4}"
            text-anchor="middle" class="map-marker-number">
            ${point.number}
          </text>`
        : "";

      return `
        <g class="offline-map-marker"
          tabindex="0"
          role="button"
          aria-label="${label}, ${escapeHTML(point.level)} priority, ${count} cases">          <title>${label} — ${escapeHTML(point.level)} priority — ${count} case(s)</title>
          ${clusterRing}
          <circle cx="${point.x}" cy="${point.y}" r="17"
            fill="${color}" opacity=".16"/>
          <circle cx="${point.x}" cy="${point.y}" r="10"
            fill="${color}" stroke="#ffffff" stroke-width="2"/>
          ${number}
          ${options.showLabels !== false ? `
            <text x="${point.x}" y="${point.y + 31}"
              text-anchor="middle" class="map-marker-label"
              opacity="0">
              ${label}
            </text>` : ""}
        </g>`;
    }).join("");


    container.innerHTML = `
      <div class="offline-map-shell">
        <svg class="offline-map-svg"
          viewBox="0 0 ${width} ${height}"
          role="img"
          aria-label="Offline village location map">
          <defs>
            <pattern id="map-grid-${containerId}"
              width="32" height="32" patternUnits="userSpaceOnUse">
              <path d="M 32 0 L 0 0 0 32"
                fill="none" stroke="#dfe7d9" stroke-width="1"/>
            </pattern>
          </defs>

          <rect width="${width}" height="${height}"
            rx="16" fill="#f3f5ec"/>
          <rect width="${width}" height="${height}"
            rx="16" fill="url(#map-grid-${containerId})"/>

          <path d="M30 275 Q170 230 260 255 T610 190"
            fill="none" stroke="#e1e8d9"
            stroke-width="7" stroke-linecap="round"/>

          ${routeLine}
          ${markers}
        </svg>
        <div class="offline-map-caption">
          <span>● Green</span>
          <span>● Amber</span>
          <span>● Red</span>
          <span>Offline location view</span>
        </div>
      </div>`;
          const markersToTap = container.querySelectorAll(
      ".offline-map-marker"
    );

    markersToTap.forEach(marker => {
      function toggleLabel() {
        const label = marker.querySelector(".map-marker-label");
        if (!label) return;

        const isVisible = label.getAttribute("opacity") === "1";

        container.querySelectorAll(".map-marker-label").forEach(item => {
          item.setAttribute("opacity", "0");
        });

        label.setAttribute("opacity", isVisible ? "0" : "1");
      }

      marker.addEventListener("click", toggleLabel);

      marker.addEventListener("keydown", event => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          toggleLabel();
        }
      });
    });
  }

  function showCluster(containerId, villages) {
    const points = (Array.isArray(villages) ? villages : [])
      .map(village => ({
        ...village,
        label: village.name || "Village",
        count: Number(village.count || 1)
      }));

    showPoints(containerId, points, {
      numbered: true,
      showLabels: true
    });
  }

  window.JeevSanketMap = {
    showPoints,
    showCluster
  };
})();
