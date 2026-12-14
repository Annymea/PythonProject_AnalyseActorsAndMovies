from database import actor_data_handler
from classes.actor import Actor
from database import database_analytic, database_functions
import dash_bootstrap_components as dbc
from dash import html, dcc
import config
import plotly.graph_objects as go

#TODO: Gedanke -> Wenn ich den Schauspieler aufrufe... kann ich dann nicht die wikidata sachen und die filme nicht in einem thread weiter laden lassen und den rest schon anschaun?


#TMDB person gender codes mapped to human-readable labels
GENDER_LABELS: dict[int, str] = {
    1: "Female",
    2: "Male",
    3: "Non-binary",
}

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
    actor_data_handler.ensure_actor_loaded(actor_id)
    actor = database_functions.get_actor_by_id(actor_id)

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
                    _build_actor_header(actor),
                    _build_actor_biography(actor),
                    _build_actor_accordions(actor_id, actor.name),
                ]
            )
        ]
    )



#Build the top profile section containing key metadata and portrait image.
def _build_actor_header(actor: Actor) -> dbc.Row:
    # Only query average rating when an internal database ID is available
    avg_rating = (
        database_analytic.get_actor_average_rating(actor.internal_id)
        if actor.internal_id is not None
        else None
    )
    gender_text = GENDER_LABELS.get(actor.gender, "N/A") if actor.gender else "N/A"
    avg_text = f"{avg_rating:.2f} / 10" if avg_rating is not None else "N/A"

    metadata = dbc.Col(
        md=8,
        children=[
            html.H1(actor.name, className="mb-3"),
            html.P(f"Geburtstag: {actor.birthdate or 'N/A'}", className="mb-1"),
            html.P(f"Gender: {gender_text}", className="mb-1"),
            html.P(f"Average Rating: {avg_text}", className="mb-0"),
        ],
    )
    image_col = dbc.Col(
        md=4,
        className="text-md-end",
        children=[_build_actor_image(actor)],
    )

    return dbc.Row(
        className="align-items-start mb-4 g-4",
        children=[metadata, image_col],
    )



#Build the actor portrait image or a placeholder card if missing.
def _build_actor_image(actor: Actor):
    
    if not actor.image_url:
        return dbc.Card(
            dbc.CardBody("No image available", className="text-center text-muted py-5"),
            className="bg-light",
        )

    # Support both full URLs and relative TMDB image paths
    img_src = (
        actor.image_url
        if actor.image_url.startswith("http")
        else f"{config.TMDB_IMAGE_BASE_URL}{actor.image_url}"
    )
    return html.Img(
        src=img_src,
        alt=actor.name,
        className="img-fluid rounded shadow-sm",
    )


#Render the actor biography split into clean paragraphs.
def _build_actor_biography(actor: Actor) -> html.Div:
    
    if not actor.biography:
        paragraphs = [html.P("No biography available.", className="text-muted")]
    else:
        # Ignore empty lines so consecutive line breaks do not create blank paragraphs
        paragraphs = [
            html.P(line.strip(), className="mb-2")
            for line in actor.biography.splitlines()
            if line.strip()
        ]

    return html.Div(
        className="mb-4",
        children=[
            html.H5("Biographie"),
            *paragraphs,
        ],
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

#Build the accordion section containing the yearly average rating chart.
def _build_yearly_rating_section(actor_id: int, actor_name: str):
    yearly_ratings = (
        database_analytic.get_actor_yearly_average_ratings(actor_id)
        if hasattr(database_analytic, "get_actor_yearly_average_ratings")
        else []
    )
    if not yearly_ratings:
        return html.P("No yearly rating data found.", className="text-muted mb-0")

    fig = _build_yearly_rating_figure(yearly_ratings, actor_name)
    return dcc.Graph(figure=fig, config={"displayModeBar": False})


#Build the accordion section containing the genre distribution chart.
def _build_genres_section(actor_id: int, actor_name: str):
    genre_counts = (
        database_analytic.get_actor_genre_counts(actor_id)
        if hasattr(database_analytic, "get_actor_genre_counts")
        else []
    )
    if not genre_counts:
        return html.P("No genre data found.", className="text-muted mb-0")

    fig = _build_genre_figure(genre_counts, actor_name)
    return dcc.Graph(figure=fig, config={"displayModeBar": False})



#Build a table of the actor's highest-rated movies including genres.
def _build_top_movies_table(actor_id: int):
    top_movies = database_analytic.get_actor_top_movies(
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
    movies = database_analytic.get_actor_all_movies(actor_id)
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


#Build a bar chart showing the actor's average movie rating per release year.
def _build_yearly_rating_figure(
    yearly_ratings: list[tuple[str, float, int]], actor_name: str
) -> go.Figure:
    fig = go.Figure()
    if not yearly_ratings:
        fig.update_layout(
            title=f"Average Rating per Year – {actor_name}",
            xaxis_title="Year",
            yaxis_title="Average Rating (0–10)",
            annotations=[
                {
                    "text": "No yearly rating data available",
                    "xref": "paper",
                    "yref": "paper",
                    "x": 0.5,
                    "y": 0.5,
                    "showarrow": False,
                }
            ],
        )
        return fig

    years = [item[0] for item in yearly_ratings]
    avgs = [item[1] for item in yearly_ratings]
    counts = [item[2] for item in yearly_ratings]

    fig.add_trace(
        go.Bar(
            x=years,
            y=avgs,
            text=[f"{avg:.2f} ({cnt})" for avg, cnt in zip(avgs, counts)],
            textposition="outside",
            name="Avg Rating",
        )
    )
    fig.update_layout(
        title=f"Average Rating per Year – {actor_name}",
        xaxis_title="Release Year",
        yaxis_title="Average Rating (0–10)",
        yaxis={"range": [0, 10.5]},
        template="plotly_white",
    )
    return fig


#Build a horizontal bar chart showing movie counts per genre for an actor.
def _build_genre_figure(
    genre_counts: list[tuple[str, int]], actor_name: str
) -> go.Figure:
    fig = go.Figure()
    if not genre_counts:
        fig.update_layout(
            title=f"Movie Genres – {actor_name}",
            annotations=[
                {
                    "text": "No genre data available",
                    "xref": "paper",
                    "yref": "paper",
                    "x": 0.5,
                    "y": 0.5,
                    "showarrow": False,
                }
            ],
        )
        return fig

    genres = [item[0] for item in genre_counts]
    counts = [item[1] for item in genre_counts]

    fig.add_trace(
        go.Bar(
            x=counts,
            y=genres,
            orientation="h",
            text=counts,
            textposition="outside",
            name="Movies",
        )
    )
    fig.update_layout(
        title=f"Genres per Actor – {actor_name}",
        xaxis_title="Number of Movies",
        yaxis_title="Genre",
        yaxis={"autorange": "reversed"},
        template="plotly_white",
    )
    return fig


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
    awards = database_analytic.get_actor_awards(actor_id)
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