import dash
from dash import Input, Output, State, ctx, dcc, html, ALL, no_update
import dash_bootstrap_components as dbc
from dash_bootstrap_templates import load_figure_template

import config
from ui.pages import actor_overview_page, start_page
from ui.pages.actor_details import (
    actor_details_col,
    actor_details_layout,
    actor_list_col,
    actor_movies_section,
)


#Fileheader
#Create the Dash application with a shared navbar, URL routing, and filter callbacks.


#Create and configure the Dash application with layout and callbacks.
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

    _register_routing_callbacks(app)
    _register_filter_callbacks(app)
    return app


#Register callbacks that render pages and load actor details based on the URL.
def _register_routing_callbacks(app: dash.Dash) -> None:
    #Render the page component matching the active URL pathname.
    @app.callback(
        Output("page-content", "children"),
        Input("url", "pathname"),
    )
    def render_page(pathname: str | None):
        if pathname == config.ROUTE_ACTORS:
            return actor_overview_page.actor_overview_content()

        if _is_actor_details_path(pathname):
            actor_id = _extract_actor_id(pathname)
            return actor_details_layout.actor_details_content(actor_id)

        return start_page.start_page_content()

    #Render the right-hand actor details column inside its loading wrapper.
    @app.callback(
        Output("actor-details-container", "children"),
        Input("url", "pathname"),
    )
    def render_actor_details(pathname: str | None):
        if not _is_actor_details_path(pathname):
            return no_update

        actor_id = _extract_actor_id(pathname)
        return actor_details_col.actor_details_col(actor_id)


#Register callbacks for actor search bars and the filmography filter controls.
def _register_filter_callbacks(app: dash.Dash) -> None:
    #Filter the actor details list and keep the currently active actor highlighted.
    @app.callback(
        Output("actor-list-container", "children"),
        Input("actor-search-input", "value"),
        State("url", "pathname"),
        prevent_initial_call=True,
    )
    def filter_actors_list(search_query: str | None, pathname: str | None):
        if search_query is None:
            return no_update

        current_id = (
            _extract_actor_id(pathname) if _is_actor_details_path(pathname) else None
        )
        return actor_list_col.build_actor_list_items(
            search_query=search_query,
            current_shown_id=current_id,
        )

    #Filter the overview actor list when the search input changes.
    @app.callback(
        Output("overview-list-container", "children"),
        Input("overview-search-input", "value"),
        prevent_initial_call=True,
    )
    def filter_overview_actors(search_query: str | None):
        if search_query is None:
            return no_update

        return actor_overview_page.build_overview_actor_list(search_query=search_query)


    #Apply or clear the filters for the actor's full movie table.
    @app.callback(
        Output("all-movies-table-container", "children"),
        Output({"type": "movie-filter", "field": ALL}, "value"),
        Input("all-movies-apply-btn", "n_clicks"),
        Input("all-movies-reset-btn", "n_clicks"),
        Input({"type": "movie-filter", "field": ALL}, "n_submit"),
        State({"type": "movie-filter", "field": ALL}, "value"),
        State("all-movies-store", "data"),
        prevent_initial_call=True,
    )
    def update_actor_all_movies(
        apply_clicks: int | None,
        reset_clicks: int | None,
        submits: list[int | None],
        filter_values: list,
        movies_data: list[dict] | None,
    ):
        no_filter_change = [no_update] * len(filter_values)
        if not ctx.triggered_id or not (apply_clicks or reset_clicks or any(submits)):
            return no_update, no_filter_change

        if ctx.triggered_id == "all-movies-reset-btn":
            return (
                actor_movies_section.build_all_movies_table(movies_data=movies_data),
                ["", None, None],
            )

        name_query, year_filter, min_rating = filter_values
        return (
            actor_movies_section.build_all_movies_table(
                movies_data=movies_data,
                name_query=name_query,
                year_filter=year_filter,
                min_rating=min_rating,
            ),
            no_filter_change,
        )


#Build the shared top navigation bar for the application.
def _build_navbar() -> dbc.NavbarSimple:
    return dbc.NavbarSimple(
        brand="Actors and Actresses",
        brand_href=config.ROUTE_START,
        className="flex-shrink-0",
    )


#Check whether the given URL pathname points to an actor details route.
def _is_actor_details_path(pathname: str | None) -> bool:
    return bool(pathname and pathname.startswith(config.ROUTE_ACTOR_DETAILS_PREFIX))


#Extract a numeric actor ID from a detail route path, or return 0 if invalid.
def _extract_actor_id(path: str | None) -> int:
    if not path:
        return 0
    raw_id = path[len(config.ROUTE_ACTOR_DETAILS_PREFIX) :]
    try:
        return int(raw_id)
    except ValueError:
        return 0