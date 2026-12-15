import sqlite3

import config
from database.sql_queries import import_queries


#Fileheader
#Import actor awards into SQLite and optionally match award work titles to existing movies.




#Import actor awards and optionally match award work titles to existing movies.
def import_actor_awards(actor_id: int, awards: list[dict]) -> bool:
    if not awards:
        return True

    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        with conn:
            cursor = conn.cursor()
            for item in awards:
                award_name = (item.get("award_name") or "").strip()
                if not award_name:
                    continue

                year = item.get("year")
                work_title = (item.get("work_title") or "").strip()

                movie_id: int | None = None
                if work_title:
                    movie_row = cursor.execute(
                        "SELECT movie_id FROM movies WHERE LOWER(title) = LOWER(?) LIMIT 1;",
                        (work_title,),
                    ).fetchone()
                    if movie_row is not None:
                        movie_id = int(movie_row[0])

                cursor.execute(
                    import_queries.insert_award_if_not_exists,
                    (
                        actor_id,
                        movie_id,
                        award_name,
                        year,
                        actor_id,
                        award_name,
                        year,
                        year,
                    ),
                )
        return True
    except Exception as e:
        print(f"Failed to import awards for actor_id={actor_id}: {e}")
        return False
    finally:
        if conn is not None:
            conn.close()