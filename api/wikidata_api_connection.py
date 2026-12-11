from typing import Any
import time
import requests
from classes.actor import Actor

WIKIDATA_SPARQL_URL = "https://query.wikidata.org/sparql"
USER_AGENT = "HollywoodActorsApp/1.0 (OTH Regensburg student project)"


def _send_sparql_request(query: str, timeout: int = 15) -> list[dict[str, Any]]:
    headers = {
        "Accept": "application/sparql-results+json",
        "User-Agent": USER_AGENT,
    }
    try:
        response = requests.get(
            WIKIDATA_SPARQL_URL,
            params={"query": query, "format": "json"},
            headers=headers,
            timeout=timeout,
        )
        if not response.ok:
            print(f"Wikidata error: {response.status_code}")
            return []

        data = response.json()
        return data.get("results", {}).get("bindings", [])
    except requests.RequestException as e:
        print(f"Wikidata request failed: {e}")
        return []

def get_actor_awards_from_wikidata(
    actor: Actor, sleep_seconds: float = 0.3
) -> list[dict[str, Any]]:
    safe_name = actor.name.replace('"', '\\"')

    birth_filter = ""
    if actor.birthdate and len(actor.birthdate) >= 4 and actor.birthdate[:4].isdigit():
        birth_year = int(actor.birthdate[:4])
        birth_filter = f"""
        OPTIONAL {{ ?person wdt:P569 ?dob . BIND(YEAR(?dob) AS ?birthYear) }}
        FILTER(!BOUND(?birthYear) || ABS(?birthYear - {birth_year}) <= 2)
        """

    query = f"""
    SELECT DISTINCT ?awardLabel ?year ?workLabel WHERE {{
      ?person rdfs:label "{safe_name}"@en ;
              wdt:P106 wd:Q33999 .
      {birth_filter}
      ?person p:P166 ?awardStmt .
      ?awardStmt ps:P166 ?award .

      OPTIONAL {{
        ?awardStmt pq:P585 ?date .
        BIND(YEAR(?date) AS ?year)
      }}

      OPTIONAL {{
        ?awardStmt pq:P1686 ?work .
        ?work rdfs:label ?workLabel .
        FILTER(LANG(?workLabel) = "en")
      }}

      SERVICE wikibase:label {{
        bd:serviceParam wikibase:language "[AUTO_LANGUAGE],en" .
      }}
    }}
    ORDER BY DESC(?year) ?awardLabel
    """

    bindings = _send_sparql_request(query)
    if sleep_seconds > 0:
        time.sleep(sleep_seconds)

    awards: list[dict[str, Any]] = []
    seen: set[tuple[str, int | None]] = set()

    for row in bindings:
        award_name = (row.get("awardLabel", {}).get("value") or "").strip()
        if not award_name:
            continue

        raw_year = row.get("year", {}).get("value")
        year_val = int(raw_year) if raw_year and str(raw_year).isdigit() else None
        work_title = (row.get("workLabel", {}).get("value") or "").strip() or None

        key = (award_name, year_val)
        if key in seen:
            continue
        seen.add(key)

        awards.append({
            "award_name": award_name,
            "year": year_val,
            "work_title": work_title,
        })

    return awards