#Fileheader
#Render the actor detail column with profile header, charts, awards, and movie accordions.

import dash_bootstrap_components as dbc
from dash import dcc, html
import plotly.graph_objects as go

from classes.actor import Actor
from database import actor_analytics, actor_sync
from database.db_functions import actor_db
from ui.pages.actor_details import (
    actor_charts,
    actor_header,
    actor_movies_section,
)


#Render the right-hand detail column after ensuring actor data is loaded into SQLite.
def actor_details_col(actor_id: int | None) -> dbc.Container:
    if not actor_id:
        return _alert_container("There is no actor id")

    #Load missing API and award data on demand
    actor_sync.ensure_actor_loaded(actor_id)
    actor = actor_db.get_actor_by_id(actor_id)

    if actor is None:
        return _alert_container("Found no actor with this id")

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
                title="Biography",
                children=actor_header.build_actor_biography(actor),
            ),
            dbc.AccordionItem(
                title="Top 5 Movies",
                children=actor_movies_section.build_top_movies_table(actor_id),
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
                children=actor_movies_section.build_all_movies_section(actor_id),
            ),
        ],
    )


#Build the accordion section containing the yearly average rating chart and note.
def _build_yearly_rating_section(actor_id: int, actor_name: str):
    yearly_ratings = actor_analytics.get_actor_yearly_average_ratings(actor_id)
    if not yearly_ratings:
        return _empty_state("No yearly rating data found.")

    fig = actor_charts.build_yearly_rating_figure(yearly_ratings, actor_name)
    note = (
        "Note: Movies without a rating or with a rating of 0.0 are excluded "
        "from this calculation so that unrated titles do not distort the average."
    )
    return _build_chart_with_note(fig, note)


#Build the accordion section containing the genre distribution chart and note.
def _build_genres_section(actor_id: int, actor_name: str):
    genre_counts = actor_analytics.get_actor_genre_counts(actor_id)
    if not genre_counts:
        return _empty_state("No genre data found.")

    fig = actor_charts.build_genre_figure(genre_counts, actor_name)
    note = (
        "Note: Shows how many movies of each genre the actor appeared in. "
        "Since a movie can belong to multiple genres, titles with several "
        "genres are counted once per matching genre."
    )
    return _build_chart_with_note(fig, note)


#Build a list group displaying the actor's awards and years.
def _build_awards_list(actor_id: int):
    awards = actor_analytics.get_actor_awards(actor_id)
    if not awards:
        return _empty_state("No awards found.")

    items = [
        dbc.ListGroupItem(_format_award(name, year, movie_title))
        for name, year, movie_title in awards
    ]
    return dbc.ListGroup(items, flush=True)


#Wrap a Plotly figure with an explanatory paragraph underneath.
def _build_chart_with_note(fig: go.Figure, note: str) -> html.Div:
    return html.Div(
        [
            dcc.Graph(figure=fig, config={"displayModeBar": False}),
            html.P(note, className="mt-2 mb-0"),
        ]
    )


#Format a single award entry with optional year and movie title.
def _format_award(name: str, year: int | str | None, movie_title: str | None) -> str:
    year_label = year if year is not None else "N/A"
    movie_suffix = f" ({movie_title})" if movie_title else ""
    return f"{year_label} – {name}{movie_suffix}"


#Render a Bootstrap container holding a warning alert.
def _alert_container(message: str) -> dbc.Container:
    return dbc.Container(children=[dbc.Alert(message, color="warning")])


#Render a muted status paragraph for empty accordion sections.
def _empty_state(message: str) -> html.P:
    return html.P(message, className="text-muted mb-0")