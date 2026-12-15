import sqlite3

import config
from database.sql_queries import lookup_queries, import_queries
from classes.actor import Actor


#Fileheader
#Fetch actor records and persist profile updates, biographical details, and sync state in SQLite.


#Fetch a single actor record by internal database ID.
def get_actor_by_id(internal_actor_id: int) -> Actor | None:
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        row = cursor.execute(
            lookup_queries.get_actor_by_id,
            [internal_actor_id],
        ).fetchone()
        return Actor.from_db_row(row) if row is not None else None
    except Exception as e:
        print(f"Failed to load actor with id {internal_actor_id}: {e}")
        return None
    finally:
        if conn is not None:
            conn.close()


#Fetch all actor records stored in the database.
def get_all_actors() -> list[Actor]:
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        rows = cursor.execute(lookup_queries.get_all_actor).fetchall()
        return [Actor.from_db_row(row) for row in rows]
    except Exception as e:
        print(f"Failed to load actors from database: {e}")
        return []
    finally:
        if conn is not None:
            conn.close()




#Update TMDB profile fields for actors that have valid internal and TMDB IDs.
def update_actors_with_profile(actors: list[Actor]) -> bool:
    valid_actors = [
        actor
        for actor in actors
        if actor.internal_id is not None and actor.tmdb_id is not None
    ]
    if not valid_actors:
        return True

    rows_to_update = [actor.to_db_profile_update_tuple() for actor in valid_actors]
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        with conn:
            conn.executemany(import_queries.update_actor_profile, rows_to_update)
        return True
    except Exception as e:
        print(f"Failed to update actor profiles in database: {e}")
        return False
    finally:
        if conn is not None:
            conn.close()



#Update biographical and demographic details for actors with valid IDs.
def update_actors_with_details(actors: list[Actor]) -> bool:
    valid_actors = [
        actor
        for actor in actors
        if actor.internal_id is not None and actor.tmdb_id is not None
    ]
    if not valid_actors:
        return True

    rows_to_update = [actor.to_db_details_update_tuple() for actor in valid_actors]
    conn: sqlite3.Connection | None = None

    try:
        conn = sqlite3.connect(config.DB_PATH)
        with conn:
            conn.executemany(import_queries.update_actor_details, rows_to_update)
        return True
    except Exception as e:
        print(f"Failed to update actor details in database: {e}")
        return False
    finally:
        if conn is not None:
            conn.close()



#Mark an actor as synced so subsequent views reuse cached database data.
def mark_actor_as_synced(actor_id: int) -> bool:
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        with conn:
            conn.execute(import_queries.mark_actor_as_synced, (actor_id,))
        return True
    except Exception as e:
        print(f"Failed to mark actor_id={actor_id} as synced: {e}")
        return False
    finally:
        if conn is not None:
            conn.close()
