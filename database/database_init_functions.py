import sqlite3
import csv
from . import sql_create_queries as sql_create
from . import sql_import_queries as sql_import
from . import database_functions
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

#This skript gives the functions which are nessecary to initialize the database with the 
#first actors to show in the app

#The actors imported come from the file specified in the config.py.
#While testing this is the popular_actors_reduced.csv to reduce wait times and api traffic.
#For the final result it should be switched to popular_actors.csv to get the full list of 50 actors.

def init_database() -> bool:
    if not create_database(): 
        return False

    #todo: what to do, when there are not the correct actors
    #some options
    #-wipe the data 
    #-check if the actors in the database are equivalent to those in the csv
    #-check only the length of the existing actors
    existing_actors = database_functions.get_all_actors()
    if existing_actors:
        print(f"{len(existing_actors)} actors already in DB, skipping CSV import.")
        return True

    initial_actors: list[Actor] = read_actors_from_csv()
    if not initial_actors:
        return False

    if not import_actors_to_db(initial_actors):
        return False

    return True


def create_database() -> bool:
    try:
        with sqlite3.connect(config.DB_PATH) as conn:
            cursor = conn.cursor()

            for statement in sql_create_statements:
                cursor.execute(statement)   

            conn.commit()
        return True

    except sqlite3.OperationalError as e:
        print("[Error]: Failed to open or create database:", e)
        return False
    finally:
        if conn is not None:
            conn.close()


def read_actors_from_csv() -> list[Actor]:
    actors_list: list[Actor] = []

    try:
        with open(config.CSV_PATH, "r") as actors_csv:
            reader = csv.reader(actors_csv)

            #escape first line because the is the table header
            next(reader, None)

            for row in reader:  
                actors_list.append(Actor.from_csv_row(row))

            return actors_list
    except Exception as e:
        print("[Error:] Failed to read actors from csv:", e)
        return []


def import_actors_to_db(actors: list[Actor]) -> bool:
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
        print("[Error]: Failed to import actors from csv:", e)
        return False
    finally:
        if conn is not None:
            conn.close()
