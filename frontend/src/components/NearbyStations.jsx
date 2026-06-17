import {useEffect, useState} from "react";
import {MapPin, Navigation, RefreshCw} from "lucide-react";
import {getStations} from "../utils/api";

function distanceKm(a, b) {
  const radius = 6371;
  const dLat = (b.lat - a.lat) * Math.PI / 180;
  const dLng = (b.lng - a.lng) * Math.PI / 180;
  const lat1 = a.lat * Math.PI / 180;
  const lat2 = b.lat * Math.PI / 180;
  const x = Math.sin(dLat / 2) ** 2 + Math.cos(lat1) * Math.cos(lat2) * Math.sin(dLng / 2) ** 2;
  return Math.round(radius * 2 * Math.atan2(Math.sqrt(x), Math.sqrt(1 - x)) * 100) / 100;
}

function addressFrom(tags = {}) {
  return [
    tags["addr:housenumber"],
    tags["addr:street"],
    tags["addr:suburb"],
    tags["addr:city"] || tags["addr:town"] || tags["addr:village"],
  ].filter(Boolean).join(", ") || tags.operator || "Police location from live map data";
}

async function osmPoliceStations(coords) {
  const delta = 0.08;
  const box = [
    coords.lat - delta,
    coords.lng - delta,
    coords.lat + delta,
    coords.lng + delta,
  ].join(",");
  const query = `
    [out:json][timeout:8];
    (
      node["amenity"="police"](${box});
      way["amenity"="police"](${box});
      relation["amenity"="police"](${box});
    );
    out center tags 25;
  `;
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 10000);
  try {
    const response = await fetch("https://overpass-api.de/api/interpreter", {
      method: "POST",
      body: new URLSearchParams({data: query}),
      signal: controller.signal,
    });
    if (!response.ok) return [];
    const data = await response.json();
    return (data.elements || []).map(item => {
      const lat = item.lat ?? item.center?.lat;
      const lng = item.lon ?? item.center?.lon;
      if (lat === undefined || lng === undefined) return null;
      const tags = item.tags || {};
      return {
        station_id: `osm-${item.type}-${item.id}`,
        name: tags.name || "Nearby Police Station",
        address: addressFrom(tags),
        phone: tags.phone || tags["contact:phone"] || "112",
        jurisdiction_area: tags["addr:suburb"] || tags["addr:city"] || tags.operator || "Nearby area",
        latitude: lat,
        longitude: lng,
        distance_km: distanceKm(coords, {lat, lng}),
        source: "Live map data",
      };
    }).filter(Boolean);
  } catch {
    return [];
  } finally {
    clearTimeout(timer);
  }
}

function mergeStations(rows) {
  const seen = new Set();
  return rows
    .filter(row => row && row.name)
    .sort((a, b) => Number(a.distance_km) - Number(b.distance_km))
    .filter(row => {
      const key = `${row.name}-${Math.round(Number(row.latitude) * 1000)}-${Math.round(Number(row.longitude) * 1000)}`.toLowerCase();
      if (seen.has(key)) return false;
      seen.add(key);
      return true;
    })
    .slice(0, 8);
}

export default function NearbyStations() {
  const [rows, setRows] = useState([]);
  const [status, setStatus] = useState("Waiting for live GPS permission.");
  const [loading, setLoading] = useState(false);
  const [coords, setCoords] = useState(null);

  async function loadStations(position) {
    const nextCoords = {
      lat: position.coords.latitude,
      lng: position.coords.longitude,
    };
    setCoords(nextCoords);
    setStatus("Finding police stations near your live location...");
    const [backendRows, osmRows] = await Promise.all([
      getStations({lat: nextCoords.lat, lng: nextCoords.lng, limit: 10}).catch(() => []),
      osmPoliceStations(nextCoords),
    ]);
    const merged = mergeStations([...osmRows, ...backendRows]);
    setRows(merged);
    if (!merged.length) {
      setStatus("No nearby station data found. Call 112 for emergency help.");
    } else if (Number(merged[0].distance_km) > 25) {
      setStatus("Only distant fallback data is available here. Call 112 for the nearest response unit.");
    } else {
      setStatus("Nearest stations sorted by live GPS distance.");
    }
  }

  function locate() {
    if (!navigator.geolocation) {
      setStatus("Live location is not supported in this browser. Call 112 in an emergency.");
      return;
    }
    setLoading(true);
    navigator.geolocation.getCurrentPosition(
      async position => {
        try {
          await loadStations(position);
        } finally {
          setLoading(false);
        }
      },
      error => {
        setLoading(false);
        setStatus(error.code === 1
          ? "Location permission was blocked. Allow GPS access to show nearest stations."
          : "Could not read live location. Try again or call 112.");
      },
      {enableHighAccuracy: true, timeout: 15000, maximumAge: 60000},
    );
  }

  useEffect(() => {
    locate();
  }, []);

  return (
    <section className="panel p-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h3 className="font-semibold text-gold">Nearby Police Stations</h3>
          <p className="mt-1 text-xs text-[var(--text-secondary)]">{status}</p>
          {coords && <p className="mt-1 text-xs text-[var(--text-secondary)]">GPS: {coords.lat.toFixed(5)}, {coords.lng.toFixed(5)}</p>}
        </div>
        <button className="btn-gold flex items-center gap-2 whitespace-nowrap px-3 py-2 text-sm" onClick={locate} disabled={loading}>
          {loading ? <RefreshCw size={16} className="animate-spin"/> : <Navigation size={16}/>}
          Locate
        </button>
      </div>
      <div className="mt-3 space-y-2">
        {rows.map(row => (
          <article key={row.station_id} className="rounded border border-[var(--border-color)] p-3 text-sm">
            <div className="flex items-start justify-between gap-3">
              <div>
                <div className="font-semibold text-gold">{row.name}</div>
                <div className="text-[var(--text-secondary)]">{row.address}</div>
              </div>
              <div className="flex items-center gap-1 whitespace-nowrap text-gold">
                <MapPin size={14}/>
                {row.distance_km} km
              </div>
            </div>
            <div className="mt-2 text-[var(--text-secondary)]">{row.phone || "112"} | {row.jurisdiction_area}</div>
            <div className="mt-1 text-xs text-[var(--text-secondary)]">{row.source}</div>
          </article>
        ))}
      </div>
    </section>
  );
}
