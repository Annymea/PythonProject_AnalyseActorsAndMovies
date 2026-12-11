import data_init
from api import api_connection
from ui import cli_ui




def main() -> None:
    if not data_init.initial_data_import_from_csv():
        return

    token = api_connection.init_api_connection()
    data_init.add_tmdb_data_to_actors(token)
    data_init.add_wikidata_awards_to_actors()
    
    cli_ui.run_app()


if __name__ == "__main__":
    main()