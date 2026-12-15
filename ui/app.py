import dash
from dash import Input, Output, dcc, html
import dash_bootstrap_components as dbc

import config
from ui.pages import actor_overview_page, start_page
from ui.pages.actor_details import actor_details_layout


#Fileheader
#Create the Dash application with a shared navbar and URL-based page routing.



#Build the shared top navigation bar for the application.
def _build_navbar() -> dbc.NavbarSimple:
    return dbc.NavbarSimple(
        brand="Actors and Actresses",
        brand_href=config.ROUTE_START,
        className="flex-shrink-0",
    )


#Extract a numeric actor ID from a detail route path, or return 0 if invalid.
def _extract_actor_id(path: str) -> int:
    raw_id = path[len(config.ROUTE_ACTOR_DETAILS_PREFIX) :]
    try:
        return int(raw_id)
    except ValueError:
        return 0


#Create and configure the Dash application with page routing.
def create_app() -> dash.Dash:
    app = dash.Dash(
        __name__,
        external_stylesheets=[dbc.themes.MINTY],
    )

    app.layout = html.Div(
        className="vh-100 d-flex flex-column",
        children=[
            dcc.Location(id="url", refresh=False),
            _build_navbar(),
            html.Div(id="page-content", className="flex-grow-1 overflow-auto"),
        ],
    )

    #Render the page component matching the active URL pathname.
    @app.callback(
        Output("page-content", "children"),
        Input("url", "pathname"),
    )
    def render_page(pathname: str | None):
        if not pathname:
            return start_page.start_page_content()

        if pathname == config.ROUTE_ACTORS:
            return actor_overview_page.actor_overview_content()

        if pathname.startswith(config.ROUTE_ACTOR_DETAILS_PREFIX):
            actor_id = _extract_actor_id(pathname)
            return actor_details_layout.actor_details_content(actor_id)

        return start_page.start_page_content()

    return app