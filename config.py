from pathlib import Path

PROJECT_DIR: Path = Path(__file__).resolve().parent
DATABASE_DIR: Path = PROJECT_DIR / "database"

DB_PATH: Path = DATABASE_DIR / "actors_and_movies.db"
CSV_PATH: Path = PROJECT_DIR / "popular_actors_reduced.csv"
ENV_PATH: Path = PROJECT_DIR / ".env"

TMDB_BASE_URL: str = "https://api.themoviedb.org/3" #maybe gets into an api file when more paths are needed