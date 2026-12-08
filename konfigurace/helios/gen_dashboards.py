#!/usr/bin/env python3
"""Vygeneruje JSON dashboardy pro Grafanu na heliosu do ./dashboards/{posadka,sit}/."""
import json, os

INFLUX = {"type": "influxdb", "uid": "influx-senzory"}
PROM = {"type": "prometheus", "uid": "prometheus"}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboards")


def dash(uid, title, panels, variables=(), refresh="10s", time_from="now-6h", tags=()):
    return {
        "uid": uid, "title": title, "tags": list(tags), "timezone": "browser",
        "editable": True, "refresh": refresh, "schemaVersion": 39, "version": 1,
        "time": {"from": time_from, "to": "now"},
        "templating": {"list": list(variables)},
        "panels": panels,
    }


def flux(q, ref="A"):
    return {"refId": ref, "datasource": INFLUX, "query": q}


def prom(expr, legend="", ref="A", instant=False, fmt=None):
    t = {"refId": ref, "datasource": PROM, "expr": expr, "legendFormat": legend}
    if instant:
        t["instant"] = True
        t["range"] = False
    if fmt:
        t["format"] = fmt
    return t


def panel(pid, ptype, title, x, y, w, h, targets, ds, **kw):
    p = {"id": pid, "type": ptype, "title": title, "datasource": ds,
         "gridPos": {"x": x, "y": y, "w": w, "h": h}, "targets": targets,
         "fieldConfig": {"defaults": kw.pop("defaults", {}), "overrides": kw.pop("overrides", [])},
         "options": kw.pop("options", {})}
    p.update(kw)
    return p


def row(pid, title, y, collapsed=False):
    return {"id": pid, "type": "row", "title": title, "collapsed": collapsed,
            "gridPos": {"x": 0, "y": y, "w": 24, "h": 1}, "panels": []}


UP_DOWN = {"type": "value", "options": {
    "0": {"text": "NEDOSTUPNÉ", "color": "red", "index": 0},
    "1": {"text": "OK", "color": "green", "index": 1}}}
UP_DOWN_TH = {"mode": "absolute", "steps": [{"color": "red", "value": None}, {"color": "green", "value": 1}]}

# ------------------------------------------------------------------ posádka
def th(*steps):
    """steps: (barva, od_hodnoty) – první má od_hodnoty None."""
    return {"mode": "absolute", "steps": [{"color": c, "value": v} for c, v in steps]}


def ovr(name, **props):
    return {"matcher": {"id": "byName", "options": name},
            "properties": [{"id": k, "value": v} for k, v in props.items()]}


# Hodnoty skafandru (pole "h" v skafandr/<id>/pocitac/stav). Meze odpovídají "meze" z skafandr/<id>/pocitac/info
# ve tvaru [nízká varování, nízká kritická, vysoká varování, vysoká kritická].
HODNOTY = [
    ("h_kyslik", "Kyslík", "percent", 0, th(("red", None), ("orange", 15), ("green", 30))),
    ("h_pohlcovac", "Pohlcovač CO₂", "percent", 0, th(("red", None), ("orange", 10), ("green", 25))),
    ("h_co2", "CO₂", "ppm", 0, th(("green", None), ("orange", 2000), ("red", 5000))),
    ("h_tlak", "Tlak", "pressurekpa", 1, th(("red", None), ("orange", 25), ("green", 27), ("orange", 32), ("red", 34))),
    ("h_teplota", "Teplota", "celsius", 1, th(("red", None), ("orange", 10), ("green", 15), ("orange", 28), ("red", 32))),
    ("h_tep", "Tep", "suffix: BPM", 0, th(("red", None), ("orange", 35), ("green", 45), ("orange", 140), ("red", 170))),
    ("h_baterie", "Baterie", "percent", 0, th(("red", None), ("orange", 10), ("green", 20))),
    ("h_zareni", "Záření", "suffix: W/m²", 0, th(("green", None), ("orange", 1000), ("red", 1300))),
    ("h_davka", "Dávka", "suffix: mSv", 2, th(("green", None), ("orange", 5), ("red", 10))),
    ("h_teplota_venku", "Venku", "celsius", 0, th(("blue", None))),
]
HODNOTY_OVR = [ovr(f, displayName=n, unit=u, decimals=d, thresholds=t) for f, n, u, d, t in HODNOTY]

ZBYVA_TH = th(("red", None), ("orange", 600), ("green", 1800))
ZBYVA_OVR = [ovr("zbyva_s_kyslik", displayName="Kyslík vydrží"),
             ovr("zbyva_s_pohlcovac", displayName="Pohlcovač vydrží"),
             ovr("zbyva_s_baterie", displayName="Baterie vydrží")]

EVA_MAP = {"type": "value", "options": {
    "priprava": {"text": "PŘÍPRAVA", "color": "blue", "index": 0},
    "konec": {"text": "KONEC", "color": "text", "index": 1},
    "": {"text": "–", "index": 2}}}
EVA_OVR = [
    ovr("eva_stav", displayName="EVA", mappings=[EVA_MAP], color={"mode": "fixed", "fixedColor": "blue"}),
    ovr("eva_cas_s", displayName="Čas EVA", unit="dthms", color={"mode": "fixed", "fixedColor": "text"}),
    ovr("alarm_uroven", displayName="Alarm", decimals=0,
        mappings=[{"type": "value", "options": {"0": {"text": "OK", "color": "green", "index": 0}}}],
        thresholds=th(("green", None), ("orange", 1), ("red", 2))),
    ovr("alarm_text", displayName="Text alarmu", color={"mode": "fixed", "fixedColor": "red"}),
    ovr("sit_rssi", displayName="Signál WiFi", unit="dBm",
        thresholds=th(("red", None), ("orange", -80), ("green", -70))),
]


def q_last(field_filter):
    return '''from(bucket: "senzory")
  |> range(start: -1h)
  |> filter(fn: (r) => r._measurement == "skafandr" and r.id == "${skafandr}")
  |> filter(fn: (r) => %s)
  |> last()
  |> keep(columns: ["_time", "_field", "_value"])
  |> group()
  |> pivot(rowKey: ["_time"], columnKey: ["_field"], valueColumn: "_value")''' % field_filter


def q_graf(fields):
    return '''from(bucket: "senzory")
  |> range(start: v.timeRangeStart, stop: v.timeRangeStop)
  |> filter(fn: (r) => r._measurement == "skafandr" and r.id == "${skafandr}")
  |> filter(fn: (r) => contains(value: r._field, set: %s))
  |> aggregateWindow(every: v.windowPeriod, fn: mean, createEmpty: false)
  |> keep(columns: ["_time", "_value", "_field"])''' % json.dumps(fields)


Q_SPOJENI = '''import "strings"
from(bucket: "senzory")
  |> range(start: -30d)
  |> filter(fn: (r) => r._measurement == "stav" and r.topic != "rover/state" and r.topic != "rover/control/active")
  |> last()
  |> map(fn: (r) => ({_time: r._time, _value: r._value,
      nazev: if r.topic == "rover/online" then "Rover"
        else if strings.hasPrefix(v: r.topic, prefix: "skafandr/") then "Skafandr " + strings.split(v: r.topic, t: "/")[1]
        else if strings.hasPrefix(v: r.topic, prefix: "rover/control/") then "Ovladač roveru – " + strings.split(v: r.topic, t: "/")[2]
        else r.topic}))
  |> group(columns: ["nazev"])
  |> sort(columns: ["nazev"])'''

Q_ROVER_POHYB = '''from(bucket: "senzory")
  |> range(start: -30d)
  |> filter(fn: (r) => r._measurement == "stav" and r.topic == "rover/state")
  |> last()
  |> keep(columns: ["_time", "_value"])'''

ONLINE_MAP = {"type": "value", "options": {
    "1": {"text": "ONLINE", "color": "green", "index": 0},
    "online": {"text": "ONLINE", "color": "green", "index": 1},
    "0": {"text": "OFFLINE", "color": "red", "index": 2},
    "offline": {"text": "OFFLINE", "color": "red", "index": 3},
    "STOP": {"text": "STOJÍ", "color": "blue", "index": 4},
    "FORWARD": {"text": "VPŘED", "color": "orange", "index": 5},
    "BACKWARD": {"text": "VZAD", "color": "orange", "index": 6},
    "LEFT": {"text": "VLEVO", "color": "orange", "index": 7},
    "RIGHT": {"text": "VPRAVO", "color": "orange", "index": 8}}}

var_skafandr = {
    "name": "skafandr", "label": "Skafandr", "type": "query", "datasource": INFLUX,
    "query": 'import "influxdata/influxdb/schema"\n'
             'schema.tagValues(bucket: "senzory", tag: "id", predicate: (r) => r._measurement == "skafandr", start: -30d)',
    "definition": "skafandr id", "multi": True, "includeAll": True,
    "current": {"text": "All", "value": "$__all"}, "refresh": 2, "sort": 3,
}

STAT_OPTS = {"reduceOptions": {"calcs": ["lastNotNull"], "values": False, "fields": "/.*/"},
             "colorMode": "background", "graphMode": "none", "textMode": "value_and_name",
             "justifyMode": "center", "wideLayout": True, "showPercentChange": False}
GRAF_OPTS = {"legend": {"displayMode": "list", "placement": "bottom"}, "tooltip": {"mode": "multi"}}
GRAF_DEF = {"custom": {"lineWidth": 2, "fillOpacity": 5, "showPoints": "never"}}

skafandr_row = row(10, "Skafandr ${skafandr}", 4)
skafandr_row["repeat"] = "skafandr"

posadka = dash("prehled-mise", "Přehled mise", [
    panel(1, "stat", "Spojení", 0, 0, 18, 4, [flux(Q_SPOJENI)], INFLUX,
          defaults={"mappings": [ONLINE_MAP], "color": {"mode": "fixed", "fixedColor": "text"},
                    "displayName": "${__field.labels.nazev}", "noValue": "bez dat"},
          options=STAT_OPTS),
    panel(2, "stat", "Rover – pohyb", 18, 0, 6, 4, [flux(Q_ROVER_POHYB)], INFLUX,
          defaults={"mappings": [ONLINE_MAP], "color": {"mode": "fixed", "fixedColor": "text"},
                    "noValue": "bez dat"},
          options=dict(STAT_OPTS, textMode="value")),
    skafandr_row,
    panel(11, "stat", "Hodnoty", 0, 5, 24, 5, [flux(q_last('r._field =~ /^h_/'))], INFLUX,
          defaults={"color": {"mode": "thresholds"}, "noValue": "skafandr neposílá data"},
          overrides=HODNOTY_OVR, options=STAT_OPTS),
    panel(12, "stat", "EVA, alarm, spojení", 0, 10, 14, 4,
          # texty a čísla zvlášť – pivot neumí v jednom sloupci míchat typy
          [flux(q_last('contains(value: r._field, set: ["eva_stav", "alarm_text"])'), "A"),
           flux(q_last('contains(value: r._field, set: ["eva_cas_s", "alarm_uroven", "sit_rssi"])'), "B")],
          INFLUX, defaults={"color": {"mode": "thresholds"}, "thresholds": th(("text", None))},
          overrides=EVA_OVR, options=STAT_OPTS),
    panel(13, "stat", "Zásoby vydrží", 14, 10, 10, 4, [flux(q_last('r._field =~ /^zbyva_s_/'))], INFLUX,
          defaults={"unit": "dthms", "color": {"mode": "thresholds"}, "thresholds": ZBYVA_TH},
          overrides=ZBYVA_OVR, options=STAT_OPTS),
    panel(14, "timeseries", "Kyslík, pohlcovač, baterie", 0, 14, 6, 8,
          [flux(q_graf(["h_kyslik", "h_pohlcovac", "h_baterie"]))], INFLUX,
          defaults=dict(GRAF_DEF, unit="percent", min=0, max=100), overrides=HODNOTY_OVR[:2] + [HODNOTY_OVR[6]],
          options=GRAF_OPTS),
    panel(15, "timeseries", "Tep", 6, 14, 6, 8, [flux(q_graf(["h_tep"]))], INFLUX,
          defaults=GRAF_DEF, overrides=[HODNOTY_OVR[5]], options=GRAF_OPTS),
    panel(16, "timeseries", "CO₂", 12, 14, 6, 8, [flux(q_graf(["h_co2"]))], INFLUX,
          defaults=GRAF_DEF, overrides=[HODNOTY_OVR[2]], options=GRAF_OPTS),
    panel(17, "timeseries", "Teplota a tlak", 18, 14, 6, 8, [flux(q_graf(["h_teplota", "h_tlak"]))], INFLUX,
          defaults=GRAF_DEF, overrides=[HODNOTY_OVR[4], HODNOTY_OVR[3]], options=GRAF_OPTS),
], variables=[var_skafandr], refresh="5s", time_from="now-1h", tags=["posádka", "skafandry"])

# ------------------------------------------------------------------ posádka: další senzory (experimenty)
var_misto = {
    "name": "misto", "label": "Místo", "type": "query", "datasource": INFLUX,
    "query": 'import "influxdata/influxdb/schema"\n'
             'schema.tagValues(bucket: "senzory", tag: "misto", predicate: (r) => r._measurement == "senzory", start: -30d)',
    "definition": "misto", "multi": True, "includeAll": True,
    "current": {"text": "All", "value": "$__all"}, "refresh": 2, "sort": 1,
}
var_vel = {
    "name": "velicina", "label": "Veličina", "type": "query", "datasource": INFLUX,
    "query": 'import "influxdata/influxdb/schema"\n'
             'schema.tagValues(bucket: "senzory", tag: "velicina", predicate: (r) => r._measurement == "senzory", start: -30d)',
    "definition": "velicina", "multi": True, "includeAll": True,
    "current": {"text": "All", "value": "$__all"}, "refresh": 2, "sort": 1,
}

Q_LAST = '''from(bucket: "senzory")
  |> range(start: -24h)
  |> filter(fn: (r) => r._measurement == "senzory")
  |> filter(fn: (r) => contains(value: r.misto, set: ${misto:json}))
  |> filter(fn: (r) => contains(value: r.velicina, set: ${velicina:json}))
  |> last()
  |> keep(columns: ["_time", "_value", "misto", "velicina"])
  |> group(columns: ["misto", "velicina"])'''

Q_SERIES = '''from(bucket: "senzory")
  |> range(start: v.timeRangeStart, stop: v.timeRangeStop)
  |> filter(fn: (r) => r._measurement == "senzory" and r.velicina == "${velicina}")
  |> filter(fn: (r) => contains(value: r.misto, set: ${misto:json}))
  |> aggregateWindow(every: v.windowPeriod, fn: mean, createEmpty: false)
  |> keep(columns: ["_time", "_value", "misto"])
  |> group(columns: ["misto"])'''

Q_JSON = '''from(bucket: "senzory")
  |> range(start: v.timeRangeStart, stop: v.timeRangeStop)
  |> filter(fn: (r) => r._measurement == "senzory_json")
  |> aggregateWindow(every: v.windowPeriod, fn: mean, createEmpty: false)
  |> keep(columns: ["_time", "_value", "_field", "misto"])
  |> map(fn: (r) => ({r with _field: r.misto + " · " + r._field}))
  |> group(columns: ["_field"])'''

experimenty = dash("experimenty", "Experimenty – senzory", [
    panel(1, "stat", "Aktuální hodnoty", 0, 0, 24, 6, [flux(Q_LAST)], INFLUX,
          defaults={"decimals": 1, "displayName": "${__field.labels.misto} · ${__field.labels.velicina}",
                    "color": {"mode": "thresholds"},
                    "thresholds": {"mode": "absolute", "steps": [{"color": "text", "value": None}]},
                    "noValue": "Zatím žádná data – senzory posílají na MQTT téma senzory/<místo>/<veličina>"},
          options={"reduceOptions": {"calcs": ["lastNotNull"], "values": False, "fields": ""},
                   "colorMode": "value", "graphMode": "none", "textMode": "value_and_name",
                   "justifyMode": "center", "wideLayout": True, "showPercentChange": False}),
    panel(2, "timeseries", "${velicina}", 0, 6, 12, 8, [flux(Q_SERIES)], INFLUX,
          repeat="velicina", repeatDirection="h", maxPerRow=2,
          defaults={"displayName": "${__field.labels.misto}",
                    "custom": {"lineWidth": 2, "fillOpacity": 10, "showPoints": "never", "spanNulls": 300000}},
          options={"legend": {"displayMode": "table", "placement": "bottom",
                              "calcs": ["lastNotNull", "min", "max", "mean"]},
                   "tooltip": {"mode": "multi", "sort": "desc"}}),
    panel(3, "timeseries", "Senzory posílající JSON (senzory_json/<místo>)", 0, 30, 24, 8, [flux(Q_JSON)], INFLUX,
          defaults={"custom": {"lineWidth": 2, "fillOpacity": 0, "showPoints": "never"}},
          options={"legend": {"displayMode": "list", "placement": "bottom"}, "tooltip": {"mode": "multi"}}),
], variables=[var_misto, var_vel], tags=["posádka", "senzory"])

# ------------------------------------------------------------------ dostupnost sítě
dostupnost = dash("dostupnost-site", "Ostrovní síť – dostupnost", [
    panel(1, "stat", "Stroje (ping)", 0, 0, 24, 4,
          [prom('probe_success{job="ping"}', "{{nazev}}", instant=True)], PROM,
          defaults={"mappings": [UP_DOWN], "thresholds": UP_DOWN_TH, "color": {"mode": "thresholds"}},
          options={"reduceOptions": {"calcs": ["lastNotNull"]}, "colorMode": "background",
                   "graphMode": "none", "textMode": "value_and_name", "justifyMode": "center"}),
    panel(2, "stat", "Služby (TCP port / web)", 0, 4, 24, 3,
          [prom('probe_success{job=~"tcp|http"}', "{{nazev}}", instant=True)], PROM,
          defaults={"mappings": [UP_DOWN], "thresholds": UP_DOWN_TH, "color": {"mode": "thresholds"}},
          options={"reduceOptions": {"calcs": ["lastNotNull"]}, "colorMode": "background",
                   "graphMode": "none", "textMode": "value_and_name", "justifyMode": "center"}),
    panel(3, "state-timeline", "Historie dostupnosti", 0, 7, 24, 8,
          [prom('probe_success{job=~"ping|tcp|http"}', "{{nazev}}")], PROM,
          defaults={"mappings": [UP_DOWN], "thresholds": UP_DOWN_TH, "color": {"mode": "thresholds"}},
          options={"showValue": "never", "mergeValues": True, "rowHeight": 0.8,
                   "legend": {"showLegend": False}}),
    panel(4, "timeseries", "Odezva (ping)", 0, 15, 12, 8,
          [prom('probe_icmp_duration_seconds{job="ping",phase="rtt"}', "{{nazev}}")], PROM,
          defaults={"unit": "s", "custom": {"lineWidth": 1, "fillOpacity": 0, "showPoints": "never"}},
          options={"legend": {"displayMode": "table", "placement": "right", "calcs": ["lastNotNull", "max"]},
                   "tooltip": {"mode": "multi", "sort": "desc"}}),
    panel(5, "bargauge", "Dostupnost za zvolené období", 12, 15, 12, 8,
          [prom('avg_over_time(probe_success{job=~"ping|tcp|http"}[$__range])', "{{nazev}}", instant=True)], PROM,
          defaults={"unit": "percentunit", "min": 0, "max": 1, "decimals": 2,
                    "thresholds": {"mode": "absolute", "steps": [
                        {"color": "red", "value": None}, {"color": "orange", "value": 0.95},
                        {"color": "green", "value": 0.999}]}},
          options={"orientation": "horizontal", "displayMode": "basic", "showUnfilled": True,
                   "reduceOptions": {"calcs": ["lastNotNull"]}}),
], refresh="30s", time_from="now-24h", tags=["síť", "správa"])

# ------------------------------------------------------------------ MQTT + toky dat
Q_FRESH = '''from(bucket: "senzory")
  |> range(start: -7d)
  |> filter(fn: (r) => ((r._measurement == "skafandr" or r._measurement == "helma") and r._field == "uptime_s")
      or r._measurement == "senzory" or r._measurement == "senzory_json")
  |> last()
  |> map(fn: (r) => ({zdroj: (if r._measurement == "skafandr" then "skafandr " + r.id
                              else if r._measurement == "helma" then "helma " + r.id
                              else if r._measurement == "senzory" then r.misto + " · " + r.velicina
                              else r.misto + " · " + r._field),
                      "naposledy": r._time,
                      "před (s)": float(v: uint(v: now()) - uint(v: r._time)) / 1000000000.0}))
  |> group()
  |> sort(columns: ["před (s)"], desc: true)'''

Q_SYS = '''from(bucket: "system")
  |> range(start: v.timeRangeStart, stop: v.timeRangeStop)
  |> filter(fn: (r) => r._measurement == "mqtt_broker" and r.topic == "%s")
  |> %s
  |> keep(columns: ["_time", "_value"])'''

mqtt = dash("mqtt-data", "MQTT broker a toky dat", [
    panel(1, "stat", "Připojení MQTT klienti", 0, 0, 6, 6,
          [flux(Q_SYS % ("$SYS/broker/clients/connected", "last()"))], INFLUX,
          defaults={"color": {"mode": "fixed", "fixedColor": "blue"}},
          options={"reduceOptions": {"calcs": ["lastNotNull"]}, "graphMode": "none", "colorMode": "value"}),
    panel(2, "timeseries", "Zprávy přijaté brokerem (za sekundu)", 6, 0, 18, 6,
          [flux(Q_SYS % ("$SYS/broker/messages/received",
                         "derivative(unit: 1s, nonNegative: true) |> aggregateWindow(every: v.windowPeriod, fn: mean, createEmpty: false)"))],
          INFLUX, defaults={"unit": "msg/s", "displayName": "přijaté zprávy/s",
                            "custom": {"fillOpacity": 10, "showPoints": "never"}}),
    panel(3, "table", "Kdy naposledy poslal data který skafandr / senzor", 0, 6, 24, 10, [flux(Q_FRESH)], INFLUX,
          defaults={"custom": {"cellOptions": {"type": "color-text"}},
                    "thresholds": {"mode": "absolute", "steps": [
                        {"color": "green", "value": None}, {"color": "orange", "value": 120},
                        {"color": "red", "value": 900}]}},
          overrides=[{"matcher": {"id": "byName", "options": "před (s)"},
                      "properties": [{"id": "unit", "value": "s"}, {"id": "decimals", "value": 0}]},
                     {"matcher": {"id": "byName", "options": "zdroj"},
                      "properties": [{"id": "custom.cellOptions", "value": {"type": "auto"}}]},
                     {"matcher": {"id": "byName", "options": "naposledy"},
                      "properties": [{"id": "custom.cellOptions", "value": {"type": "auto"}},
                                     {"id": "unit", "value": "dateTimeAsLocal"}]}],
          options={"showHeader": True}),
], refresh="30s", time_from="now-6h", tags=["mqtt", "správa"])

for sub, name, d in [("posadka", "prehled-mise.json", posadka),
                     ("posadka", "experimenty.json", experimenty),
                     ("sit", "dostupnost-site.json", dostupnost),
                     ("sit", "mqtt-data.json", mqtt)]:
    os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    with open(os.path.join(OUT, sub, name), "w") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    print("ok", sub, name)
