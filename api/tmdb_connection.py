import os
from dotenv import load_dotenv

import config

#Fileheader
#Initialize and validate the TMDB API connection using the bearer token from .env.


#Load the TMDB bearer token from the configured .env file.
def init_api_connection() -> str | None:
    load_dotenv(dotenv_path=config.ENV_PATH)
    return os.getenv("TMDB_TOKEN")


#Validate that a TMDB bearer token is present, raising ValueError if missing.
def check_token(token: str | None) -> bool:
    if not token:
        raise ValueError("TMDB_TOKEN not found. Please add it to .env")
    return True