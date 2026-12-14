from database.database_init_functions import init_database
from ui.app import create_app


#Initialize the database and start the Dash application.
def main() -> None:
    if not init_database(): return
    
    start_app = create_app()
    start_app.run(debug=True)


if __name__ == "__main__":
    main()
    