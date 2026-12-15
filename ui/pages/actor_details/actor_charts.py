import plotly.graph_objects as go

#Fileheader
#Build Plotly figures for yearly average movie ratings and actor genre counts.



#Shared chart styling and axis defaults
CHART_TEMPLATE: str = "minty"
YEAR_TICK_STEP: int = 5
GENRE_X_AXIS_PADDING: float = 1.15


#Build a line chart showing the actor's average movie rating per release year.
def build_yearly_rating_figure(
    yearly_ratings: list[tuple[str, float, int]], actor_name: str
) -> go.Figure:
    title = f"Average Rating per Year – {actor_name}"
    if not yearly_ratings:
        return _build_empty_figure(
            title=title,
            message="No yearly rating data available",
            xaxis_title="Year",
            yaxis_title="Average Rating (0–10)",
        )

    years: list[int] = [int(item[0]) for item in yearly_ratings]
    avgs: list[float] = [item[1] for item in yearly_ratings]
    counts: list[int] = [item[2] for item in yearly_ratings]
    start_tick: int = (min(years) // YEAR_TICK_STEP) * YEAR_TICK_STEP

    fig = go.Figure(
        data=[
            go.Scatter(
                x=years,
                y=avgs,
                mode="lines+markers",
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
        ]
    )
    fig.update_layout(
        title=title,
        xaxis_title="Release Year",
        yaxis_title="Average Rating (0–10)",
        xaxis={
            "tickmode": "linear",
            "tick0": start_tick,
            "dtick": YEAR_TICK_STEP,
            "tickformat": "d",
            "range": [min(years) - 1, max(years) + 1],
        },
        yaxis={"range": [0, 10.5]},
        template=CHART_TEMPLATE,
    )
    return fig


#Build a horizontal bar chart showing movie counts per genre for an actor.
def build_genre_figure(
    genre_counts: list[tuple[str, int]], actor_name: str
) -> go.Figure:
    title = f"Genres per Actor – {actor_name}"
    if not genre_counts:
        return _build_empty_figure(
            title=title,
            message="No genre data available",
        )

    genres: list[str] = [item[0] for item in genre_counts]
    counts: list[int] = [item[1] for item in genre_counts]

    fig = go.Figure(
        data=[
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
        ]
    )
    fig.update_layout(
        title=title,
        xaxis_title="Number of Movies",
        yaxis_title="Genre",
        xaxis={"range": [0, max(counts) * GENRE_X_AXIS_PADDING]},
        yaxis={"autorange": "reversed"},
        template=CHART_TEMPLATE,
    )
    return fig


#Build an empty placeholder figure with a centered status message.
def _build_empty_figure(
    title: str,
    message: str,
    xaxis_title: str | None = None,
    yaxis_title: str | None = None,
) -> go.Figure:
    fig = go.Figure()
    fig.update_layout(
        title=title,
        xaxis_title=xaxis_title,
        yaxis_title=yaxis_title,
        template=CHART_TEMPLATE,
        annotations=[
            {
                "text": message,
                "xref": "paper",
                "yref": "paper",
                "x": 0.5,
                "y": 0.5,
                "showarrow": False,
            }
        ],
    )
    return fig