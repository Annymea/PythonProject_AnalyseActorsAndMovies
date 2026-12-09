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