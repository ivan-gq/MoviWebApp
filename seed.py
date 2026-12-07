import os
import requests
from dotenv import load_dotenv
from app import app
from models import db, Movie
from data_manager import DataManager

load_dotenv()
OMDB_API_KEY = os.getenv("OMDB_API_KEY")

sample_movies = [
    "The Shawshank Redemption",
    "The Dark Knight",
    "Inception",
    "Pulp Fiction",
    "Interstellar",
    "Parasite",
    "Spirited Away",
    "One Battle After Another",
    "Sinners",
    "Peaky Blinders: The Immortal Man",
]


def fetch_omdb_details(title: str) -> dict:
    """Fetch official title, director, year, and poster URL from OMDb."""
    fallback = {"name": title, "director": None, "year": None, "poster": None}
    if not OMDB_API_KEY:
        print("Warning: OMDB_API_KEY not found in .env; seeding without posters.")
        return fallback

    try:
        response = requests.get(
            "http://www.omdbapi.com/",
            params={"apikey": OMDB_API_KEY, "t": title},
            timeout=5,
        )
        response.raise_for_status()
        data = response.json()

        if data.get("Response") != "True":
            print(f"Not found on OMDb: {title}")
            return fallback

        raw_year = data.get("Year", "")[:4]
        raw_poster = data.get("Poster")

        return {
            "name": data.get("Title", title),
            "director": data.get("Director") if data.get("Director") != "N/A" else None,
            "year": int(raw_year) if raw_year.isdigit() else None,
            "poster": raw_poster if raw_poster and raw_poster != "N/A" else None,
        }
    except (requests.RequestException, ValueError) as e:
        print(f"OMDb request failed for '{title}': {e}")
        return fallback


data_manager = DataManager()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        user = data_manager.create_user("Alice")

        for title in sample_movies:
            details = fetch_omdb_details(title)
            movie = Movie(
                name=details["name"],
                director=details["director"],
                year=details["year"],
                poster=details["poster"],
                user_id=user.id,  # Already a uuid.UUID object
            )
            data_manager.add_movie(movie)
            print(f"Seeded: {movie.name} | Poster: {'Yes' if movie.poster else 'No'}")

        print(f"\nDone! Added {len(data_manager.get_movies(user.id))} movies for {user.name}.")