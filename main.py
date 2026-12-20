from database.db_init import init_database
from ui.app import create_app


#Fileheader
#Initialize the SQLite database and start the Dash web application.


#Initialize the database and start the Dash application.
def main() -> None:
    if not init_database(): return
    
    start_app = create_app()
    start_app.run(debug=False)


if __name__ == "__main__":
    main()
    