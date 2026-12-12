from dash import dcc, html
import dash_bootstrap_components as dbc
import dash
from dash import Input, Output, State, dcc, html
from . import start_page

def _build_navbar() -> dbc.NavbarSimple:
    return dbc.NavbarSimple(
        brand="Actors and Actresses",
        brand_href="/",
        children=[
            dbc.NavItem(dbc.NavLink("Start", href="/")),
            dbc.NavItem(dbc.NavLink("Actors", href="/actors")),
        ],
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

    @app.callback(
        Output("url", "pathname"),
        Input("start_button", "n_clicks"),
        State("url", "pathname"),
        prevent_initial_call=True,
    )
    def go_to_actors(n_clicks: int, current_path: str | None) -> str:
        if n_clicks and current_path != "/actors":
            return "/actors"
        return current_path or "/"

    @app.callback(
        Output("page-content", "children"),
        Input("url", "pathname"),
    )
    def render_page(pathname: str | None):
        if pathname == "/actors":
            return _build_actors_placeholder()
        return start_page.start_page_content()

    return app

