from pathlib import Path

#Project root and database paths
PROJECT_DIR: Path = Path(__file__).resolve().parent
DATABASE_DIR: Path = PROJECT_DIR / "database"

DB_PATH: Path = DATABASE_DIR / "actors_and_movies.db"
CSV_PATH: Path = PROJECT_DIR / "popular_actors.csv"
ENV_PATH: Path = PROJECT_DIR / ".env"


#External API endpoints and image settings
TMDB_BASE_URL: str = "https://api.themoviedb.org/3"
TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w300"
WIKIDATA_SPARQL_URL: str = "https://query.wikidata.org/sparql"
WIKIDATA_USER_AGENT: str = "HollywoodActorsApp/1.0 (student-project)"


#Route paths used across Dash navigation and callbacks
ROUTE_START: str = "/"
ROUTE_ACTORS: str = "/actors"
ROUTE_ACTOR_DETAILS_PREFIX: str = "/actor_details/"


#Request and analytics defaults
REQUEST_TIMEOUT_SECONDS: int = 15
TOP_MOVIES_LIMIT: int = 5