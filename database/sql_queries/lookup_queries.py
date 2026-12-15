#Fileheader
#Define SQLite SELECT queries to fetch actors and resolve internal IDs from TMDB IDs.



get_all_actor = """
    SELECT *
    FROM actors;
"""

get_genre_id_by_tmdb_id = """
    SELECT genre_id
    FROM genres
    WHERE tmdb_id = ?;
"""

get_movie_id_by_tmdb_id = """
    SELECT movie_id
    FROM movies
    WHERE tmdb_movie_id = ?;
"""

get_actor_by_id = """
    SELECT *
    FROM actors
    WHERE actor_id = ?;
"""