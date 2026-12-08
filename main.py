from database import init_database
from database import database_functions
from api import api_connection
from api import api_functions


def main() -> None:
 
    #first create database
    if not init_database.create_database():
        print("Could not create database")
        return

    #todo: only do the import of the 50 actors if there are none in the database
    #read csv
    actors_list : list[tuple[str, str, int]] = init_database.read_actors_from_csv()
    if not actors_list: 
        print("Could not extract actors from csv")
        return 

    #insert into db
    if not init_database.import_actors_to_db(actors_list):
        print("Could not import actors into db")
        return

    #info: this is just testcode to test the api calls
    #get first data from api   
    token: str | None = api_connection.init_api_connection()

    actors = database_functions.get_all_actors()
    api_functions.get_actor_profiles(token, actors)

if __name__ == "__main__":
    main()