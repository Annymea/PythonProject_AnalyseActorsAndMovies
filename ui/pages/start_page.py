import dash_bootstrap_components as dbc
from dash import html

import config

#Fileheader
#Render the start page with project overview, student details, feature list, and entry button.


#Render the start page with project overview, student details, and entry button.
def start_page_content() -> html.Div:
    content = dbc.Container(
        className="my-5",
        children=[
            html.H1("Hello on my website!", className="mb-3"),
            html.P(
                "This website is about Project 2: Hollywood Actors and Actresses.",
                className="mb-2",
            ),
            html.P(
                "It collects actor, movie, genre, and award data and presents insights and analytics in an interactive way.",
                className="mb-4",
            ),
            dbc.Card(
                className="mb-4 shadow-sm",
                children=[
                    dbc.CardBody(
                        children=[
                            html.H5("Project Information", className="mb-3"),
                            html.P(
                                "Course: Applied Data Science with Python (Winter Semester 2026/2027)",
                                className="mb-1",
                            ),
                            html.P(
                                "Student: Anna Grahl (Matriculation No.: 3512511)",
                                className="mb-1",
                            ),
                            html.P(
                                "Data Sources: Top 50 actors list, TMDB API, Wikidata, and local SQLite database",
                                className="mb-2",
                            ),
                            html.P("Features:", className="mb-1"),
                            html.Ul(
                                className="mb-0",
                                children=[
                                    html.Li("Actor overview and profiles"),
                                    html.Li("All movies with release years"),
                                    html.Li("Awards by year"),
                                    html.Li("Genres per actor"),
                                    html.Li("Average ratings (overall and per year)"),
                                    html.Li("Top 5 movies with year and genre"),
                                ],
                            ),
                        ]
                    )
                ],
            ),
            dbc.Button(
                "Show the solution",
                id="start_button",
                color="primary",
                href=f"{config.ROUTE_ACTORS}",
            ),
        ],
    )

    return html.Div(children=[content])