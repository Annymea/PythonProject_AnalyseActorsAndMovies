from database import database_functions
from classes.actor import Actor
import dash_bootstrap_components as dbc
from dash import html

def actors_list_col(current_shown_id: int) -> html.Div:
    #get actors
    actors: list[Actor] = database_functions.get_all_actors()

    if not actors: 
            shown_component = dbc.Alert(
                "No actors found",
                color = "warning"
            )
    #build actor list
    else:
        items = []
        for actor in actors:
            items.append(
                dbc.ListGroupItem(
                    f"{actor.name}",
                    id = f"list_item_{str(actor.internal_id)}", 
                    href = f"/actor_details/{actor.internal_id}",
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