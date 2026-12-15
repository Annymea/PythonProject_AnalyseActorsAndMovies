from classes.actor import Actor
import config
import dash_bootstrap_components as dbc
from dash import html
from database.db_functions import actor_db


#Fileheader
#Render the left-hand actor list column with a pinned search input and scrollable list.


#Build list group items for actors matching an optional search query.
def build_actor_list_items(
    search_query: str | None = None,
    current_shown_id: int | None = None,
):
    actors: list[Actor] = actor_db.get_all_actors()
    query = (search_query or "").strip().lower()

    if query:
        actors = [
            actor for actor in actors if query in (actor.name or "").lower()
        ]

    if not actors:
        return dbc.Alert(
            "No matching actors found",
            color="warning",
            className="m-2",
        )

    items = [
        dbc.ListGroupItem(
            id=f"list_item_{actor.internal_id}",
            href=f"{config.ROUTE_ACTOR_DETAILS_PREFIX}{actor.internal_id}",
            active=(actor.internal_id == current_shown_id),
            action=True,
            className="d-flex align-items-center gap-2",
            children=[
                dbc.Badge(
                    f"#{actor.internal_ranking}" if actor.internal_ranking is not None else "–",
                    color="light",
                    text_color="dark",
                    className="border",
                ),
                html.Span(actor.name, className="text-truncate"),
            ],
        )
        for actor in actors
    ]
    return dbc.ListGroup(items, flush=True)


#Build the left actor list column with a fixed search bar at the top.
def actors_list_col(current_shown_id: int | None = None) -> html.Div:
    return html.Div(
        className="d-flex flex-column h-100",
        children=[
            html.Div(
                className="p-2 border-bottom bg-white flex-shrink-0",
                children=[
                    dbc.Input(
                        id="actor-search-input",
                        type="search",
                        placeholder="Search actor by name...",
                    )
                ],
            ),
            html.Div(
                id="actor-list-container",
                className="flex-grow-1 overflow-auto",
                children=build_actor_list_items(current_shown_id=current_shown_id),
            ),
        ],
    )