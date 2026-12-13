import dash_bootstrap_components as dbc
from dash import html

def start_page_content() -> html.Div:

    content = dbc.Container(
        className="my-5",
        children=[
            html.H1("Hello on my website!", className="mb-3"),
            html.P(
                "This website is about Project 2: Hollywood Actors and Actresses.",
                className="lead",
            ),
            html.P(
                "It collects data and presents insights and analytics in an interactive way.",
                className="text-muted mb-4",
            ),
            dbc.Button(
                "Show the solution",
                id="start_button",
                color="primary",
                href="/actors"
            ),
        ],
    )

    return content
