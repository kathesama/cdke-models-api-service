"""Read live Prometheus, Loki and Grafana CDKE observations without credentials."""

from __future__ import annotations

import json
import sys
import time
from datetime import datetime, timezone
from urllib.parse import quote
from urllib.request import urlopen


def get(url):
    with urlopen(url, timeout=10) as response:
        return json.load(response)


def metric(name):
    query = quote(f'{name}{{job="cdke-api-real"}}')
    result = get("http://prometheus:9090/api/v1/query?query=" + query)["data"]["result"]
    return float(result[0]["value"][1]) if result else None


def alerts():
    values = get("http://prometheus:9090/api/v1/alerts")["data"]["alerts"]
    return sorted(row["labels"]["alertname"] for row in values if row["state"] == "firing")


def loki_count():
    now = time.time_ns()
    query = quote('{job="cdke-api"}')
    url = ("http://loki:3100/loki/api/v1/query_range?query=" + query
           + f"&start={now - 300_000_000_000}&end={now}&limit=200")
    result = get(url)["data"]["result"]
    return sum(len(stream["values"]) for stream in result)


def main():
    mode = sys.argv[1]
    if mode not in {"one", "all"}:
        raise ValueError("Choose one or all")
    expected = 1 if mode == "one" else 4
    snapshot = {}
    for _ in range(10):
        snapshot = {"target_up": metric("up"),
                    "api_health": metric("cdke_api_health"),
                    "abstentions": metric("cdke_api_abstentions_total"),
                    "backend_failures": metric("cdke_api_unavailable_total"),
                    "open_gaps": metric("cdke_open_gaps"), "firing_alerts": alerts(),
                    "loki_records": loki_count()}
        if (snapshot["target_up"] == 1 and snapshot["api_health"] == 1
                and snapshot["abstentions"] is not None and snapshot["abstentions"] >= expected
                and snapshot["loki_records"] >= 4
                and (mode == "one" or all(name in snapshot["firing_alerts"] for name in
                                          ("CDKEBackendUnavailable", "CDKEElevatedAbstention", "CDKEOpenGaps")))):
            break
        time.sleep(3)
    dashboard = get("http://grafana:3000/api/dashboards/uid/cdke-local")["dashboard"]
    datasources = get("http://grafana:3000/api/datasources")
    snapshot.update({"dashboard_uid": dashboard["uid"], "panel_count": len(dashboard["panels"]),
                     "datasource_uids": sorted(row["uid"] for row in datasources)})
    valid = (snapshot["target_up"] == 1 and snapshot["api_health"] == 1
             and snapshot["abstentions"] is not None and snapshot["abstentions"] >= expected
             and snapshot["loki_records"] >= 4 and snapshot["panel_count"] >= 5
             and {"prometheus", "loki"}.issubset(snapshot["datasource_uids"]))
    if mode == "one":
        valid = valid and snapshot["backend_failures"] == 0 and "CDKEBackendUnavailable" not in snapshot["firing_alerts"]
    else:
        valid = (valid and snapshot["backend_failures"] >= 1 and snapshot["open_gaps"] >= 1
                 and all(name in snapshot["firing_alerts"] for name in
                         ("CDKEBackendUnavailable", "CDKEElevatedAbstention", "CDKEOpenGaps")))
    print(json.dumps({"observer": "Codex", "utc": datetime.now(timezone.utc).isoformat(),
                      "mode": mode, "snapshot": snapshot, "valid": valid}, indent=2, sort_keys=True))
    if not valid:
        raise RuntimeError("Live observability check failed")


if __name__ == "__main__":
    main()
