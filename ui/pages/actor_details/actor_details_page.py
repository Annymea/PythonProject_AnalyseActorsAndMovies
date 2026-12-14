import dash_bootstrap_components as dbc
from dash import html
from ui.pages.actor_details import actor_details_col
from ui.pages.actor_details import actor_list_col


#Build the two-column master-detail layout for a selected actor,
#placing the scrollable actor list on the left and actor details on the right.
def actor_details_content(actor_id: int) -> html.Div:
    #build content of page
    content = dbc.Container(
        fluid=True,
        className="h-100 py-2",
        children=[
            dbc.Row(
                className="h-100",
                children = [
                    dbc.Col(
                        actor_list_col.actors_list_col(actor_id), 
                        md=3, 
                        className="h-100 overflow-auto"
                    ),
                    dbc.Col(
                        actor_details_col.actor_details_col(actor_id), 
                        md=9, 
                        className="h-100 overflow-auto"
                    )
                ]
            )
            
        ]
    )
    
    return content






