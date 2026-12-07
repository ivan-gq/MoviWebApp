import logging
import os
import requests
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, abort, flash
from models import db, User, Movie
from data_manager import DataManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()
OMDB_API_KEY = os.getenv("OMDB_API_KEY")

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///movies.db"
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key")

db.init_app(app)
data_manager = DataManager()


# 1. Home page: list all users + form to add a new user
@app.route("/", methods=["GET"])
def index():
    users = data_manager.get_users()
    return render_template("index.html", users=users)


# 2 & 3. Create a new user and redirect back to home
@app.route("/users", methods=["POST"])
def create_user():
    name = request.form.get("name", "").strip()
    if not name:
        flash("Please enter a valid user name.", "error")
        return redirect(url_for("index"))

    new_user = data_manager.create_user(name)
    if new_user:
        flash(f"User '{new_user.name}' created!", "success")
    else:
        flash("Could not create user due to a database error.", "error")

    return redirect(url_for("index"))


# 4. Display a specific user's favorite movies
@app.route("/users/<uuid:user_id>/movies", methods=["GET"])
def user_movies(user_id):
    user = db.session.get(User, user_id)
    if not user:
        abort(404)

    movies = data_manager.get_movies(user_id)
    return render_template("movies.html", user=user, movies=movies)


# 5. Fetch movie info from OMDb and add to user's favorites
@app.route("/users/<uuid:user_id>/movies", methods=["POST"])
def add_movie(user_id):
    user = db.session.get(User, user_id)
    if not user:
        abort(404)

    title = request.form.get("name", "").strip()
    if not title:
        flash("Please enter a movie title.", "error")
        return redirect(url_for("user_movies", user_id=user_id))

    movie_name = title
    director = None
    year = None
    poster = None

    if not OMDB_API_KEY:
        logger.warning("OMDB_API_KEY is not set in .env; skipping OMDb lookup.")
        flash("OMDb API key missing; saved movie with title only.", "warning")
    else:
        try:
            response = requests.get(
                "http://www.omdbapi.com/",
                params={"apikey": OMDB_API_KEY, "t": title},
                timeout=5,
            )
            response.raise_for_status()
            data = response.json()

            if data.get("Response") == "True":
                movie_name = data.get("Title", title)
                director = data.get("Director") if data.get("Director") != "N/A" else None

                raw_year = data.get("Year", "")[:4]
                year = int(raw_year) if raw_year.isdigit() else None

                raw_poster = data.get("Poster")
                poster = raw_poster if raw_poster and raw_poster != "N/A" else None
            else:
                flash(f"'{title}' was not found on OMDb; saved with basic title only.", "warning")

        except requests.exceptions.Timeout:
            flash("OMDb took too long to respond. Saved movie without poster details.", "warning")
        except (requests.exceptions.RequestException, ValueError) as e:
            logger.error("OMDb API error for '%s': %s", title, e)
            flash("Could not reach OMDb right now. Saved movie without poster details.", "warning")

    new_movie = Movie(
        name=movie_name,
        director=director,
        year=year,
        poster=poster,
        user_id=user_id,
    )
    saved_movie = data_manager.add_movie(new_movie)

    if saved_movie:
        flash(f"Added '{saved_movie.name}' to {user.name}'s favorites!", "success")
    else:
        flash("Database error: could not save the movie. Please try again.", "error")

    return redirect(url_for("user_movies", user_id=user_id))


# 6. Update a movie's title directly without calling OMDb
@app.route("/users/<uuid:user_id>/movies/<uuid:movie_id>/update", methods=["POST"])
def update_movie(user_id, movie_id):
    new_name = request.form.get("new_name", "").strip()
    if not new_name:
        flash("Movie title cannot be empty.", "error")
        return redirect(url_for("user_movies", user_id=user_id))

    updated = data_manager.update_movie(movie_id, new_name)
    if updated:
        flash(f"Updated title to '{updated.name}'.", "success")
    else:
        flash("Could not update movie.", "error")

    return redirect(url_for("user_movies", user_id=user_id))


# 7. Delete a movie from a user's list
@app.route("/users/<uuid:user_id>/movies/<uuid:movie_id>/delete", methods=["POST"])
def delete_movie(user_id, movie_id):
    if data_manager.delete_movie(movie_id):
        flash("Movie removed from favorites.", "success")
    else:
        flash("Could not remove movie.", "error")

    return redirect(url_for("user_movies", user_id=user_id))


# Custom HTTP Error Handlers
@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404


@app.errorhandler(500)
def internal_server_error(e):
    db.session.rollback()
    return render_template("500.html"), 500


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5001)
