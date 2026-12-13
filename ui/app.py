from dash import dcc, html
import dash_bootstrap_components as dbc
import dash
from dash import Input, Output, dcc, html
from ui.pages.actor_details import actor_details_page
from ui.pages import start_page, actor_overview_page

#navbar defined here, because this is used all over the app
def _build_navbar() -> dbc.NavbarSimple:
    return dbc.NavbarSimple(
        brand="Actors and Actresses",
        brand_href="/",
        className="flex-shrink-0",
    )

def create_app() -> dash.Dash:
    app = dash.Dash(
        __name__,
        external_stylesheets=[dbc.themes.MINTY],
    )

    app.layout = html.Div(
        className="vh-100 d-flex flex-column",
        children = [
            dcc.Location(id="url", refresh=False),
            _build_navbar(),
            html.Div(id="page-content", className="flex-grow-1 overflow-auto"),
        ]
    )

    #is called, when the route changes
    #triggers renderin of next page
    @app.callback(
        Output("page-content", "children"),
        Input("url", "pathname"),
    )
    def render_page(pathname: str | None):
        if not pathname:
            return start_page.start_page_content()
        
        if pathname == "/actors":
            return actor_overview_page.actor_overview_content()

        if pathname.startswith("/actor_details/"):
            actor_id: int = _extract_actor_id(pathname)
            return actor_details_page.actor_details_content(actor_id)
        return start_page.start_page_content()

    return app



def _extract_actor_id(path: str) -> int:
    try:
        return int(path[len("/actor_details/"):])
    except ValueError:
        return 0