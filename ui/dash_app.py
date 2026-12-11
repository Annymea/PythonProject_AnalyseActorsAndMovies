import textwrap
from dash import Dash, Input, Output, dash_table, dcc, html
import plotly.graph_objects as go

from classes.actor import Actor
from database import database_analytic, database_functions


def _extract_year(release_date: str | None) -> str:
    if not release_date:
        return "N/A"
    year = str(release_date)[:4]
    return year if len(year) == 4 and year.isdigit() else "N/A"


def _build_yearly_rating_figure(
    yearly_ratings: list[tuple[str, float, int]], actor_name: str
) -> go.Figure:
    fig = go.Figure()
    if not yearly_ratings:
        fig.update_layout(
            title=f"Average Rating per Year – {actor_name}",
            xaxis_title="Year",
            yaxis_title="Average Rating (0–10)",
            annotations=[
                {
                    "text": "No yearly rating data available",
                    "xref": "paper",
                    "yref": "paper",
                    "x": 0.5,
                    "y": 0.5,
                    "showarrow": False,
                }
            ],
        )
        return fig

    years = [item[0] for item in yearly_ratings]
    avgs = [item[1] for item in yearly_ratings]
    counts = [item[2] for item in yearly_ratings]

    fig.add_trace(
        go.Bar(
            x=years,
            y=avgs,
            text=[f"{avg:.2f} ({cnt})" for avg, cnt in zip(avgs, counts)],
            textposition="outside",
            name="Avg Rating",
        )
    )
    fig.update_layout(
        title=f"Average Rating per Year – {actor_name}",
        xaxis_title="Release Year",
        yaxis_title="Average Rating (0–10)",
        yaxis={"range": [0, 10.5]},
        template="plotly_white",
    )
    return fig


def _build_genre_figure(
    genre_counts: list[tuple[str, int]], actor_name: str
) -> go.Figure:
    fig = go.Figure()
    if not genre_counts:
        fig.update_layout(
            title=f"Movie Genres – {actor_name}",
            annotations=[
                {
                    "text": "No genre data available",
                    "xref": "paper",
                    "yref": "paper",
                    "x": 0.5,
                    "y": 0.5,
                    "showarrow": False,
                }
            ],
        )
        return fig

    genres = [item[0] for item in genre_counts]
    counts = [item[1] for item in genre_counts]

    fig.add_trace(
        go.Bar(
            x=counts,
            y=genres,
            orientation="h",
            text=counts,
            textposition="outside",
            name="Movies",
        )
    )
    fig.update_layout(
        title=f"Genres per Actor – {actor_name}",
        xaxis_title="Number of Movies",
        yaxis_title="Genre",
        yaxis={"autorange": "reversed"},
        template="plotly_white",
    )
    return fig


def create_dash_app() -> Dash:
    app = Dash(__name__, title="Hollywood Actors & Actresses Analytics")
    actors: list[Actor] = database_functions.get_all_actors()

    actor_map: dict[int, Actor] = {
        actor.internal_id: actor
        for actor in actors
        if actor.internal_id is not None
    }

    dropdown_options = [
        {
            "label": (
                f"#{actor.internal_ranking} – {actor.name}"
                if actor.internal_ranking is not None
                else actor.name
            ),
            "value": actor.internal_id,
        }
        for actor in actors
        if actor.internal_id is not None
    ]

    default_actor_id = dropdown_options[0]["value"] if dropdown_options else None

    app.layout = html.Div(
        style={"maxWidth": "1200px", "margin": "0 auto", "padding": "24px", "fontFamily": "Arial, sans-serif"},
        children=[
            html.H1("Hollywood Actors & Actresses – Analytics Dashboard"),
            html.P("Select an actor or actress to explore ratings, genres, top movies, awards, and full filmography."),
            html.Label("Select Actor / Actress:", style={"fontWeight": "bold"}),
            dcc.Dropdown(
                id="actor-dropdown",
                options=dropdown_options,
                value=default_actor_id,
                clearable=False,
                placeholder="Choose an actor...",
                style={"marginTop": "8px", "marginBottom": "24px"},
            ),
            html.Div(id="actor-profile-card", style={"marginBottom": "24px"}),
            html.Div(
                style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "20px", "marginBottom": "24px"},
                children=[
                    dcc.Graph(id="yearly-rating-chart"),
                    dcc.Graph(id="genre-count-chart"),
                ],
            ),
            html.H3("Top 5 Highest-Rated Movies"),
            html.Div(id="top-movies-container", style={"marginBottom": "24px"}),
            html.H3("Awards"),
            html.Div(id="awards-container", style={"marginBottom": "24px"}),
            html.H3("All Movies with Release Year"),
            html.Div(id="all-movies-container"),
        ],
    )

    @app.callback(
        Output("actor-profile-card", "children"),
        Output("yearly-rating-chart", "figure"),
        Output("genre-count-chart", "figure"),
        Output("top-movies-container", "children"),
        Output("awards-container", "children"),
        Output("all-movies-container", "children"),
        Input("actor-dropdown", "value"),
    )
    def update_actor_view(selected_actor_id: int | None):
        if selected_actor_id is None or selected_actor_id not in actor_map:
            empty_fig = go.Figure()
            msg = html.P("No actor selected or no data available.")
            return msg, empty_fig, empty_fig, msg, msg, msg

        actor = actor_map[selected_actor_id]
        avg_rating = database_analytic.get_actor_average_rating(selected_actor_id)
        avg_text = f"{avg_rating:.2f} / 10" if avg_rating is not None else "N/A"
        short_bio = textwrap.shorten(
            (actor.biography or "N/A").strip(), width=400, placeholder="..."
        )

        profile_card = html.Div(
            style={
                "border": "1px solid #ddd",
                "borderRadius": "8px",
                "padding": "16px",
                "backgroundColor": "#fafafa",
            },
            children=[
                html.H2(actor.name, style={"marginTop": 0}),
                html.P(
                    f"Ranking: {actor.internal_ranking if actor.internal_ranking is not None else 'N/A'} | "
                    f"Birthdate: {actor.birthdate or 'N/A'} | "
                    f"Overall Avg Rating: {avg_text}"
                ),
                html.P(f"Biography: {short_bio}"),
            ],
        )

        yearly_ratings = (
            database_analytic.get_actor_yearly_average_ratings(selected_actor_id)
            if hasattr(database_analytic, "get_actor_yearly_average_ratings")
            else []
        )
        genre_counts = (
            database_analytic.get_actor_genre_counts(selected_actor_id)
            if hasattr(database_analytic, "get_actor_genre_counts")
            else []
        )

        yearly_fig = _build_yearly_rating_figure(yearly_ratings, actor.name)
        genre_fig = _build_genre_figure(genre_counts, actor.name)

        # Top 5 Filme
        top_movies = database_analytic.get_actor_top_movies(selected_actor_id, limit=5)
        if not top_movies:
            top_movies_ui = html.P("No rated movies found.")
        else:
            top_rows = []
            for rank, item in enumerate(top_movies, start=1):
                # Unterstützt sowohl Movie-Objekte als auch TopMovieResult-Objekte
                movie = getattr(item, "movie", item)
                genres_list = getattr(item, "genres", None)
                genres_str = (
                    ", ".join(genres_list)
                    if isinstance(genres_list, list) and genres_list
                    else "N/A"
                )
                top_rows.append(
                    {
                        "Rank": rank,
                        "Title": movie.title,
                        "Year": _extract_year(movie.release_date),
                        "Rating": f"{movie.rating:.1f}" if movie.rating is not None else "N/A",
                        "Genres": genres_str,
                    }
                )
            top_movies_ui = dash_table.DataTable(
                data=top_rows,
                columns=[{"name": c, "id": c} for c in ["Rank", "Title", "Year", "Rating", "Genres"]],
                style_cell={"textAlign": "left", "padding": "8px"},
            )

        # Awards (falls vorhanden)
        awards = (
            database_analytic.get_actor_awards(selected_actor_id)
            if hasattr(database_analytic, "get_actor_awards")
            else []
        )
        if not awards:
            awards_ui = html.P("No awards stored in database yet.")
        else:
            award_rows = [
                {
                    "Year": str(yr) if yr is not None else "N/A",
                    "Award": name,
                    "Movie": mov or "N/A",
                }
                for name, yr, mov in awards
            ]
            awards_ui = dash_table.DataTable(
                data=award_rows,
                columns=[{"name": c, "id": c} for c in ["Year", "Award", "Movie"]],
                style_cell={"textAlign": "left", "padding": "8px"},
            )

        # Alle Filme mit Jahr
        all_movies = (
            database_analytic.get_actor_all_movies(selected_actor_id)
            if hasattr(database_analytic, "get_actor_all_movies")
            else []
        )
        if not all_movies:
            all_movies_ui = html.P("No movies found.")
        else:
            movie_rows = [
                {
                    "Title": m.title,
                    "Year": _extract_year(m.release_date),
                    "Rating": f"{m.rating:.1f}" if m.rating is not None else "N/A",
                }
                for m in all_movies
            ]
            all_movies_ui = dash_table.DataTable(
                data=movie_rows,
                columns=[{"name": c, "id": c} for c in ["Title", "Year", "Rating"]],
                page_size=15,
                style_cell={"textAlign": "left", "padding": "8px"},
            )

        return (
            profile_card,
            yearly_fig,
            genre_fig,
            top_movies_ui,
            awards_ui,
            all_movies_ui,
        )

    return app


if __name__ == "__main__":
    dash_app = create_dash_app()
    dash_app.run(debug=True)