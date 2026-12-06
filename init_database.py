import sqlite3
import csv

database : str = "actors_and_movies.db"

sql_create_statements : list[str] = [
    """CREATE TABLE IF NOT EXISTS actors (
        actor_id INTEGER PRIMARY KEY,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        biography TEXT,
        birthdate DATE, 
        ranking INTEGER 
    );""",
    """CREATE TABLE IF NOT EXISTS movies(
        movie_id INTEGER PRIMARY KEY, 
        title TEXT NOT NULL,
        release_year INTEGER,
        rating DOUBLE
    );""",
    """CREATE TABLE IF NOT EXISTS awards(
        award_id INTEGER PRIMARY KEY,
        actor_id INTEGER NOT NULL,
        movie_id INTEGER,
        award_name TEXT NOT NULL,
        year INTEGER,
        FOREIGN KEY (actor_id)
            REFERENCES actors (actor_id),
        FOREIGN KEY (movie_id)
            REFERENCES movies (movie_id)
    );""",
    """CREATE TABLE IF NOT EXISTS actor_movie(
        actor_id INTEGER NOT NULL,
        movie_id INTEGER NOT NULL, 
        PRIMARY KEY (actor_id, movie_id),
        FOREIGN KEY (actor_id)
            REFERENCES actors (actor_id),
        FOREIGN KEY (movie_id)
            REFERENCES movies (movie_id)
    );""",
    """CREATE TABLE IF NOT EXISTS genres(
        genre_id INTEGER NOT NULL PRIMARY KEY,
        title TEXT NOT NULL,
        description TEXT
    );""",
    """CREATE TABLE IF NOT EXISTS movie_genre(
        movie_id INTEGER NOT NULL,
        genre_id INTEGER NOT NULL,
        PRIMARY KEY (genre_id, movie_id),
        FOREIGN KEY (genre_id)
            REFERENCES genres (genre_id),
        FOREIGN KEY (movie_id)
            REFERENCES movies (movie_id)
    );"""

]

#Create the initial state of the database

#open or create database
try:
    with sqlite3.connect(database) as conn:
        print(f"Opened SQLite database with version {sqlite3.sqlite_version} successfully.")

#create tables
        cursor = conn.cursor()

        for statement in sql_create_statements:
            cursor.execute(statement)   

        conn.commit()

except sqlite3.OperationalError as e:
    print("Failed to open database:", e)


#read actors from csv
actors_list: list[tuple[str, str, int]] = []

try:
     with open("popular_actors.csv", "r") as actors_csv:
        reader = csv.reader(actors_csv)

        #escape first line 
        next(reader, None)

        for row in reader:  
            actors_list.append((row[0].strip(), row[1].strip(), int(row[2].strip())))
except Exception as e:
    print("Failed to read actors from csv:", e)


#fill with 50 actors
try:
    with sqlite3.connect(database) as conn:
        cursor = conn.cursor()
        for actor in actors_list:
            cursor.execute("INSERT INTO actors (first_name, last_name, ranking) VALUES (?, ?, ?)", (actor[0], actor[1], actor[2]))
        conn.commit()
except Exception as e:
    print("Failed to import actors from csv:", e)