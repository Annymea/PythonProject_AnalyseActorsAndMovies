import requests
from . import api_connection as api_conn
import config
from classes.actor import Actor

def get_actor_profiles(token: str, actors: list[Actor]):
    if not api_conn.check_token(token): return []

    url: str = f"{config.TMDB_BASE_URL}/search/person"
    headers: dict[str, str] = {
            "accept": "application/json",
            "Authorization": f"Bearer {token}",
        }

    response = requests.get(url, params={"query": f"{actors[0].name}"}, headers=headers, timeout=10)
    my_json = response.json()
    print(my_json["results"][0]["name"])