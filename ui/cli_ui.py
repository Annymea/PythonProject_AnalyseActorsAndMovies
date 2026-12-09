from classes.actor import Actor
from classes.movie import Movie
from database import database_functions, database_analytic

def run_app() -> None:
    actors = database_functions.get_all_actors()
    if not actors:
        print("No actors available to display.")
        return

    while True:
        _print_actor_list(actors)
        selected_actor = _prompt_actor_selection(actors)
        if selected_actor is None:
            print("Exiting.")
            return

        _print_actor_profile(selected_actor)



def _print_actor_profile(actor: Actor) -> None:
    print("\n" + "=" * 45)
    print(f"Name      : {actor.name}")
    print(f"Ranking   : {actor.internal_ranking if actor.internal_ranking is not None else 'N/A'}")
    print(f"Birthdate : {actor.birthdate or 'N/A'}")

    if actor.internal_id is None:
        print("Avg Rating: N/A")
        return
    
    avg_rating = database_analytic.get_actor_average_rating(actor.internal_id)
    if avg_rating is not None:
        print(f"Avg Rating: {avg_rating:.2f} / 10")
    else:
        print("Avg Rating: N/A")
    

    bio = (actor.biography or "N/A").strip()
    print(f"Biography : {bio}")

    top_movies = database_analytic.get_actor_top_movies(actor.internal_id, limit=5)
    print("\nTop 5 Highest-Rated Movies:")
    if not top_movies:
        print("  No rated movies found for this actor.")
        return

    for rank, movie in enumerate(top_movies, start=1):
        print(_format_movie_line(rank, movie))

    

def _format_movie_line(rank: int, movie: Movie) -> str:
    year = _extract_year(movie.release_date)
    rating_str = f"{movie.rating:.1f}" if movie.rating is not None else "N/A"
    return f"  {rank}. {movie.title} ({year}) - Rating: {rating_str}"

def _extract_year(release_date: str | None) -> str:
    if not release_date:
        return "N/A"
    year = release_date[:4]
    return year if len(year) == 4 and year.isdigit() else "N/A"


def _print_actor_list(actors: list[Actor]) -> None:
    print("\n=== Available Actors ===")
    for idx, actor in enumerate(actors, start=1):
        ranking_info = f" (#{actor.internal_ranking})" if actor.internal_ranking is not None else f"(#{idx})"
        print(f"{ranking_info} {actor.name}")



def _prompt_actor_selection(actors: list[Actor]) -> Actor | None:
    while True:
        choice = input("\nSelect actor number (or 'q' to quit): ").strip().lower()
        if choice in {"q", "quit", "exit"}:
            return None

        if not choice.isdigit():
            print("Please enter a valid number or 'q'.")
            continue

        index = int(choice) - 1
        if 0 <= index < len(actors):
            return actors[index]

        print(f"Please choose a number between 1 and {len(actors)}.")