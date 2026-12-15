#Fileheader
#Build the two-column master-detail layout with a mint spinner on the right column.

import dash_bootstrap_components as dbc
from dash import html

from ui.pages.actor_details import actor_list_col


#Build the two-column layout with the actor list on the left and a loading wrapper on the right.
def actor_details_content(actor_id: int) -> dbc.Container:
    return dbc.Container(
        fluid=True,
        className="py-2",
        children=[
            dbc.Row(
                className="g-0",
                children=[
                    dbc.Col(
                        actor_list_col.actors_list_col(actor_id),
                        md=3,
                        className="border-end",
                    ),
                    dbc.Col(
                        md=9,
                        className="p-4",
                        children=[
                            dbc.Spinner(
                                id="actor-details-loading",
                                color="primary",
                                type="border",
                                spinner_style={
                                    "width": "3rem",
                                    "height": "3rem",
                                    "marginTop": "35vh",
                                },
                                children=html.Div(id="actor-details-container"),
                            )
                        ],
                    ),
                ],
            )
        ],
    )