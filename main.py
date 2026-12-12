from database.database_init_functions import init_database
from ui.app import create_app




#def main() -> None:
#    if not data_init.initial_data_import_from_csv():
#        return
#
#    token = api_connection.init_api_connection()
#    data_init.add_tmdb_data_to_actors(token)
#    data_init.add_wikidata_awards_to_actors()
#
#    #cli_ui.run_app()
#    dash_app.create_dash_app()


#main function
#init database
#start dash app
def main() -> None:
    if not init_database(): return
    
    start_app = create_app()
    start_app.run(debug=True)


if __name__ == "__main__":
    main()
    