
#Fileheader
#Define SQLite INSERT and UPDATE queries for importing actors, movies, genres, awards, and links.

insert_base_into_actors = """
    INSERT INTO actors 
    (name, ranking) 
    VALUES (?, ?)
"""

update_actor_profile = """
    UPDATE actors
    SET tmdb_actor_id = ?,
        image_url = ?
    WHERE actor_id = ?;
"""

update_actor_details = """
    UPDATE actors
    SET biography = ?,
        birthdate = ?,
        gender = ?
    WHERE actor_id = ?;
"""

mark_actor_as_synced = """
    UPDATE actors
    SET is_synced = 1
    WHERE actor_id = ?;
"""

insert_or_ignore_movie_returning = """
    INSERT OR IGNORE INTO movies (tmdb_movie_id, title, release_date, rating)
    VALUES (?, ?, ?, ?)
    RETURNING movie_id;
"""

insert_or_ignore_actor_movie = """
    INSERT OR IGNORE INTO actor_movie (actor_id, movie_id)
    VALUES (?, ?);
"""

insert_or_ignore_genre = """
    INSERT OR IGNORE INTO genres (tmdb_id, title)
    VALUES (?, ?);
"""

insert_or_ignore_movie_genre = """
    INSERT OR IGNORE INTO movie_genre (movie_id, genre_id)
    VALUES (?, ?);
"""

insert_award_if_not_exists = """
    INSERT INTO awards (actor_id, movie_id, award_name, year)
    SELECT ?, ?, ?, ?
    WHERE NOT EXISTS (
        SELECT 1
        FROM awards
        WHERE actor_id = ?
        AND award_name = ?
        AND (year IS ? OR year = ?)
    );
"""