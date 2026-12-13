import dash_bootstrap_components as dbc
from dash import html
from database import database_functions
from classes.actor import Actor

#This page shows the overview over all actors and actresses. 
#This is suppost to be the entrance to the app.

def actor_overview_content() -> html.Div:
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
                    action = True
                )
            )
        shown_component = dbc.ListGroup(
            items, 
            numbered = True
        )
    
    #show actors 
    content = dbc.Container(
        className="my-5",
        children=[
            html.H2("Actors and Actresses", className="mb-3"),
            html.P("The following actors and actresses where the most popular 14 years ago!"),
            shown_component
        ]
    )
    
    return content