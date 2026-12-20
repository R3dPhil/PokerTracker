import json
from datetime import datetime, timezone

INPUT_FILE = "poker-tracker-v3-backup-2026-12-17(1).json"
OUTPUT_FILE = "poker-tracker-v3-merged.json"

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

# Sessions chronologisch nach Startzeit sortieren
sessions = sorted(
    data["sessions"].values(),
    key=lambda s: s.get("startedAt") or s.get("createdAt") or 0
)

first = sessions[0]
last = sessions[-1]

# 1. Seats deduplizieren (erster initialStack bleibt erhalten)
merged_seats = []
seen_players = set()
for s in sessions:
    for seat in s.get("seats", []):
        pid = seat["playerId"]
        if pid not in seen_players:
            seen_players.add(pid)
            merged_seats.append({
                "playerId": pid,
                "name": seat["name"],
                "seat": len(merged_seats) + 1,
                "initialStack": seat["initialStack"],
            })

# 2. Adjustments zeitlich sortiert zusammenführen
merged_adjustments = sorted(
    (adj for s in sessions for adj in s.get("adjustments", [])),
    key=lambda a: a.get("timestamp", 0)
)

# 3. Hände zeitlich sortiert zusammenführen & neu durchnummerieren
merged_hands = sorted(
    (hand for s in sessions for hand in s.get("hands", [])),
    key=lambda h: h.get("timestamp", 0)
)
for i, hand in enumerate(merged_hands, start=1):
    hand["handNumber"] = i

# 4. Eine kombinierte Session erstellen
merged_session = {
    **last,
    "id": first["id"],
    "title": first["title"],
    "createdAt": first["createdAt"],
    "startedAt": first["startedAt"],
    "updatedAt": last["updatedAt"],
    "endedAt": last["endedAt"],
    "seats": merged_seats,
    "adjustments": merged_adjustments,
    "hands": merged_hands,
}

# 5. Neue JSON-Datei schreiben (Original bleibt unangetastet)
output = {
    **data,
    "exportedAt": datetime.now(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z"),
    "sessions": {merged_session["id"]: merged_session},
}

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"Fertig: {len(sessions)} Sessions -> 1 Session")
print(f"Spieler: {len(merged_seats)} | Adjustments: {len(merged_adjustments)} | Hände: {len(merged_hands)}")
print(f"Ausgabe: {OUTPUT_FILE}")
