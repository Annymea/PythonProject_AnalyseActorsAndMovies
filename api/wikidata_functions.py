import time
from typing import Any
import requests

from classes.actor import Actor
from . import api_config


#Send a SPARQL query to Wikidata and return the raw result bindings.
def _send_sparql_request(
    query: str, timeout: int = api_config.REQUEST_TIMEOUT_SECONDS
) -> list[dict[str, Any]]:
    headers = {
        "Accept": "application/sparql-results+json",
        "User-Agent": api_config.WIKIDATA_USER_AGENT,
    }
    try:
        response = requests.get(
            api_config.WIKIDATA_SPARQL_URL,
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


#Extract a Wikidata Q-ID (e.g. 'Q103664') from an entity URI, or return None.
def _parse_wikidata_q_id(award_uri: str | None) -> str | None:
    if not award_uri:
        return None
    q_code = award_uri.rstrip("/").split("/")[-1].strip()
    return q_code if q_code.startswith("Q") and q_code[1:].isdigit() else None


#Build the SPARQL query to fetch awards, years, and related works for an actor.
def _build_awards_query(actor: Actor) -> str:
    safe_name = actor.name.replace('"', '\\"')

    birth_filter = ""
    if actor.birthdate and len(actor.birthdate) >= 4 and actor.birthdate[:4].isdigit():
        birth_year = int(actor.birthdate[:4])
        birth_filter = f"""
        OPTIONAL {{ ?person wdt:P569 ?dob . BIND(YEAR(?dob) AS ?birthYear) }}
        FILTER(!BOUND(?birthYear) || ABS(?birthYear - {birth_year}) <= 2)
        """

    return f"""
    SELECT DISTINCT ?award ?awardLabel ?year ?workLabel WHERE {{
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


#Fetch and deduplicate awards for a given actor from Wikidata.
def get_actor_awards_from_wikidata(
    actor: Actor, sleep_seconds: float = 0.3
) -> list[dict[str, Any]]:
    query = _build_awards_query(actor)
    bindings = _send_sparql_request(query)
    if sleep_seconds > 0:
        time.sleep(sleep_seconds)

    awards: list[dict[str, Any]] = []
    seen: set[tuple[str | None, str, int | None]] = set()

    for row in bindings:
        award_name = (row.get("awardLabel", {}).get("value") or "").strip()
        if not award_name:
            continue

        award_uri = row.get("award", {}).get("value")
        q_id = _parse_wikidata_q_id(award_uri)
        numeric_id = int(q_id[1:]) if q_id else None

        raw_year = row.get("year", {}).get("value")
        year_val = int(raw_year) if raw_year and str(raw_year).isdigit() else None
        work_title = (row.get("workLabel", {}).get("value") or "").strip() or None

        key = (q_id, award_name, year_val)
        if key in seen:
            continue
        seen.add(key)

        awards.append(
            {
                "wikidata_q_id": q_id,
                "wikidata_numeric_id": numeric_id,
                "award_name": award_name,
                "year": year_val,
                "work_title": work_title,
            }
        )

    return awards