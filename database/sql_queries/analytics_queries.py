#Fileheader
#Define SQLite queries for actor ratings, filmographies, genre counts, yearly averages, and awards.

#Calculate overall average rating for an actor excluding unrated movies and documentaries.
get_average_rating_of_actor = """
  SELECT AVG(m.rating)
  FROM movies m
  JOIN actor_movie am ON m.movie_id = am.movie_id
  WHERE am.actor_id = ?
    AND m.rating IS NOT NULL
    AND m.rating > 0
    AND NOT EXISTS (
      SELECT 1
      FROM movie_genre mg_doc
      JOIN genres g_doc ON mg_doc.genre_id = g_doc.genre_id
      WHERE mg_doc.movie_id = m.movie_id
        AND g_doc.title = 'Documentary'
    );
  """

#Fetch top-rated movies for an actor with aggregated genres, excluding unrated movies and documentaries.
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
    AND m.rating > 0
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

#Fetch all movies linked to an actor ordered by release date and title.
get_all_movies_of_actor = """
  SELECT
      m.movie_id,
      m.tmdb_movie_id,
      m.title,
      m.release_date,
      m.rating
  FROM movies m
  JOIN actor_movie am ON m.movie_id = am.movie_id
  WHERE am.actor_id = ?
  ORDER BY
      CASE WHEN m.release_date IS NULL OR m.release_date = '' THEN 1 ELSE 0 END,
      m.release_date ASC,
      m.title ASC;
  """

#Count movies per genre for an actor excluding documentaries.
get_genre_counts_of_actor = """
  SELECT
      g.title AS genre_title,
      COUNT(*) AS movie_count
  FROM genres g
  JOIN movie_genre mg ON g.genre_id = mg.genre_id
  JOIN actor_movie am ON mg.movie_id = am.movie_id
  WHERE am.actor_id = ?
  AND NOT EXISTS (
      SELECT 1
      FROM movie_genre mg_doc
      JOIN genres g_doc ON mg_doc.genre_id = g_doc.genre_id
      WHERE mg_doc.movie_id = mg.movie_id
      AND g_doc.title = 'Documentary'
  )
  GROUP BY g.genre_id, g.title
  ORDER BY movie_count DESC, g.title ASC;
  """

#Calculate yearly average ratings and movie counts excluding unrated movies and documentaries.
get_yearly_average_rating_of_actor = """
  SELECT
      SUBSTR(m.release_date, 1, 4) AS release_year,
      AVG(m.rating) AS avg_rating,
      COUNT(*) AS movie_count
  FROM movies m
  JOIN actor_movie am ON m.movie_id = am.movie_id
  WHERE am.actor_id = ?
  AND m.rating IS NOT NULL
  AND m.rating > 0
  AND m.release_date IS NOT NULL
  AND LENGTH(SUBSTR(m.release_date, 1, 4)) = 4
  AND SUBSTR(m.release_date, 1, 4) GLOB '[0-9][0-9][0-9][0-9]'
  AND NOT EXISTS (
      SELECT 1
      FROM movie_genre mg_doc
      JOIN genres g_doc ON mg_doc.genre_id = g_doc.genre_id
      WHERE mg_doc.movie_id = m.movie_id
      AND g_doc.title = 'Documentary'
  )
  GROUP BY release_year
  ORDER BY release_year ASC;
  """

#Fetch all awards for an actor with optional linked movie title.
get_awards_of_actor = """
SELECT
    a.award_id,
    a.award_name,
    a.year,
    m.title AS movie_title
FROM awards a
LEFT JOIN movies m ON a.movie_id = m.movie_id
WHERE a.actor_id = ?
ORDER BY
    CASE WHEN a.year IS NULL THEN 1 ELSE 0 END,
    a.year DESC,
    a.award_name ASC;
"""