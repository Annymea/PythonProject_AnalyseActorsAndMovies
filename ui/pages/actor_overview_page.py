import dash_bootstrap_components as dbc
from dash import html

from classes.actor import Actor
import config
from database.db_functions import actor_db

#Fileheader
#Render the overview page with a fixed header and search input above a scrollable actor list.


#Build list group items for actors matching an optional search query.
def build_overview_actor_list(search_query: str | None = None):
    actors: list[Actor] = actor_db.get_all_actors()
    query = (search_query or "").strip().lower()

    if query:
        actors = [
            actor for actor in actors if query in (actor.name or "").lower()
        ]

    if not actors:
        return dbc.Alert(
            "No actors found",
            color="warning",
        )

    items = [
        dbc.ListGroupItem(
            id=f"list_item_{str(actor.internal_id)}",
            href=f"{config.ROUTE_ACTOR_DETAILS_PREFIX}{actor.internal_id}",
            action=True,
            className="d-flex align-items-center gap-2",
            children=[
                dbc.Badge(
                    f"#{actor.internal_ranking}" if actor.internal_ranking is not None else "–",
                    color="light",
                    text_color="dark",
                    className="border",
                ),
                html.Span(actor.name),
            ],
        )
        for actor in actors
    ]
    return dbc.ListGroup(items, flush=True)


#Render the overview page listing all actors and actresses.
def actor_overview_content() -> html.Div:
    content = dbc.Container(
        className="h-100 d-flex flex-column py-4",
        children=[
            html.Div(
                className="flex-shrink-0 mb-3",
                children=[
                    html.H2("Actors and Actresses", className="mb-2"),
                    html.P(
                        "The following actors and actresses where the most popular 14 years ago!",
                        className="mb-3",
                    ),
                    dbc.Input(
                        id="overview-search-input",
                        type="search",
                        placeholder="Search actor by name...",
                    ),
                ],
            ),
            html.Div(
                id="overview-list-container",
                className="flex-grow-1 overflow-auto border rounded",
                children=build_overview_actor_list(),
            ),
        ],
    )

    return html.Div(
        className="h-100",
        children=[content],
    )