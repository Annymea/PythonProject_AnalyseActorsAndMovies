from typing import Any
import requests

from classes.actor import Actor
from classes.movie import Movie
from . import api_config
from . import tmdb_connection as api_conn

#Fileheader
#Fetch actor profiles, biographical details, movie credits, and genres from the TMDB API.


#Fetch TMDB profile matches for a list of actors and attach IDs and portrait paths.
def get_actor_profiles(token: str | None, actors: list[Actor]) -> list[Actor]:
    if not api_conn.check_token(token):
        return []

    edited_actors: list[Actor] = []

    for actor in actors:
        response = send_request(
            token = token,
            endpoint = api_config.TMDB_SEARCH_PERSON_ENDPOINT,
            params={"query": actor.name},
        )
        if response is None:
            continue
        if not response.ok:
            print(f"API error for {actor.name}: {response.status_code}")
            continue

        profile_json = response.json()
        results = profile_json.get("results") or []
        if not results:
            print(f"{actor.name} was not found")
            continue

        #Select the most popular match when multiple people share a name
        best_match = max(results, key=lambda person: person.get("popularity") or 0.0)
        edited_actors.append(actor.add_profile_from_json(best_match))

    return edited_actors


#Fetch biographical details from TMDB for actors that already have a TMDB ID.
def get_actor_details(token: str | None, actors: list[Actor]) -> list[Actor]:
    if not api_conn.check_token(token):
        return []

    edited_actors: list[Actor] = []

    for actor in actors:
        if actor.tmdb_id is None:
            continue

        response = send_request(
            token=token,
            endpoint= api_config.TMDB_PERSON_DETAILS_ENDPOINT.format(
                actor_id=actor.tmdb_id
            ),
        )
        if response is None:
            continue
        if not response.ok:
            print(f"API error for {actor.name}: {response.status_code}")
            continue

        details_json = response.json()
        edited_actors.append(actor.add_profile_details_from_json(details_json))

    return edited_actors


#Fetch all cast movie credits from TMDB for a single actor.
def get_movies_of_actor(token: str | None, actor: Actor) -> list[Movie]:
    if not api_conn.check_token(token) or actor.tmdb_id is None:
        return []

    response = send_request(
        token = token,
        endpoint = api_config.TMDB_PERSON_MOVIE_CREDITS_ENDPOINT.format(
            actor_id=actor.tmdb_id
        ),
    )
    if response is None:
        return []
    if not response.ok:
        print(f"API error for {actor.name}: {response.status_code}")
        return []

    acted_in = response.json().get("cast") or []
    movies: list[Movie] = []
    for movie_data in acted_in:
        movie_obj = Movie.from_json(movie_data)
        if movie_obj is not None:
            movies.append(movie_obj)

    return movies


#Fetch the global list of TMDB movie genres as (tmdb_id, name) tuples.
def get_movie_genres(token: str | None) -> list[tuple[int, str]]:
    if not api_conn.check_token(token):
        return []

    response = send_request(
        token = token,
        endpoint = api_config.TMDB_MOVIE_GENRES_ENDPOINT
    )
    if response is None:
        return []
    if not response.ok:
        print(f"API error while fetching genres: {response.status_code}")
        return []

    genres_data = response.json().get("genres") or []
    genres_by_tmdb_id: list[tuple[int, str]] = []
    for genre_data in genres_data:
        genre_id = genre_data.get("id")
        name = (genre_data.get("name") or "").strip()
        if genre_id is not None and name:
            genres_by_tmdb_id.append((int(genre_id), name))

    return genres_by_tmdb_id


#Send an authenticated GET request to a TMDB API endpoint.
def send_request(
    token: str | None,
    endpoint: str,
    params: dict[str, Any] | None = None,
    timeout: int = api_config.REQUEST_TIMEOUT_SECONDS,
) -> requests.Response | None:
    if not api_conn.check_token(token):
        return None

    url = f"{api_config.TMDB_BASE_URL}{endpoint}"
    headers = {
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