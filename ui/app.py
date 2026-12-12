from dash import dcc, html
import dash_bootstrap_components as dbc
import dash
from dash import Input, Output, dcc, html
from . import start_page

#navbar defined here, because this is used all over the app
def _build_navbar() -> dbc.NavbarSimple:
    return dbc.NavbarSimple(
        brand="Actors and Actresses",
        brand_href="/",
    )

#todo: noch ein Platzhalter, damit ich das Routing testen kann
def _build_actors_placeholder() -> html.Div:
    # Hier baust du später deine echte Schauspielerliste aus der DB ein
    return html.Div(
        className="py-5",
        children=[
            html.H2("Actors and Actresses", className="mb-3"),
            html.P("Hier erscheint als Nächstes die Liste aller Schauspieler:innen."),
            dbc.Button("Back to Start", href="/", color="secondary", outline=True),
        ],
    )

def create_app() -> dash.Dash:
    app = dash.Dash(
        __name__,
        external_stylesheets=[dbc.themes.MINTY],
    )

    app.layout = html.Div(
        [
            dcc.Location(id="url", refresh=False),
            _build_navbar(),
            dbc.Container(id="page-content"),
        ]
    )

    #is called, when the route changes
    #triggers renderin of next page
    @app.callback(
        Output("page-content", "children"),
        Input("url", "pathname"),
    )
    def render_page(pathname: str | None):
        if pathname == "/actors":
            return _build_actors_placeholder()
        return start_page.start_page_content()

    return app

