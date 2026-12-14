from api import api_connection, api_functions, wikidata_api_connection
from classes.actor import Actor
from database import database_functions


#Load missing actor profile, details, movies, and awards on demand into SQLite.
def ensure_actor_loaded(actor_id: int) -> None:
    actor = database_functions.get_actor_by_id(actor_id)
    if actor is None or actor.is_synced:
        return

    token = api_connection.init_api_connection()
    if not token:
        print("No TMDB token available, skipping sync.")
        return

    #1. Profile data
    actors = api_functions.get_actor_profiles(token, [actor])
    if not actors:
        print(f"No TMDB profile found for {actor.name}.")
        return
    if not database_functions.update_actors_with_profile(actors):
        return

    #2. Profile details
    actors = api_functions.get_actor_details(token, actors)
    if not actors:
        print(f"No TMDB details found for {actor.name}.")
        return
    if not database_functions.update_actors_with_details(actors):
        return

    #3. Movies and genre links
    if not _sync_single_actor(token, actors[0]):
        return

    #Reload actor so updated fields (such as birthdate) are available for Wikidata
    actor = database_functions.get_actor_by_id(actor_id)
    if actor is None:
        return

    #4. Awards from Wikidata
    awards = wikidata_api_connection.get_actor_awards_from_wikidata(actor)
    if not database_functions.import_actor_awards(actor_id, awards):
        return

    #Mark actor synced only after all steps succeed
    database_functions.mark_actor_as_synced(actor_id)


#Fetch movies for a single actor and persist movie, join, and genre links.
def _sync_single_actor(token: str, actor: Actor) -> bool:
    label = f"{actor.name} (id={actor.internal_id}, tmdb_id={actor.tmdb_id})"
    if actor.tmdb_id is None:
        print(f"Skipping movies for {label}: missing tmdb_id.")
        return True

    movies = api_functions.get_movies_of_actor(token, actor)
    movie_ids = database_functions.import_movies(movies)
    actor.movie_ids = movie_ids

    if movies and not movie_ids:
        print(f"Failed to import movies for {label}.")
        return False

    if actor.internal_id is not None and not database_functions.link_actor_movies(actor.internal_id, movie_ids):
        print(f"Failed to link actor_movie for {label}.")
        return False

    if not database_functions.link_movie_genres(movies):
        print(f"Failed to link movie_genre for {label}.")
        return False

    return True