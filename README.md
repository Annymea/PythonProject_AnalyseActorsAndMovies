# PythonProject_AnalyseActorsAndMovies================================================================================
Project 2: Hollywood Actors and Actresses
Course: Applied Data Science with Python (Winter Semester 2026/2027)
Student: Anna Grahl (Matriculation No.: 3512511)
================================================================================

1. PROJECT DESCRIPTION
----------------------
This interactive Dash web application collects, stores, and analyzes data about
50 Hollywood actors and actresses using a local CSV file, the TMDB API, and
Wikidata. All retrieved data is cached in a local SQLite database.

Key Features:
- Searchable overview and profile details (ranking, birth date, gender,
  biography, portrait, and overall average rating)
- Complete, filterable filmography and Top 5 highest-rated movies (with genres)
- Awards per actor with years and associated movie titles
- Interactive Plotly charts for genres per actor and average ratings per year


2. REQUIREMENTS
---------------
- Python 3.10+
- Internet connection (for initial TMDB and Wikidata queries)
- TMDB API Read Access Token (Bearer Token):
  https://www.themoviedb.org/settings/api

Required Python Packages:
- dash
- dash-bootstrap-components
- dash-bootstrap-templates
- plotly
- requests
- python-dotenv


3. INSTALLATION
---------------
1. Extract the project archive and open a terminal in the project root folder.

2. (Optional) Create and activate a virtual environment:
   Windows:       python -m venv .venv  &&  .\.venv\Scripts\Activate.ps1
   macOS / Linux: python3 -m venv .venv &&  source .venv/bin/activate

3. Install the required packages:
   pip install -r requirements.txt
   (or: pip install dash dash-bootstrap-components dash-bootstrap-templates plotly requests python-dotenv)

4. Create a file named ".env" in the project root folder (next to main.py) and
   add your TMDB Bearer Token (not the v3 API key):
   TMDB_TOKEN=your_tmdb_bearer_token_here


4. HOW TO RUN & USE
-------------------
1. Start the application from the project root folder:
   python main.py

2. Open your browser and go to:
   http://127.0.0.1:8050/

3. Click "Show the solution" to browse the actors list and open any profile.
   - Note: Actor details, movies, and awards are loaded on demand (lazy loading)
     the first time an actor is opened, which may take a few seconds. All data
     is then cached in "database/actors_and_movies.db" for instant access.
   - To reset all cached data, delete "database/actors_and_movies.db" and
     restart the app.