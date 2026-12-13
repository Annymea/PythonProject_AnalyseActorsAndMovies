import dash_bootstrap_components as dbc
from dash import html



def actor_details_content(actor_id: int) -> html.Div:
    if not actor_id or actor_id == 0:
        shown_component = dbc.Alert(
            "There is no actor id",
            color = "warning"
        )
    else:
        shown_component = dbc.Alert(
            "Hi!",
            color = "warning"
        )

    content = dbc.Container(
        className="my-5",
        children=[
            html.H2("Zeige einen Schauspieler", className="mb-3"),
            shown_component
        ]
    )
    
    return content