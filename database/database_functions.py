import sqlite3
import config
from . import sql_get_queries as sql_get
from classes.actor import Actor

#todo: work with classes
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