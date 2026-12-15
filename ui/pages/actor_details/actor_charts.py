import plotly.graph_objects as go

#Fileheader
#Build Plotly figures for yearly average movie ratings and actor genre counts.


#Build a bar chart showing the actor's average movie rating per release year.
def build_yearly_rating_figure(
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


#Build a horizontal bar chart showing movie counts per genre for an actor.
def build_genre_figure(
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
