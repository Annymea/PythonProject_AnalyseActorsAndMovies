get_average_rating_of_actor = """
        SELECT AVG(m.rating)
        FROM movies m
        JOIN actor_movie am ON m.movie_id = am.movie_id
        WHERE am.actor_id = ?
          AND m.rating IS NOT NULL
          AND NOT EXISTS (
            SELECT 1
            FROM movie_genre mg_doc
            JOIN genres g_doc ON mg_doc.genre_id = g_doc.genre_id
            WHERE mg_doc.movie_id = m.movie_id
              AND g_doc.title = 'Documentary'
          );
    """

get_top_movies_of_actor = """
        SELECT
            m.movie_id,
            m.tmdb_movie_id,
            m.title,
            m.release_date,
            m.rating,
            GROUP_CONCAT(DISTINCT g.title) AS genres
        FROM movies m
        JOIN actor_movie am ON m.movie_id = am.movie_id
        LEFT JOIN movie_genre mg ON m.movie_id = mg.movie_id
        LEFT JOIN genres g ON mg.genre_id = g.genre_id
        WHERE am.actor_id = ?
          AND m.rating IS NOT NULL
          AND NOT EXISTS (
              SELECT 1
              FROM movie_genre mg_doc
              JOIN genres g_doc ON mg_doc.genre_id = g_doc.genre_id
              WHERE mg_doc.movie_id = m.movie_id
                AND g_doc.title = 'Documentary'
          )
        GROUP BY m.movie_id, m.tmdb_movie_id, m.title, m.release_date, m.rating
        ORDER BY m.rating DESC, m.release_date DESC
        LIMIT ?;
    """