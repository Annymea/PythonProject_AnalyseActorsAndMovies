#Fileheader
#Define external API base URLs, TMDB endpoint paths, and request settings.

#TMDB base URL and endpoint paths
TMDB_BASE_URL: str = "https://api.themoviedb.org/3"
TMDB_SEARCH_PERSON_ENDPOINT: str = "/search/person"
TMDB_PERSON_DETAILS_ENDPOINT: str = "/person/{actor_id}"
TMDB_PERSON_MOVIE_CREDITS_ENDPOINT: str = "/person/{actor_id}/movie_credits"
TMDB_MOVIE_GENRES_ENDPOINT: str = "/genre/movie/list"

#Wikidata SPARQL endpoint and request settings
WIKIDATA_SPARQL_URL: str = "https://query.wikidata.org/sparql"
WIKIDATA_USER_AGENT: str = "HollywoodActorsApp/1.0 (student-project)"

#Shared API request defaults
REQUEST_TIMEOUT_SECONDS: int = 15
WIKIDATA_SLEEP_SECONDS: float = 0.3