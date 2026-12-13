from database import database_functions
from classes.actor import Actor
import dash_bootstrap_components as dbc
from dash import html

def actor_details_col(actor_id: int) -> html.Div:
    #get actor details
    if not actor_id or actor_id == 0:
        shown_component = dbc.Alert(
            "There is no actor id",
            color = "warning"
        )
    else: 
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
            shown_component
            
        ]
    )
    return content
