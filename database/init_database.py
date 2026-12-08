import sqlite3
import csv
from . import sql_create_queries as sql_create
from . import sql_import_queries as sql_import
import config
from classes.actor import Actor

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
        with sqlite3.connect(config.DB_PATH) as conn:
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


def read_actors_from_csv() -> list[Actor]:
    #read actors from csv
    actors_list: list[Actor] = []

    try:
        with open(config.CSV_PATH, "r") as actors_csv:
            reader = csv.reader(actors_csv)

            #escape first line 
            next(reader, None)

            for row in reader:  
                actors_list.append(Actor.from_csv_row(row))

            return actors_list
    except Exception as e:
        print("Failed to read actors from csv:", e)
        return []


def import_actors_to_db(actors: list[Actor]) -> bool:
    #fill with 50 actors
    if not actors:
        return False
    try:
        with sqlite3.connect(config.DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.executemany(
                sql_import.insert_base_into_actors, 
                Actor.to_db_base_insert_rows(actors)
            )
            conn.commit()
        return True
    except Exception as e:
        print("Failed to import actors from csv:", e)
        return False

