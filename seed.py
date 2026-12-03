from app import app
from models import db, Movie
from data_manager import DataManager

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

data_manager = DataManager()

with app.app_context():
    db.create_all()
    user = data_manager.create_user("Alice")

    for title in sample_movies:
        movie = Movie(name=title, user_id=user.id)
        data_manager.add_movie(movie)

    print(f"Added {len(data_manager.get_movies(user.id))} movies for {user.name}.")