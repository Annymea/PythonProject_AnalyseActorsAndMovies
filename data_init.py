from PythonProject_AnalyseActorsAndMovies.database import database_init_functions
from database import database_functions, database_analytic
from api import api_functions
from classes.actor import Actor
from api import wikidata_api_connection


def initial_data_import_from_csv() -> bool:
    if not database_init_functions.create_database():
        print("Could not create database.")
        return False

    existing_actors = database_functions.get_all_actors()
    if existing_actors:
        print(f"{len(existing_actors)} actors already in DB, skipping CSV import.")
        return True

    actors_list = database_init_functions.read_actors_from_csv()
    if not actors_list:
        print("Could not read actors from CSV.")
        return False

    if not database_init_functions.import_actors_to_db(actors_list):
        print("Could not import CSV actors into DB.")
        return False

    return True


def _sync_single_actor(token: str, actor: Actor) -> bool:
    label = f"{actor.name} (id={actor.internal_id}, tmdb_id={actor.tmdb_id})"
    if actor.tmdb_id is None:
        print(f"[WARN] Skipping movies for {label}: missing tmdb_id.")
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


def add_tmdb_data_to_actors(token: str | None) -> list[Actor]:
    if not token:
        print("No TMDB token available, skipping API sync.")
        return database_functions.get_all_actors()

    actors = database_functions.get_all_actors()
    if not actors:
        print("No actors in DB to sync.")
        return []

    actors = api_functions.get_actor_profiles(token, actors)
    if not database_functions.update_actors_with_profile(actors):
        print("Failed to update actor profiles.")
        return []

    actors = api_functions.get_actor_details(token, actors)
    if not database_functions.update_actors_with_details(actors):
        print("Failed to update actor details.")
        return []

    genres = api_functions.get_movie_genres(token)
    if not database_functions.import_genres(genres):
        print("Failed to import genres.")
        return []

    for actor in actors:
        if not _sync_single_actor(token, actor):
            return []

    return database_functions.get_all_actors()

def add_wikidata_awards_to_actors(limit: int | None = None) -> bool:
    actors = database_functions.get_all_actors()
    if not actors:
        print("No actors in DB to fetch awards for.")
        return False

    target_actors = actors[:limit] if limit is not None else actors

    for actor in target_actors:
        if actor.internal_id is None:
            continue

        # Falls bereits Awards in der DB liegen, beim erneuten Start überspringen
        existing_awards = database_analytic.get_actor_awards(actor.internal_id)
        if existing_awards:
            continue

        awards = wikidata_api_connection.get_actor_awards_from_wikidata(actor)
        if not database_functions.import_actor_awards(actor.internal_id, awards):
            print(f"Failed to save awards for {actor.name}.")
            return False

    return True