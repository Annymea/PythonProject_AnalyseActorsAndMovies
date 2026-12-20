import time
import requests
from typing import Any

from classes.actor import Actor
from . import api_config


# Send a SPARQL query to Wikidata and return the raw result bindings.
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


# Build a SPARQL query matching the actor by TMDB person ID (P4985) or by name.
def _build_awards_query(actor: Actor, use_tmdb_id: bool = True) -> str:
    if use_tmdb_id and actor.tmdb_id is not None:
        person_match = f'?person wdt:P4985 "{actor.tmdb_id}" .'
    else:
        safe_name = actor.name.replace('"', '\\"')
        birth_filter = ""
        if actor.birthdate and len(actor.birthdate) >= 4 and actor.birthdate[:4].isdigit():
            birth_year = int(actor.birthdate[:4])
            birth_filter = f"""
            OPTIONAL {{ ?person wdt:P569 ?dob . BIND(YEAR(?dob) AS ?birthYear) }}
            FILTER(!BOUND(?birthYear) || ABS(?birthYear - {birth_year}) <= 2)
            """
        person_match = f"""
        VALUES ?occupation {{
          wd:Q33999    # actor
          wd:Q10800557 # film actor
          wd:Q10798782 # television actor
          wd:Q2405480  # voice actor
          wd:Q2259451  # stage actor
        }}
        ?person rdfs:label "{safe_name}"@en ;
                wdt:P106 ?occupation .
        {birth_filter}
        """

    return f"""
    SELECT DISTINCT ?awardLabel ?year ?workLabel WHERE {{
      {person_match}
      ?person p:P166 ?awardStmt .
      ?awardStmt ps:P166 ?award .

      OPTIONAL {{
        ?awardStmt pq:P585 ?pointDate .
        FILTER(isLiteral(?pointDate))
      }}
      OPTIONAL {{
        ?awardStmt pq:P580 ?startDate .
        FILTER(isLiteral(?startDate))
      }}
      OPTIONAL {{
        ?awardStmt pq:P805 ?ceremony .
        ?ceremony wdt:P585 ?ceremonyDate .
        FILTER(isLiteral(?ceremonyDate))
      }}
      BIND(YEAR(COALESCE(?pointDate, ?ceremonyDate, ?startDate)) AS ?year)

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


# Fetch and deduplicate awards for a given actor from Wikidata.
def get_actor_awards_from_wikidata(
    actor: Actor, sleep_seconds: float = 0.3
) -> list[dict[str, Any]]:
    bindings: list[dict[str, Any]] = []

    if actor.tmdb_id is not None:
        bindings = _send_sparql_request(_build_awards_query(actor, use_tmdb_id=True))

    if not bindings:
        bindings = _send_sparql_request(_build_awards_query(actor, use_tmdb_id=False))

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

        awards.append(
            {
                "award_name": award_name,
                "year": year_val,
                "work_title": work_title,
            }
        )

    return awards