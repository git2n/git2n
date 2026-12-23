#!/usr/bin/env python3
"""Build a compact, browser-friendly transit index from Rio SMTR GTFS.

Source: https://dados.mobilidade.rio/gtfs/schedule (SMTR, CC BY 4.0).
The generated file is intentionally derived data; preserve attribution in the app.
"""
from __future__ import annotations
import csv, hashlib, io, json, statistics, urllib.request, zipfile
from collections import defaultdict
from pathlib import Path

URLS = [
    "https://dados.mobilidade.rio/gtfs/schedule",
    "https://www.arcgis.com/sharing/rest/content/items/8ffe62ad3b2f42e49814bf941654ea6c/data",
]
OUT = Path(__file__).resolve().parents[1] / "rota" / "data" / "gtfs-rio.json.gz"

def download():
    last = None
    for url in URLS:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ROTA/1.0 GTFS routing-index builder"})
            with urllib.request.urlopen(req, timeout=180) as response:
                data = response.read()
            zf = zipfile.ZipFile(io.BytesIO(data))
            names = set(zf.namelist())
            if {"stops.txt", "routes.txt", "trips.txt", "stop_times.txt"}.issubset(names):
                return zf
            zf.close()
            raise RuntimeError("Downloaded archive is missing required GTFS files")
        except Exception as exc:
            last = exc
    raise RuntimeError(f"Could not download valid SMTR GTFS: {last}")

def rows(zf, filename):
    with zf.open(filename) as raw:
        text = io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")
        yield from csv.DictReader(text)

def seconds(value):
    try:
        h, m, s = map(int, value.split(":"))
        return h * 3600 + m * 60 + s
    except Exception:
        return None

def main():
    zf = download()
    stop_rows = list(rows(zf, "stops.txt"))
    route_rows = list(rows(zf, "routes.txt"))
    trip_rows = list(rows(zf, "trips.txt"))
    stop_map = {}
    for s in stop_rows:
        try:
            stop_map[s["stop_id"]] = [
                s.get("stop_name", ""), round(float(s["stop_lat"]), 6), round(float(s["stop_lon"]), 6)
            ]
        except (KeyError, ValueError):
            continue

    routes = {}
    for r in route_rows:
        rid = r.get("route_id")
        if not rid: continue
        routes[rid] = {
            "id": rid, "short": r.get("route_short_name") or rid,
            "long": r.get("route_long_name") or "",
            "type": int(r.get("route_type") or 3),
            "color": r.get("route_color") or "",
            "text": r.get("route_text_color") or "",
        }

    trips = {}
    for t in trip_rows:
        tid = t.get("trip_id")
        if not tid or t.get("route_id") not in routes: continue
        trips[tid] = {
            "route": t["route_id"], "service": t.get("service_id", ""),
            "direction": t.get("direction_id", ""),
            "headsign": t.get("trip_headsign", ""), "shape": t.get("shape_id", ""),
        }

    stop_times = defaultdict(list)
    for st in rows(zf, "stop_times.txt"):
        tid, sid = st.get("trip_id"), st.get("stop_id")
        if tid not in trips or sid not in stop_map: continue
        seq = int(st.get("stop_sequence") or 0)
        arr = seconds(st.get("arrival_time", ""))
        dep = seconds(st.get("departure_time", ""))
        if arr is None: arr = dep
        if dep is None: dep = arr
        if arr is None or dep is None: continue
        stop_times[tid].append((seq, sid, arr, dep))

    frequencies = defaultdict(list)
    if "frequencies.txt" in zf.namelist():
        for f in rows(zf, "frequencies.txt"):
            tid = f.get("trip_id")
            if tid not in trips: continue
            start, end = seconds(f.get("start_time", "")), seconds(f.get("end_time", ""))
            try: headway = int(f.get("headway_secs") or 0)
            except ValueError: headway = 0
            if start is not None and end is not None and headway > 0:
                frequencies[tid].append([start, end, headway, int(f.get("exact_times") or 0), trips[tid]["service"]])

    grouped = defaultdict(list)
    for tid, trip in trips.items():
        seq = sorted(stop_times.get(tid, []))
        if len(seq) < 2: continue
        stop_ids = [x[1] for x in seq]
        if len(set(stop_ids)) < 2: continue
        key = (trip["route"], trip["direction"], trip["headsign"], trip["shape"], tuple(stop_ids))
        base = seq[0][2]
        offsets = [max(0, x[2] - base) for x in seq]
        grouped[key].append({
            "service": trip["service"], "offsets": offsets,
            "freq": frequencies.get(tid, []),
            "first": seq[0][3], "last": seq[-1][2], "departure": seq[0][3],
        })

    patterns = []
    for (rid, direction, headsign, shape_id, stop_ids), samples in grouped.items():
        n = min(len(x["offsets"]) for x in samples)
        offsets = [int(statistics.median(x["offsets"][i] for x in samples)) for i in range(n)]
        freqs = []
        for sample in samples:
            freqs.extend(sample["freq"])
        # Frequency blocks repeat across many trips; deduplicate exact blocks.
        freq_set = sorted({tuple(x) for x in freqs})
        services = sorted({x["service"] for x in samples if x["service"]})
        key = rid + "|" + str(direction) + "|" + str(shape_id) + "|" + "|".join(stop_ids)
        pid = hashlib.sha1(key.encode()).hexdigest()[:12]
        patterns.append({
            "id": pid, "route": rid, "direction": direction, "headsign": headsign, "shape": shape_id,
            "stops": list(stop_ids), "offsets": offsets,
            "services": services, "freq": [list(x) for x in freq_set],
            "departures": [list(x) for x in sorted({(x["departure"], x["service"]) for x in samples if not x["freq"]})],
            "first": min(x["first"] for x in samples),
            "last": max(x["last"] for x in samples),
        })

    calendar = []
    if "calendar.txt" in zf.namelist():
        for c in rows(zf, "calendar.txt"):
            calendar.append({
                "id": c.get("service_id"), "days": [int(c.get(k) or 0) for k in
                    ("monday","tuesday","wednesday","thursday","friday","saturday","sunday")],
                "start": c.get("start_date"), "end": c.get("end_date"),
            })
    exceptions = []
    if "calendar_dates.txt" in zf.namelist():
        for c in rows(zf, "calendar_dates.txt"):
            exceptions.append([c.get("service_id"), c.get("date"), int(c.get("exception_type") or 0)])

    payload = {
        "version": 1, "source": URLS[0], "license": "CC BY 4.0",
        "attribution": "SMTR / Prefeitura da Cidade do Rio de Janeiro",
        "generated_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        "stops": stop_map, "routes": routes, "patterns": patterns,
        "calendar": calendar, "exceptions": exceptions,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    import gzip
    with gzip.open(OUT, "wt", encoding="utf-8", compresslevel=9) as target:
        json.dump(payload, target, ensure_ascii=False, separators=(",", ":"))
    print(f"Built {OUT}: {len(stop_map)} stops, {len(routes)} routes, {len(patterns)} patterns")
    print(f"Compressed size: {OUT.stat().st_size} bytes")

if __name__ == "__main__":
    main()
