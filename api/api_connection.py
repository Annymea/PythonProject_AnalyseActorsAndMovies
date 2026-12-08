import requests
import os
from dotenv import load_dotenv
import config

def init_api_connection() -> str | None:
    load_dotenv(dotenv_path = config.ENV_PATH)
    token = os.getenv("TMDB_TOKEN")
    return token


def check_token(token: str | None) -> bool:
    if not token:
        raise ValueError("TMDB_TOKEN not found. Please add in .env")
    return True


#this is only test code to check how this works
def test_request(token: str | None) -> None:
    if not check_token(token):
        return
    url: str = f"{config.TMDB_BASE_URL}/search/movie"
    headers: dict[str, str] = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}",
    }

    response = requests.get(url, params={"query": "Herr der Ringe"}, headers=headers, timeout=10)
    print("Status:", response.status_code)

    if response.ok:
        data = response.json()
        print("Treffer:", len(data.get("results", [])))
    else:
        print("Fehler:", response.text)
