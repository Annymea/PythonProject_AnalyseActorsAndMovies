import sqlite3
import config
from . import sql_get_queries as sql_get
from . import sql_import_queries as sql_import
from classes.actor import Actor


def get_all_actors() -> list[Actor]:
    try:
        with sqlite3.connect(config.DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            result = cursor.execute(sql_get.get_all_actor_names)
            rows = result.fetchall()
            conn.commit()
        return [Actor.from_db_row(row) for row in rows]
    
    except Exception as e:
        print("Failed to load actors from database:", e)
        return []
    
    finally:
        if conn is not None:
            conn.close()


def update_actors_with_profile(actors: list[Actor]) -> bool:
    if not actors:
        return True

    # Nur Schauspieler aktualisieren, die wirklich eine internal_id und tmdb_id haben
    valid_actors = [
        actor for actor in actors
        if actor.internal_id is not None and actor.tmdb_id is not None
    ]
    if not valid_actors:
        return True

    rows_to_update = [actor.to_db_profile_update_tuple() for actor in valid_actors]
    conn: sqlite3.Connection | None = None

    try:
        conn = sqlite3.connect(config.DB_PATH)
        with conn:
            conn.executemany(sql_import.update_actor_profile, rows_to_update)
        return True
    except Exception as e:
        print("Failed to update actor profiles in database:", e)
        return False
    finally:
        if conn is not None:
            conn.close()
