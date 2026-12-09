import requests
from . import api_connection as api_conn
import config
from classes.actor import Actor
from classes.movie import Movie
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

def get_actor_details(token: str | None, actors: list[Actor]) -> list[Actor]:
    if not api_conn.check_token(token):
        return []
    
    edited_actors: list[Actor] = []
    for actor in actors:
        if actor.tmdb_id is None:
            continue
        response = send_request(
            token = token,
            endpoint = f"/person/{actor.tmdb_id}",
        )
        if response is None:
            continue
        if not response.ok:
            print(f"API error for {actor.name}: {response.status_code}")
            continue

        details_json = response.json()
        edited_actors.append(actor.add_profile_details_from_json(details_json))

    return edited_actors


def get_movies_of_actor(token: str | None, actor: Actor) -> list[Movie]:
    if not api_conn.check_token(token):
        return []

    if actor.tmdb_id is None:
        return []
    response = send_request(
        token = token,
        endpoint = f"/person/{actor.tmdb_id}/movie_credits",
    )
    if response is None:
        return []
    if not response.ok:
        print(f"API error for {actor.name}: {response.status_code}")
        return []

    movies_json = response.json()
    acted_in = movies_json.get("cast") or []
    if not acted_in:
        return []

    result: list[Movie] = []
    for movie_data in acted_in:
        movie_obj = Movie.from_json(movie_data)
        if movie_obj is not None:
            result.append(movie_obj)

    return result


def get_movie_genres(token: str | None) -> list[tuple[int, str]]:
    if not api_conn.check_token(token):
        return []

    response = send_request(
        token=token,
        endpoint="/genre/movie/list",
    )
    if response is None:
        return []
    if not response.ok:
        print(f"API error while fetching genres: {response.status_code}")
        return []

    genres_json = response.json()
    genres_data = genres_json.get("genres") or []
    if not genres_data:
        return []

    genres_by_tmdb_id: list[tuple[int, str]] = []
    for genre_data in genres_data:
        genre_id = genre_data.get("id")
        name = (genre_data.get("name") or "").strip()
        if genre_id is not None and name:
            genres_by_tmdb_id.append((int(genre_id), name))

    return genres_by_tmdb_id

    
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



