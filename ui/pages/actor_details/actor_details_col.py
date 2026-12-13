from database import data_handler, database_functions, database_analytic
from classes.actor import Actor
import dash_bootstrap_components as dbc
from dash import html

TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w300"

GENDER_LABELS = {
    1: "Female",
    2: "Male",
    3: "Non-binary",
}

def actor_details_col(actor_id: int) -> html.Div:
    #get actor details
    if not actor_id or actor_id == 0:
        shown_component = dbc.Alert(
            "There is no actor id",
            color = "warning"
        )
    else: 
        data_handler.ensure_actor_loaded(actor_id)
        actor: Actor | None = database_functions.get_actor_by_id(actor_id)
        
        if actor is None:
            shown_component = dbc.Alert(
                "Found no actor with this id",
                color = "warning"
            )

        #show actor details
        else:
            shown_component = html.Div(
                [
                    html.H1(actor.name)
                ]
            )

    content = dbc.Container(
        className = "", 
        children = [
            _build_actor_header(actor),
            _build_actor_biography(actor),
            _build_actor_accordions(actor_id),
            
        ]
    )
    return content



def _build_actor_header(actor: Actor) -> dbc.Row:
    avg_rating = (
        database_analytic.get_actor_average_rating(actor.internal_id)
        if actor.internal_id is not None
        else None
    )
    gender_text = GENDER_LABELS.get(actor.gender, "N/A") if actor.gender else "N/A"
    avg_text = f"{avg_rating:.2f} / 10" if avg_rating is not None else "N/A"

    if actor.image_url:
        img_src = (
            actor.image_url
            if actor.image_url.startswith("http")
            else f"{TMDB_IMAGE_BASE_URL}{actor.image_url}"
        )
        actor_image = html.Img(
            src=img_src,
            alt=actor.name,
            className="img-fluid rounded shadow-sm",
        )
    else:
        actor_image = dbc.Card(
            dbc.CardBody("No image available", className="text-center text-muted py-5"),
            className="bg-light",
        )

    return dbc.Row(
        className="align-items-start mb-4 g-4",
        children=[
            dbc.Col(
                md=8,
                children=[
                    html.H1(actor.name, className="mb-3"),
                    html.P(f"Geburtstag: {actor.birthdate or 'N/A'}", className="mb-1"),
                    html.P(f"Gender: {gender_text}", className="mb-1"),
                    html.P(f"Average Rating: {avg_text}", className="mb-0"),
                ],
            ),
            dbc.Col(
                md=4,
                className="text-md-end",
                children=[
                    actor_image
                    ],
            ),
        ],
    )


def _build_actor_biography(actor: Actor) -> html.Div:
    if not actor.biography:
        paragraphs = [html.P("No biography available.", className="text-muted")]
    else:
        paragraphs = [
            html.P(p.strip(), className="mb-2")
            for p in actor.biography.splitlines()
            if p.strip()
        ]

    return html.Div(
        className="mb-4",
        children=[
            html.H5("Biographie"),
            *paragraphs,
        ],
    )


def _build_actor_accordions(actor_id: int) -> dbc.Accordion:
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
                children=html.P("Chart folgt hier...", className="text-muted mb-0"),
            ),
            dbc.AccordionItem(
                title="Genres",
                children=html.P("Genre-Chart folgt hier...", className="text-muted mb-0"),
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


def _extract_year(release_date: str | None) -> str:
    if not release_date:
        return "N/A"
    year = str(release_date)[:4]
    return year if len(year) == 4 and year.isdigit() else "N/A"


def _build_top_movies_table(actor_id: int):
    top_movies = database_analytic.get_actor_top_movies(actor_id, limit=5)
    if not top_movies:
        return html.P("No rated movies found.", className="text-muted mb-0")

    rows = [
        html.Tr(
            [
                html.Td(rank),
                html.Td(item.movie.title),
                html.Td(_extract_year(item.movie.release_date)),
                html.Td(f"{item.movie.rating:.1f}" if item.movie.rating is not None else "N/A"),
                html.Td(", ".join(item.genres) if item.genres else "N/A"),
            ]
        )
        for rank, item in enumerate(top_movies, start=1)
    ]
    return dbc.Table(
        [
            html.Thead(html.Tr([html.Th("#"), html.Th("Title"), html.Th("Year"), html.Th("Rating"), html.Th("Genres")])),
            html.Tbody(rows),
        ],
        striped=True,
        hover=True,
        responsive=True,
        size="sm",
        className="mb-0",
    )


def _build_awards_list(actor_id: int):
    awards = database_analytic.get_actor_awards(actor_id)
    if not awards:
        return html.P("No awards found.", className="text-muted mb-0")

    items = [
        dbc.ListGroupItem(
            f"{year if year is not None else 'N/A'} – {name}"
            + (f" ({movie_title})" if movie_title else "")
        )
        for name, year, movie_title in awards
    ]
    return dbc.ListGroup(items, flush=True)


def _build_all_movies_table(actor_id: int):
    movies = database_analytic.get_actor_all_movies(actor_id)
    if not movies:
        return html.P("No movies found.", className="text-muted mb-0")

    rows = [
        html.Tr(
            [
                html.Td(m.title),
                html.Td(_extract_year(m.release_date)),
                html.Td(f"{m.rating:.1f}" if m.rating is not None else "N/A"),
            ]
        )
        for m in movies
    ]
    return dbc.Table(
        [
            html.Thead(html.Tr([html.Th("Title"), html.Th("Year"), html.Th("Rating")])),
            html.Tbody(rows),
        ],
        striped=True,
        hover=True,
        responsive=True,
        size="sm",
        className="mb-0",
    )
