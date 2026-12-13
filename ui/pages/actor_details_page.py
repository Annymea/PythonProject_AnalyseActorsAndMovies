import dash_bootstrap_components as dbc
from dash import html
from database import database_functions
from classes.actor import Actor



def actor_details_content(actor_id: int) -> html.Div:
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
            shown_component = _actor_details(actor)

    #build content of page
    content = dbc.Container(
        className="my-5",
        children=[
            shown_component
        ]
    )
    
    return content

def _actor_details(actor: Actor) -> html.Div:
    content = dbc.Container(
        className = "p-0", 
        children = [
            html.H1(actor.name)
        ]
    )
    return content
