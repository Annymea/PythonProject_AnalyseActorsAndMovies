import dash_bootstrap_components as dbc
from dash import html, dcc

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

    # Trigger lazy loading so first-time selections fetch missing API/award data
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
                    actor_header.build_actor_biography(actor),
                    _build_actor_accordions(actor_id, actor.name),
                ]
            )
        ]
    )





 
#Build expandable sections for rankings, charts, awards, and filmography.
def _build_actor_accordions(actor_id: int, actor_name: str) -> dbc.Accordion:
   
    return dbc.Accordion(
        start_collapsed=True,
        always_open=True,
        children=[
            dbc.AccordionItem(
                title="Top 5 Filme",
                children=_build_top_movies_table(actor_id),
            ),
            dbc.AccordionItem(
                title="Average Rating over All years",
                children=_build_yearly_rating_section(actor_id, actor_name)
            ),
            dbc.AccordionItem(
                title="Genres",
                children=_build_genres_section(actor_id, actor_name)
            ),
            dbc.AccordionItem(
                title="Awards",
                children=_build_awards_list(actor_id),
            ),
            dbc.AccordionItem(
                title="All movies",
                children=_build_all_movies_table(actor_id),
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
        actor_id, limit = config.TOP_MOVIES_LIMIT)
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



#Build a table listing all movies associated with the actor.
def _build_all_movies_table(actor_id: int):
    movies = actor_analytics.get_actor_all_movies(actor_id)
    if not movies:
        return html.P("No movies found.", className="text-muted mb-0")

    headers = ["Title", "Year", "Rating"]
    rows = [
        [
            movie.title,
            _extract_year(movie.release_date),
            _format_rating(movie.rating),
        ]
        for movie in movies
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
    # Guard against partial or malformed date strings in the database
    return year if len(year) == 4 and year.isdigit() else "N/A"



#Format a numeric movie rating to one decimal place, or return 'N/A'.
def _format_rating(rating: float | None) -> str:
    return f"{rating:.1f}" if rating is not None else "N/A"