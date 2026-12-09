import requests
from . import api_connection as api_conn
import config
from classes.actor import Actor
from typing import Any

def get_actor_profiles(token: str | None, actors: list[Actor]) -> list[Actor]:
    if not api_conn.check_token(token): 
        return []

    edited_actors: list[Actor] = []

    for actor in actors:
        response = send_request(
            token = token,
            endpoint = "/search/person",
            params = {"query" : actor.name}
        )
        if response is None:
            continue
        if not response.ok:
            print(f"API error for {actor.name}: {response.status_code}")
            continue

        profile_json = response.json()
        results = profile_json.get("results") or []
        total_results = profile_json.get("total_results")

        if total_results is None:
            total_results = len(results)
        if total_results == 0 or not results:
            print(f"{actor.name} was not found")
            continue

        result_actor: dict
        if total_results > 1:
            most_popular = max(
                results, 
                key = lambda p: p.get("popularity") or 0.0
            )
            result_actor = most_popular
        else:
            result_actor = results[0]

        edited_actor = actor.add_profile_from_json(result_actor)
        edited_actors.append(edited_actor)

    return edited_actors



def send_request(
    token: str | None,
    endpoint: str,
    params: dict[str, Any] | None = None,
    timeout: int = 10,
) -> requests.Response | None:
    if not api_conn.check_token(token):
        return None

    url: str = f"{config.TMDB_BASE_URL}{endpoint}"
    headers: dict[str, str] = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}",
    }

    try:
        return requests.get(
            url,
            params=params,
            headers=headers,
            timeout=timeout,
        )
    except requests.RequestException as e:
        print(f"Request failed for {endpoint}: {e}")
        return None