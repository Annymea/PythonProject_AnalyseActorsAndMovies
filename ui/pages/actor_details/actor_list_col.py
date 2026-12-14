from database import database_functions
from classes.actor import Actor
import dash_bootstrap_components as dbc
from dash import html
import config


#Build the list column for actors and highlight the currently active actor.
def actors_list_col(current_shown_id: int) -> html.Div:
    #Get actors from database
    actors: list[Actor] = database_functions.get_all_actors()

    if not actors: 
            shown_component = dbc.Alert(
                "No actors found",
                color = "warning"
            )
    #Build clickable list for actors
    else:
        items = []
        for actor in actors:
            items.append(
                dbc.ListGroupItem(
                    f"{actor.name}",
                    id = f"list_item_{str(actor.internal_id)}", 
                    href = f"{config.ROUTE_ACTOR_DETAILS_PREFIX}{actor.internal_id}",
                    active=(actor.internal_id == current_shown_id),
                    action = True
                )
            )
        shown_component = dbc.ListGroup(
            items, 
            numbered = True
        )

    return html.Div(
        children=[shown_component]
    )