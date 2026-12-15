import dash
import dash_bootstrap_components as dbc
from dash import Input, Output, dcc, html
from dash_bootstrap_templates import load_figure_template

import config
from ui.pages import actor_overview_page, start_page
from ui.pages.actor_details import actor_details_layout, actor_list_col, actor_details_col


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
        suppress_callback_exceptions=True,
    )
    load_figure_template("minty")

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

    #Filter the actor details list and keep the currently active actor highlighted.
    @app.callback(
        Output("actor-list-container", "children"),
        Input("actor-search-input", "value"),
        Input("url", "pathname"),
    )
    def filter_actors_list(search_query: str | None, pathname: str | None):
        current_id = (
            _extract_actor_id(pathname)
            if pathname and pathname.startswith(config.ROUTE_ACTOR_DETAILS_PREFIX)
            else None
        )
        return actor_list_col.build_actor_list_items(
            search_query=search_query,
            current_shown_id=current_id,
        )


    #Filter the overview actor list when the search input changes.
    @app.callback(
        Output("overview-list-container", "children"),
        Input("overview-search-input", "value"),
    )
    def filter_overview_actors(search_query: str | None):
        return actor_overview_page.build_overview_actor_list(search_query=search_query)



    #Render the right-hand actor details column inside its loading wrapper.
    @app.callback(
        Output("actor-details-container", "children"),
        Input("url", "pathname"),
    )
    def render_actor_details(pathname: str | None):
        if not pathname or not pathname.startswith(config.ROUTE_ACTOR_DETAILS_PREFIX):
            return dash.no_update

        actor_id = _extract_actor_id(pathname)
        return actor_details_col.actor_details_col(actor_id)


    
    return app