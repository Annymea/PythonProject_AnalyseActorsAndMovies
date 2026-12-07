import requests
import os
from dotenv import load_dotenv

load_dotenv()

base_url: str = "https://api.themoviedb.org/3"
token: str | None = os.getenv("TMDB_TOKEN")

if not token:
    raise ValueError("TMDB_TOKEN wurde nicht gefunden. Bitte in der .env-Datei setzen.")

url: str = f"{base_url}/search/movie"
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
