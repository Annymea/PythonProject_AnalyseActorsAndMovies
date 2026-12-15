import dash_bootstrap_components as dbc
from dash import html

import config
from classes.actor import Actor
from database.db_functions import actor_db

#Fileheader
#Render the overview page listing all actors and actresses with links to their details.


#Render the overview page listing all actors and actresses.
def actor_overview_content() -> html.Div:
    #Load actors from DB
    actors: list[Actor] = actor_db.get_all_actors()

    if not actors: 
         shown_component = dbc.Alert(
              "No actors found",
              color = "warning"
         )
    #Build clickable actor links
    else:
        items = []
        for actor in actors:
            items.append(
                dbc.ListGroupItem(
                    f"{actor.name}",
                    id = f"list_item_{str(actor.internal_id)}", 
                    href = f"{config.ROUTE_ACTOR_DETAILS_PREFIX}{actor.internal_id}",
                    action = True
                )
            )
        shown_component = dbc.ListGroup(
            items, 
            numbered = True
        )
    
    #Show actors 
    content = dbc.Container(
        className="my-5",
        children=[
            html.H2("Actors and Actresses", className="mb-3"),
            html.P("The following actors and actresses where the most popular 14 years ago!"),
            shown_component
        ]
    )
    
    return content