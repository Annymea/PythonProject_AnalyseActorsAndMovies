import sqlite3
from dataclasses import dataclass, field

import config
from classes.movie import Movie
from database.sql_queries import analytics_queries

#Fileheader
#Query SQLite to compute actor rating averages, top movies, filmographies, genre counts, and awards.


@dataclass
class TopMovieResult:
    movie: Movie
    genres: list[str] = field(default_factory=list)


#Open a SQLite connection to the configured database path.
def _connect_db(as_row: bool = False) -> sqlite3.Connection:
    conn = sqlite3.connect(config.DB_PATH)
    if as_row:
        conn.row_factory = sqlite3.Row
    return conn


#Normalize positive movie ratings and treat missing or 0.0 ratings as None.
def _parse_valid_rating(raw_rating: float | int | None) -> float | None:
    if raw_rating is None:
        return None
    rating_val = float(raw_rating)
    return rating_val if rating_val > 0 else None


#Calculate the overall average rating for an actor rounded to two decimals.
def get_actor_average_rating(actor_id: int) -> float | None:
    conn: sqlite3.Connection | None = None
    try:
        conn = _connect_db()
        row = conn.execute(
            analytics_queries.get_average_rating_of_actor,
            (actor_id,),
        ).fetchone()
        if row is None or row[0] is None:
            return None
        return round(float(row[0]), 2)
    except Exception as e:
        print(f"Failed to calculate average rating for actor_id={actor_id}: {e}")
        return None
    finally:
        if conn is not None:
            conn.close()


#Fetch the top-rated movies for an actor including associated genre names.
def get_actor_top_movies(actor_id: int, limit: int = 5) -> list[TopMovieResult]:
    conn: sqlite3.Connection | None = None
    try:
        conn = _connect_db(as_row=True)
        rows = conn.execute(
            analytics_queries.get_top_movies_of_actor,
            (actor_id, limit),
        ).fetchall()

        top_movies: list[TopMovieResult] = []
        for row in rows:
            movie = Movie(
                tmdb_id=int(row["tmdb_movie_id"]),
                title=row["title"],
                id=int(row["movie_id"]) if row["movie_id"] is not None else None,
                release_date=row["release_date"],
                rating=_parse_valid_rating(row["rating"]),
            )
            #Split aggregated genre titles from GROUP_CONCAT into clean names
            raw_genres = row["genres"] if "genres" in row.keys() and row["genres"] else ""
            genre_names = [g.strip() for g in str(raw_genres).split(",") if g.strip()]
            top_movies.append(TopMovieResult(movie=movie, genres=genre_names))

        return top_movies
    except Exception as e:
        print(f"Failed to load top movies for actor_id={actor_id}: {e}")
        return []
    finally:
        if conn is not None:
            conn.close()


#Fetch all movies linked to an actor as Movie objects.
def get_actor_all_movies(actor_id: int) -> list[Movie]:
    conn: sqlite3.Connection | None = None
    try:
        conn = _connect_db(as_row=True)
        rows = conn.execute(
            analytics_queries.get_all_movies_of_actor,
            (actor_id,),
        ).fetchall()

        return [
            Movie(
                tmdb_id=int(row["tmdb_movie_id"]),
                title=row["title"],
                id=int(row["movie_id"]) if row["movie_id"] is not None else None,
                release_date=row["release_date"],
                rating=_parse_valid_rating(row["rating"]),
            )
            for row in rows
        ]
    except Exception as e:
        print(f"Failed to load all movies for actor_id={actor_id}: {e}")
        return []
    finally:
        if conn is not None:
            conn.close()


#Fetch movie counts per genre for a given actor.
def get_actor_genre_counts(actor_id: int) -> list[tuple[str, int]]:
    conn: sqlite3.Connection | None = None
    try:
        conn = _connect_db()
        rows = conn.execute(
            analytics_queries.get_genre_counts_of_actor,
            (actor_id,),
        ).fetchall()
        return [(str(row[0]), int(row[1])) for row in rows if row[0]]
    except Exception as e:
        print(f"Failed to load genre counts for actor_id={actor_id}: {e}")
        return []
    finally:
        if conn is not None:
            conn.close()


#Fetch yearly average ratings and movie counts for an actor.
def get_actor_yearly_average_ratings(actor_id: int) -> list[tuple[str, float, int]]:
    conn: sqlite3.Connection | None = None
    try:
        conn = _connect_db()
        rows = conn.execute(
            analytics_queries.get_yearly_average_rating_of_actor,
            (actor_id,),
        ).fetchall()

        result: list[tuple[str, float, int]] = []
        for row in rows:
            if row[0] is not None and row[1] is not None:
                year = str(row[0])
                avg_val = round(float(row[1]), 2)
                count_val = int(row[2]) if row[2] is not None else 0
                result.append((year, avg_val, count_val))
        return result
    except Exception as e:
        print(f"Failed to load yearly average ratings for actor_id={actor_id}: {e}")
        return []
    finally:
        if conn is not None:
            conn.close()


#Fetch awards for an actor as (award_name, year, movie_title) tuples.
def get_actor_awards(actor_id: int) -> list[tuple[str, int | None, str | None]]:
    conn: sqlite3.Connection | None = None
    try:
        conn = _connect_db()
        rows = conn.execute(
            analytics_queries.get_awards_of_actor,
            (actor_id,),
        ).fetchall()

        result: list[tuple[str, int | None, str | None]] = []
        for row in rows:
            award_name = str(row[1])
            year = int(row[2]) if row[2] is not None else None
            movie_title = str(row[3]) if row[3] is not None else None
            result.append((award_name, year, movie_title))
        return result
    except Exception as e:
        print(f"Failed to load awards for actor_id={actor_id}: {e}")
        return []
    finally:
        if conn is not None:
            conn.close()