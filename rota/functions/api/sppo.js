// Cloudflare Pages Function - server-side proxy for the official SMTR GPS API.
const API_URL = "https://its.mobilidade.rio/v1/geolocalizacao/veiculos";
const PAGE_LIMIT = 5000;
const MAX_PAGES = 30;

async function fetchPositionsForMinute(minuteUtc) {
  let minute = minuteUtc;
  let cursor = null;
  const records = [];

  for (let page = 0; page < MAX_PAGES; page += 1) {
    const url = new URL(API_URL);
    url.searchParams.set("limit", String(PAGE_LIMIT));
    url.searchParams.set("minuto_utc", minute);
    if (cursor) url.searchParams.set("cursor", cursor);

    const response = await fetch(url.toString(), {
      headers: { Accept: "application/json" },
      cf: { cacheTtl: 0, cacheEverything: false }
    });

    if (!response.ok) {
      throw new Error("GPS API returned HTTP " + response.status);
    }

    const payload = await response.json();
    if (!payload || !Array.isArray(payload.data)) {
      throw new Error("Unexpected response format from GPS API.");
    }

    minute = payload.minuto_utc || minute;
    records.push(...payload.data);
    cursor = payload.next_cursor || null;

    if (!cursor) return records;
  }

  throw new Error("GPS API pagination exceeded the safety limit.");
}

function newestByVehicle(records) {
  const byId = new Map();

  for (const item of records) {
    const id = item?.id_veiculo;
    if (id === undefined || id === null) continue;

    const key = String(id);
    const current = byId.get(key);
    const currentTime = current?.datetime ? Date.parse(current.datetime) || 0 : 0;
    const itemTime = item?.datetime ? Date.parse(item.datetime) || 0 : 0;

    if (!current || itemTime >= currentTime) byId.set(key, item);
  }

  return Array.from(byId.values());
}

export async function onRequest({ request }) {
  const url = new URL(request.url);
  const initial = url.searchParams.get("initial") === "1";
  const minutesAgo = initial ? [5, 4, 3, 2, 1] : [1];

  const settled = await Promise.allSettled(
    minutesAgo.map((n) =>
      fetchPositionsForMinute(new Date(Date.now() - n * 60000).toISOString())
    )
  );

  const successful = settled.filter((r) => r.status === "fulfilled");
  const errors = settled
    .filter((r) => r.status === "rejected")
    .map((r) => String(r.reason?.message || r.reason));

  if (!successful.length) {
    return Response.json(
      { error: "Could not query the public GPS API.", details: errors },
      { status: 502, headers: { "Cache-Control": "no-store" } }
    );
  }

  const allRecords = successful.flatMap((r) => r.value);
  const data = newestByVehicle(allRecords);

  return Response.json(
    {
      data,
      partial: errors.length > 0,
      errors,
      fetched_at: new Date().toISOString(),
      source: API_URL
    },
    {
      headers: {
        "Cache-Control": "no-store, max-age=0",
        "X-Rota-Source": "SMTR GPS API"
      }
    }
  );
}