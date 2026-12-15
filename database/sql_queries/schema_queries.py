#Fileheader
#Define SQLite CREATE TABLE statements for actors, movies, genres, awards, and join tables.


create_actors_table = """
    CREATE TABLE IF NOT EXISTS actors (
        actor_id INTEGER PRIMARY KEY,
        tmdb_actor_id INTEGER UNIQUE,
        wikidata_id TEXT UNIQUE,
        is_synced INTEGER NOT NULL DEFAULT 0,
        image_url TEXT,
        gender INTEGER,
        name TEXT NOT NULL,
        biography TEXT,
        birthdate DATE,
        ranking INTEGER
    );
"""

#wikidata_id is intentionally omitted here because it 
#identifies an award item rather than a specific win
create_awards_table = """
    CREATE TABLE IF NOT EXISTS awards (
        award_id INTEGER PRIMARY KEY,
        actor_id INTEGER NOT NULL,
        movie_id INTEGER,
        award_name TEXT NOT NULL,
        year INTEGER,
        FOREIGN KEY (actor_id)
            REFERENCES actors (actor_id),
        FOREIGN KEY (movie_id)
            REFERENCES movies (movie_id)
    );
"""

create_actor_movie_table = """
    CREATE TABLE IF NOT EXISTS actor_movie (
        actor_id INTEGER NOT NULL,
        movie_id INTEGER NOT NULL,
        PRIMARY KEY (actor_id, movie_id),
        FOREIGN KEY (actor_id)
            REFERENCES actors (actor_id),
        FOREIGN KEY (movie_id)
            REFERENCES movies (movie_id)
    );
"""

create_genres_table = """
    CREATE TABLE IF NOT EXISTS genres (
        genre_id INTEGER NOT NULL PRIMARY KEY,
        tmdb_id INTEGER UNIQUE,
        title TEXT NOT NULL
    );
"""

create_movies_table = """
    CREATE TABLE IF NOT EXISTS movies (
        movie_id INTEGER PRIMARY KEY,
        tmdb_movie_id INTEGER UNIQUE,
        title TEXT NOT NULL,
        release_date DATE,
        rating DOUBLE
    );
"""

create_movie_genre_table = """
    CREATE TABLE IF NOT EXISTS movie_genre (
        movie_id INTEGER NOT NULL,
        genre_id INTEGER NOT NULL,
        PRIMARY KEY (genre_id, movie_id),
        FOREIGN KEY (genre_id)
            REFERENCES genres (genre_id),
        FOREIGN KEY (movie_id)
            REFERENCES movies (movie_id)
    );
"""