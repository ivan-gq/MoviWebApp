import os
import requests
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, abort, flash
from models import db, User, Movie
from data_manager import DataManager

load_dotenv()
OMDB_API_KEY = os.getenv("OMDB_API_KEY")


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///movies.db"
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key")
db.init_app(app)

data_manager = DataManager()

@app.route("/", methods=["GET"])
def index():
    users = data_manager.get_users()
    return render_template("index.html", users=users)

@app.route("/users", methods=["POST"])
def create_user():
    name = request.form.get("name", "").strip()
    if name:
        data_manager.create_user(name)
    return redirect(url_for("index"))

@app.route("/users/<int:user_id>/movies", methods=["GET"])
def user_movies(user_id):
    user = db.session.get(User, user_id)
    if not user:
        abort(404)

    movies = data_manager.get_movies(user_id)
    return render_template("movies.html", user=user, movies=movies)

@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404

@app.errorhandler(500)
def internal_server_error(e):
    db.session.rollback()
    return render_template("500.html"), 500

@app.route("/users/<int:user_id>/movies", methods=["POST"])
def add_movie(user_id):
    title = request.form.get("name", "").strip()
    if not title:
        flash("Please enter a movie title.", "error")
        return redirect(url_for("user_movies", user_id=user_id))

    movie_name, director, year, poster = title, None, None, None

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
        flash(f"Added '{saved_movie.name}' to favorites!", "success")
    else:
        flash("Database error: could not save the movie. Please try again.", "error")

    return redirect(url_for("user_movies", user_id=user_id))


# 6. Update a movie's title directly without calling OMDb
@app.route("/users/<int:user_id>/movies/<int:movie_id>/update", methods=["POST"])
def update_movie(user_id, movie_id):
    new_name = request.form.get("new_name", "").strip()
    if new_name:
        data_manager.update_movie(movie_id, new_name)
    return redirect(url_for("user_movies", user_id=user_id))


# 7. Delete a movie from a user's list
@app.route("/users/<int:user_id>/movies/<int:movie_id>/delete", methods=["POST"])
def delete_movie(user_id, movie_id):
    data_manager.delete_movie(movie_id)
    return redirect(url_for("user_movies", user_id=user_id))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5001)