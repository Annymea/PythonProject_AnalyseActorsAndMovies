import sqlite3
import config
from . import sql_get_queries as sql_get

def get_all_actors() -> list[tuple[str, str]]:
    try:
        with sqlite3.connect(config.DB_PATH) as conn:
            cursor = conn.cursor()
            result = cursor.execute(sql_get.get_all_actor_names)
            conn.commit()
        return result.fetchall()
    except Exception as e:
        print("Failed to import actors from csv:", e)
        return []