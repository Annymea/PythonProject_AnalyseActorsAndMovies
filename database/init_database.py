import sqlite3
import csv
from . import sql_create_queries as sql_create
from pathlib import Path

BASE_DIR: Path = Path(__file__).resolve().parent
DEFAULT_DB_PATH: Path = BASE_DIR / "actors_and_movies.db"
DEFAULT_CSV_PATH: Path = BASE_DIR / "popular_actors.csv"

sql_create_statements : list[str] = [
   sql_create.create_actors_table,
   sql_create.create_movies_table,
   sql_create.create_awards_table,
   sql_create.create_genres_table,
   sql_create.create_movie_genre_table,
   sql_create.create_actor_movie_table
]


def create_database() -> bool:
    #open or create database
    try:
        with sqlite3.connect(DEFAULT_DB_PATH) as conn:
            print(f"Opened SQLite database with version {sqlite3.sqlite_version} successfully.")

    #create tables
            cursor = conn.cursor()

            for statement in sql_create_statements:
                cursor.execute(statement)   

            conn.commit()
        return True

    except sqlite3.OperationalError as e:
        print("Failed to open database:", e)
        return False

def read_actors_from_csv() -> list[tuple[str, str, int]]:
    #read actors from csv
    actors_list: list[tuple[str, str, int]] = []

    try:
        with open(DEFAULT_CSV_PATH, "r") as actors_csv:
            reader = csv.reader(actors_csv)

            #escape first line 
            next(reader, None)

            for row in reader:  
                actors_list.append((row[0].strip(), row[1].strip(), int(row[2].strip())))

            return actors_list
    except Exception as e:
        print("Failed to read actors from csv:", e)
        return []

def import_actors_to_db(actors: list[tuple[str, str, int]]) -> bool:
    #fill with 50 actors
    if not actors:
        return False
    try:
        with sqlite3.connect(DEFAULT_DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.executemany(
                "INSERT INTO actors (first_name, last_name, ranking) VALUES (?, ?, ?)",
                actors,
            )
            conn.commit()
        return True
    except Exception as e:
        print("Failed to import actors from csv:", e)
        return False