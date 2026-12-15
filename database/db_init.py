import csv
import sqlite3

from api import tmdb_connection
from api import tmdb_functions
from classes.actor import Actor
import config
from database.sql_queries import schema_queries as sql_create
from database.sql_queries import import_queries as sql_import
from database.db_functions import actor_db, movies_db


#Fileheader
#Initialize SQLite tables, import initial actors from CSV, and load global movie genres once.



#Tables required by the application schema
SQL_CREATE_STATEMENTS: list[str] = [
    sql_create.create_actors_table,
    sql_create.create_movies_table,
    sql_create.create_awards_table,
    sql_create.create_genres_table,
    sql_create.create_movie_genre_table,
    sql_create.create_actor_movie_table,
]


#Initialize schema, initial CSV actors, and global movie genres on startup.
def init_database() -> bool:
    if not create_database():
        return False

    #TODO: Decide how to handle mismatched or changed actor lists in existing DBs
    existing_actors = actor_db.get_all_actors()
    if existing_actors:
        print(f"{len(existing_actors)} actors already in DB, skipping CSV import.")
    else:
        initial_actors: list[Actor] = read_actors_from_csv()
        if not initial_actors:
            return False

        if not import_actors_to_db(initial_actors):
            return False

    #Populate global genres once so genre charts and top-movie labels work on demand
    _ensure_genres_loaded()
    return True


#Create all SQLite tables if they do not exist yet.
def create_database() -> bool:
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        with conn:
            cursor = conn.cursor()
            for statement in SQL_CREATE_STATEMENTS:
                cursor.execute(statement)
        return True
    except sqlite3.OperationalError as e:
        print(f"Failed to open or create database: {e}")
        return False
    finally:
        if conn is not None:
            conn.close()


#Read initial actor records from the configured CSV file.
def read_actors_from_csv() -> list[Actor]:
    actors_list: list[Actor] = []

    try:
        with open(config.CSV_PATH, "r", encoding="utf-8", newline="") as actors_csv:
            reader = csv.reader(actors_csv)
            #Skip header row
            next(reader, None)

            for row in reader:
                if row:
                    actors_list.append(Actor.from_csv_row(row))

        return actors_list
    except Exception as e:
        print(f"Failed to read actors from csv: {e}")
        return []


#Insert initial base actor rows into the actors table.
def import_actors_to_db(actors: list[Actor]) -> bool:
    if not actors:
        return False

    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        with conn:
            cursor = conn.cursor()
            cursor.executemany(
                sql_import.insert_base_into_actors,
                Actor.to_db_base_insert_rows(actors),
            )
        return True
    except Exception as e:
        print(f"Failed to import actors from csv: {e}")
        return False
    finally:
        if conn is not None:
            conn.close()


#Fetch and store movie genres once if the genres table is still empty.
def _ensure_genres_loaded() -> None:
    if _has_existing_genres():
        return

    token = tmdb_connection.init_api_connection()
    if not token:
        print("No TMDB token available, skipping genre import.")
        return

    genres = tmdb_functions.get_movie_genres(token)
    if not genres:
        print("No genres returned from TMDB.")
        return

    if movies_db.import_genres(genres):
        print(f"Imported {len(genres)} movie genres into DB.")


#Check whether the genres table already contains records.
def _has_existing_genres() -> bool:
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        row = conn.execute("SELECT COUNT(*) FROM genres;").fetchone()
        return row is not None and int(row[0]) > 0
    except Exception as e:
        print(f"Failed to check existing genres: {e}")
        return False
    finally:
        if conn is not None:
            conn.close()