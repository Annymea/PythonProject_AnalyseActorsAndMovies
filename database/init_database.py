import sqlite3
import csv
import sql_create_queries as sql_create

database : str = "actors_and_movies.db"

sql_create_statements : list[str] = [
   sql_create.create_actors_table,
   sql_create.create_movies_table,
   sql_create.create_awards_table,
   sql_create.create_genres_table,
   sql_create.create_movie_genre_table,
   sql_create.create_actor_movie_table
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
     with open(".\\popular_actors.csv", "r") as actors_csv:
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