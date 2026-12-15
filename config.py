from pathlib import Path

#Project root and database paths
PROJECT_DIR: Path = Path(__file__).resolve().parent
DATABASE_DIR: Path = PROJECT_DIR / "database"

DB_PATH: Path = DATABASE_DIR / "actors_and_movies.db"
CSV_PATH: Path = PROJECT_DIR / "popular_actors.csv"
ENV_PATH: Path = PROJECT_DIR / ".env"


#UI image base URL
TMDB_IMAGE_BASE_URL: str = "https://image.tmdb.org/t/p/w300"


#Route paths used across Dash navigation and callbacks
ROUTE_START: str = "/"
ROUTE_ACTORS: str = "/actors"
ROUTE_ACTOR_DETAILS_PREFIX: str = "/actor_details/"


#Analytics defaults
TOP_MOVIES_LIMIT: int = 5