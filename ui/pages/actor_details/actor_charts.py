#Fileheader
#Build Plotly figures for yearly average movie ratings and actor genre counts.

import plotly.graph_objects as go


#Build a line chart showing the actor's average movie rating per release year.
def build_yearly_rating_figure(
    yearly_ratings: list[tuple[str, float, int]], actor_name: str
) -> go.Figure:
    fig = go.Figure()
    if not yearly_ratings:
        fig.update_layout(
            title=f"Average Rating per Year – {actor_name}",
            xaxis_title="Year",
            yaxis_title="Average Rating (0–10)",
            template="minty",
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

    years: list[int] = [int(item[0]) for item in yearly_ratings]
    avgs: list[float] = [item[1] for item in yearly_ratings]
    counts: list[int] = [item[2] for item in yearly_ratings]

    #Align first tick to a clean 5-year boundary
    start_tick: int = (min(years) // 5) * 5

    fig.add_trace(
        go.Scatter(
            x=years,
            y=avgs,
            mode="lines+markers",
            text=[f"{avg:.1f}" for avg in avgs],
            textposition="top center",
            textfont={"size": 12},
            line={"width": 3},
            marker={"size": 8},
            cliponaxis=False,
            name="Avg Rating",
            customdata=counts,
            hovertemplate=(
                "Year: %{x}<br>"
                "Avg Rating: %{y:.2f} / 10<br>"
                "Movies: %{customdata}<extra></extra>"
            ),
        )
    )
    fig.update_layout(
        title=f"Average Rating per Year – {actor_name}",
        xaxis_title="Release Year",
        yaxis_title="Average Rating (0–10)",
        xaxis={
            "tickmode": "linear",
            "tick0": start_tick,
            "dtick": 5,
            "tickformat": "d",
            "range": [min(years) - 1, max(years) + 1],
        },
        yaxis={"range": [0, 10.8]},
        template="minty",
    )
    return fig


#Build a horizontal bar chart showing movie counts per genre for an actor.
def build_genre_figure(
    genre_counts: list[tuple[str, int]], actor_name: str
) -> go.Figure:
    fig = go.Figure()
    if not genre_counts:
        fig.update_layout(
            title=f"Movie Genres – {actor_name}",
            template="minty",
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

    genres: list[str] = [item[0] for item in genre_counts]
    counts: list[int] = [item[1] for item in genre_counts]
    max_count: int = max(counts)

    fig.add_trace(
        go.Bar(
            x=counts,
            y=genres,
            orientation="h",
            text=counts,
            textposition="outside",
            textfont={"size": 13},
            constraintext="none",
            cliponaxis=False,
            name="Movies",
        )
    )
    fig.update_layout(
        title=f"Genres per Actor – {actor_name}",
        xaxis_title="Number of Movies",
        yaxis_title="Genre",
        xaxis={"range": [0, max_count * 1.15]},
        yaxis={"autorange": "reversed"},
        template="minty",
    )
    return fig