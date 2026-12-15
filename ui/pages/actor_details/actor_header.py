import dash_bootstrap_components as dbc
from dash import html

import config
from classes.actor import Actor
from database import actor_analytics


#Fileheader
#Render the actor profile header, portrait image, and biography paragraphs.


#TMDB person gender codes mapped to human-readable labels
GENDER_LABELS: dict[int, str] = {
    1: "Female",
    2: "Male",
    3: "Non-binary",
}



#Build the top profile section containing key metadata and portrait image.
def build_actor_header(actor: Actor) -> dbc.Row:
    # Only query average rating when an internal database ID is available
    avg_rating = (
        actor_analytics.get_actor_average_rating(actor.internal_id)
        if actor.internal_id is not None
        else None
    )
    gender_text = GENDER_LABELS.get(actor.gender, "N/A") if actor.gender else "N/A"
    avg_text = f"{avg_rating:.2f} / 10" if avg_rating is not None else "N/A"

    metadata = dbc.Col(
        md=8,
        children=[
            html.H1(actor.name, className="mb-3"),
            html.P(f"Geburtstag: {actor.birthdate or 'N/A'}", className="mb-1"),
            html.P(f"Gender: {gender_text}", className="mb-1"),
            html.P(f"Average Rating: {avg_text}", className="mb-0"),
        ],
    )
    image_col = dbc.Col(
        md=4,
        className="text-md-end",
        children=[_build_actor_image(actor)],
    )

    return dbc.Row(
        className="align-items-start mb-4 g-4",
        children=[metadata, image_col],
    )




#Build the actor portrait image or a placeholder card if missing.
def _build_actor_image(actor: Actor):
    
    if not actor.image_url:
        return dbc.Card(
            dbc.CardBody("No image available", className="text-center text-muted py-5"),
            className="bg-light",
        )

    # Support both full URLs and relative TMDB image paths
    img_src = (
        actor.image_url
        if actor.image_url.startswith("http")
        else f"{config.TMDB_IMAGE_BASE_URL}{actor.image_url}"
    )
    return html.Img(
        src=img_src,
        alt=actor.name,
        className="img-fluid rounded shadow-sm",
    )




#Render the actor biography split into clean paragraphs.
def build_actor_biography(actor: Actor) -> html.Div:
    
    if not actor.biography:
        paragraphs = [html.P("No biography available.", className="text-muted")]
    else:
        # Ignore empty lines so consecutive line breaks do not create blank paragraphs
        paragraphs = [
            html.P(line.strip(), className="mb-2")
            for line in actor.biography.splitlines()
            if line.strip()
        ]

    return html.Div(
        className="mb-4",
        children=[
            html.H5("Biographie"),
            *paragraphs,
        ],
    )
