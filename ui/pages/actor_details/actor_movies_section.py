#Fileheader
#Render the actor's top movies table and filterable full filmography section.

import dash_bootstrap_components as dbc
from dash import dcc, html

import config
from database import actor_analytics


#Build a table of the actor's highest-rated movies including genres.
def build_top_movies_table(actor_id: int):
    top_movies = actor_analytics.get_actor_top_movies(
        actor_id, limit=config.TOP_MOVIES_LIMIT
    )
    if not top_movies:
        return _empty_state("No rated movies found.")

    headers = ["#", "Title", "Year", "Rating", "Genres"]
    rows = [
        [
            rank,
            item.movie.title,
            _extract_year(item.movie.release_date),
            _format_rating(item.movie.rating),
            ", ".join(item.genres) if item.genres else "N/A",
        ]
        for rank, item in enumerate(top_movies, start=1)
    ]
    return _build_movies_table(headers, rows)


#Build the accordion section with filter controls, cached movies store, and table.
def build_all_movies_section(actor_id: int):
    movies = actor_analytics.get_actor_all_movies(actor_id)
    if not movies:
        return _empty_state("No movies found.")

    serialized_movies = [
        {
            "title": movie.title or "",
            "year": _extract_year(movie.release_date),
            "rating": movie.rating,
        }
        for movie in movies
    ]

    return html.Div(
        [
            dcc.Store(id="all-movies-store", data=serialized_movies),
            _build_filter_bar(),
            html.Div(
                id="all-movies-table-container",
                children=build_all_movies_table(serialized_movies),
            ),
        ]
    )


#Build a filtered table listing movies from cached movie dictionaries.
def build_all_movies_table(
    movies_data: list[dict] | None,
    name_query: str | None = None,
    year_filter: int | float | str | None = None,
    min_rating: int | float | str | None = None,
):
    if not movies_data:
        return _empty_state("No movies found.")

    filtered_movies = _filter_movies(movies_data, name_query, year_filter, min_rating)
    if not filtered_movies:
        return _empty_state("No movies match the selected filters.")

    headers = ["Title", "Year", "Rating"]
    rows = [
        [
            movie["title"],
            movie["year"],
            _format_rating(movie["rating"]),
        ]
        for movie in filtered_movies
    ]
    return _build_movies_table(headers, rows)


#Build the input row and action buttons for filtering the full filmography table.
def _build_filter_bar() -> dbc.Row:
    return dbc.Row(
        className="g-2 mb-3 align-items-center",
        children=[
            dbc.Col(
                dbc.Input(
                    id={"type": "movie-filter", "field": "name"},
                    type="text",
                    placeholder="Filter by title...",
                ),
                md=4,
            ),
            dbc.Col(
                dbc.Input(
                    id={"type": "movie-filter", "field": "year"},
                    type="number",
                    step=1,
                    placeholder="Year (e.g. 1994)",
                ),
                md=2,
            ),
            dbc.Col(
                dbc.Input(
                    id={"type": "movie-filter", "field": "rating"},
                    type="number",
                    step=0.1,
                    placeholder="Min. rating (0–10)",
                ),
                md=3,
            ),
            dbc.Col(
                className="d-flex gap-2",
                md=3,
                children=[
                    dbc.Button(
                        "Apply",
                        id="all-movies-apply-btn",
                        color="primary",
                        className="flex-grow-1",
                    ),
                    dbc.Button(
                        "Clear",
                        id="all-movies-reset-btn",
                        color="secondary",
                        outline=True,
                        className="flex-grow-1",
                    ),
                ],
            ),
        ],
    )


#Build a styled Bootstrap table from column headers and cell rows.
def _build_movies_table(headers: list[str], rows: list[list]) -> dbc.Table:
    header_row = html.Tr([html.Th(col) for col in headers])
    body_rows = [html.Tr([html.Td(cell) for cell in row]) for row in rows]

    return dbc.Table(
        [html.Thead(header_row), html.Tbody(body_rows)],
        striped=True,
        hover=True,
        responsive=True,
        size="sm",
        className="mb-0",
    )


#Filter cached movie dictionaries by title substring, release year, and minimum rating.
def _filter_movies(
    movies_data: list[dict],
    name_query: str | None,
    year_filter: int | float | str | None,
    min_rating: int | float | str | None,
) -> list[dict]:
    normalized_query = (name_query or "").strip().lower()
    target_year = _parse_year_filter(year_filter)
    rating_threshold = _parse_rating_filter(min_rating)

    result: list[dict] = []
    for movie in movies_data:
        if normalized_query and normalized_query not in movie["title"].lower():
            continue
        if target_year is not None and movie["year"] != target_year:
            continue
        if rating_threshold is not None:
            rating = movie["rating"]
            if rating is None or round(rating, 1) < rating_threshold:
                continue
        result.append(movie)

    return result


#Parse the optional year input into a 4-digit string, or return None.
def _parse_year_filter(year_filter: int | float | str | None) -> str | None:
    if year_filter is None or str(year_filter).strip() == "":
        return None
    try:
        return str(int(year_filter))
    except (ValueError, TypeError):
        return None


#Parse the optional minimum rating input into a float, or return None.
def _parse_rating_filter(min_rating: int | float | str | None) -> float | None:
    if min_rating is None or str(min_rating).strip() == "":
        return None
    try:
        return float(min_rating)
    except (ValueError, TypeError):
        return None


#Extract a 4-digit release year from a date string, or return 'N/A'.
def _extract_year(release_date: str | None) -> str:
    if not release_date:
        return "N/A"
    year = str(release_date)[:4]
    #Guard against partial or malformed date strings
    return year if len(year) == 4 and year.isdigit() else "N/A"


#Format a numeric movie rating to one decimal place, or return 'N/A'.
def _format_rating(rating: float | None) -> str:
    return f"{rating:.1f}" if rating is not None else "N/A"


#Render a muted status paragraph for empty movie sections.
def _empty_state(message: str) -> html.P:
    return html.P(message, className="text-muted mb-0")