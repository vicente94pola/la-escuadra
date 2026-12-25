import json, os, urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

# Competiciones: PD = LaLiga, CL = Champions, PL = Premier
# Escribe aquí dónde se emite cada una (compruébalo cada temporada)
TV = {"PD": "Consulta la plataforma oficial",
      "CL": "Consulta la plataforma oficial",
      "PL": "Consulta la plataforma oficial"}

madrid = ZoneInfo("Europe/Madrid")
hoy = datetime.now(madrid).date()
url = ("https://api.football-data.org/v4/matches?competitions=" + ",".join(TV)
       + f"&dateFrom={hoy - timedelta(days=1)}&dateTo={hoy + timedelta(days=2)}")
req = urllib.request.Request(url, headers={"X-Auth-Token": os.environ["API_KEY"]})
with urllib.request.urlopen(req, timeout=30) as r:
    datos = json.load(r)

partidos = []
for m in datos["matches"]:
    fecha = datetime.fromisoformat(m["utcDate"].replace("Z", "+00:00")).astimezone(madrid)
    if fecha.date() != hoy:
        continue
    s = m["status"]
    if s in ("IN_PLAY", "PAUSED"):
        estado, hora = "live", "Juego" if s == "IN_PLAY" else "Desc."
    elif s == "FINISHED":
        estado, hora = "fin", "Final"
    elif s in ("SCHEDULED", "TIMED"):
        estado, hora = "prox", fecha.strftime("%H:%M")
    else:
        estado, hora = "otro", "Aplaz."
    g = m["score"]["fullTime"]
    partidos.append({
        "liga": m["competition"]["name"], "estado": estado, "hora": hora,
        "local": m["homeTeam"].get("shortName") or m["homeTeam"].get("name") or "Por decidir",
        "visit": m["awayTeam"].get("shortName") or m["awayTeam"].get("name") or "Por decidir",
        "gl": g["home"], "gv": g["away"], "tv": TV[m["competition"]["code"]]})

partidos.sort(key=lambda p: (p["liga"], p["hora"]))
with open("partidos.json", "w", encoding="utf-8") as f:
    json.dump({"actualizado": datetime.now(madrid).strftime("%d/%m %H:%M"),
               "partidos": partidos}, f, ensure_ascii=False)
