import dash_bootstrap_components as dbc
from dash import dcc, html

from classes.actor import Actor
import config
from database import actor_analytics, actor_sync
from database.db_functions import actor_db
from ui.pages.actor_details import actor_charts, actor_header


#Fileheader
#Render the actor profile header, biography, charts, tables, and awards in the detail column.

#TODO: Gedanke -> Wenn ich den Schauspieler aufrufe... kann ich dann nicht die wikidata sachen und die filme nicht in einem thread weiter laden lassen und den rest schon anschaun?


#Render the right-hand detail column for a selected actor.
#Ensures actor data is loaded on demand into SQLite before reading
#profile metadata and analytical sections from the database.
def actor_details_col(actor_id: int | None) -> dbc.Container:
    if not actor_id:
        return dbc.Container(
            children=[
                dbc.Alert("There is no actor id", color="warning")
            ]
        )

    #Load missing API/award data on demand
    actor_sync.ensure_actor_loaded(actor_id)
    actor = actor_db.get_actor_by_id(actor_id)

    if actor is None:
        return dbc.Container(
            children=[
                dbc.Alert("Found no actor with this id", color="warning")
            ]
        )

    return dbc.Container(
        children=[
            html.Div(
                [
                    actor_header.build_actor_header(actor),
                    _build_actor_accordions(actor, actor_id),
                ]
            )
        ]
    )


#Build expandable sections for biography, rankings, charts, awards, and filmography.
def _build_actor_accordions(actor: Actor, actor_id: int) -> dbc.Accordion:
    return dbc.Accordion(
        start_collapsed=True,
        always_open=True,
        children=[
            dbc.AccordionItem(
                title="Biographie",
                children=actor_header.build_actor_biography(actor),
            ),
            dbc.AccordionItem(
                title="Top 5 Filme",
                children=_build_top_movies_table(actor_id),
            ),
            dbc.AccordionItem(
                title="Average Rating over All years",
                children=_build_yearly_rating_section(actor_id, actor.name),
            ),
            dbc.AccordionItem(
                title="Genres",
                children=_build_genres_section(actor_id, actor.name),
            ),
            dbc.AccordionItem(
                title="Awards",
                children=_build_awards_list(actor_id),
            ),
            dbc.AccordionItem(
                title="All movies",
                children=_build_all_movies_section(actor_id),
            ),
        ],
    )


#-------------------- accordion functions --------------------------------


#Build the accordion section containing the yearly average rating chart and note.
def _build_yearly_rating_section(actor_id: int, actor_name: str):
    yearly_ratings = (
        actor_analytics.get_actor_yearly_average_ratings(actor_id)
        if hasattr(actor_analytics, "get_actor_yearly_average_ratings")
        else []
    )
    if not yearly_ratings:
        return html.P("No yearly rating data found.", className="text-muted mb-0")

    fig = actor_charts.build_yearly_rating_figure(yearly_ratings, actor_name)
    return html.Div(
        [
            dcc.Graph(figure=fig, config={"displayModeBar": False}),
            html.P(
                "Note: Movies without a rating or with a rating of 0.0 are excluded "
                "from this calculation so that unrated titles do not distort the average.",
                className="mt-2 mb-0",
            ),
        ]
    )


#Build the accordion section containing the genre distribution chart and note.
def _build_genres_section(actor_id: int, actor_name: str):
    genre_counts = (
        actor_analytics.get_actor_genre_counts(actor_id)
        if hasattr(actor_analytics, "get_actor_genre_counts")
        else []
    )
    if not genre_counts:
        return html.P("No genre data found.", className="text-muted mb-0")

    fig = actor_charts.build_genre_figure(genre_counts, actor_name)
    return html.Div(
        [
            dcc.Graph(figure=fig, config={"displayModeBar": False}),
            html.P(
                "Note: Shows how many movies of each genre the actor appeared in. "
                "Since a movie can belong to multiple genres, titles with several "
                "genres are counted once per matching genre.",
                className="mt-2 mb-0",
            ),
        ]
    )


#Build a table of the actor's highest-rated movies including genres.
def _build_top_movies_table(actor_id: int):
    top_movies = actor_analytics.get_actor_top_movies(
        actor_id, limit=config.TOP_MOVIES_LIMIT
    )
    if not top_movies:
        return html.P("No rated movies found.", className="text-muted mb-0")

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


#Build the accordion section with filter inputs, action buttons, and filmography table.
def _build_all_movies_section(actor_id: int):
    movies = actor_analytics.get_actor_all_movies(actor_id)
    if not movies:
        return html.P("No movies found.", className="text-muted mb-0")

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
            dbc.Row(
                className="g-2 mb-3 align-items-center",
                children=[
                    dbc.Col(
                        dbc.Input(
                            id="all-movies-name-filter",
                            type="text",
                            placeholder="Filter by title...",
                        ),
                        md=4,
                    ),
                    dbc.Col(
                        dbc.Input(
                            id="all-movies-year-filter",
                            type="number",
                            step=1,
                            placeholder="Year (e.g. 1994)",
                        ),
                        md=2,
                    ),
                    dbc.Col(
                        dbc.Input(
                            id="all-movies-rating-filter",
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
            ),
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
        return html.P("No movies found.", className="text-muted mb-0")

    filtered_movies = _filter_movies(movies_data, name_query, year_filter, min_rating)
    if not filtered_movies:
        return html.P("No movies match the selected filters.", className="text-muted mb-0")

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


#Build a list group displaying the actor's awards and years.
def _build_awards_list(actor_id: int):
    awards = actor_analytics.get_actor_awards(actor_id)
    if not awards:
        return html.P("No awards found.", className="text-muted mb-0")

    items = [
        dbc.ListGroupItem(_format_award(name, year, movie_title))
        for name, year, movie_title in awards
    ]
    return dbc.ListGroup(items, flush=True)


#--------------------------- helper functions -------------------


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


#Format a single award entry with optional year and movie title.
def _format_award(name: str, year: int | str | None, movie_title: str | None) -> str:
    year_label = year if year is not None else "N/A"
    movie_suffix = f" ({movie_title})" if movie_title else ""
    return f"{year_label} – {name}{movie_suffix}"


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