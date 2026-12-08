import requests
from . import api_connection as api_conn
import config

def get_actor_profiles(token: str, actor_names: list[tuple[str, str]]):
    if not api_conn.check_token(token): return []

    url: str = f"{config.TMDB_BASE_URL}/search/person"
    headers: dict[str, str] = {
            "accept": "application/json",
            "Authorization": f"Bearer {token}",
        }

    response = requests.get(url, params={"query": f"{actor_names[0][0]} {actor_names[0][1]}"}, headers=headers, timeout=10)
    my_json = response.json()
    print(my_json["results"][0]["known_for_department"])