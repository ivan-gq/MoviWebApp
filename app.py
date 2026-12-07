@app.route("/users/<uuid:user_id>/movies", methods=["GET"])
def user_movies(user_id):
    user = db.session.get(User, user_id)
    if not user:
        abort(404)

    movies = data_manager.get_movies(user_id)
    return render_template("movies.html", user=user, movies=movies)


@app.route("/users/<uuid:user_id>/movies", methods=["POST"])
def add_movie(user_id):
    # ... existing OMDb fetch logic unchanged ...
    new_movie = Movie(
        name=movie_name,
        director=director,
        year=year,
        poster=poster,
        user_id=user_id,
    )
    # ... existing save + flash logic unchanged ...


@app.route("/users/<uuid:user_id>/movies/<uuid:movie_id>/update", methods=["POST"])
def update_movie(user_id, movie_id):
    new_name = request.form.get("new_name", "").strip()
    if new_name:
        data_manager.update_movie(movie_id, new_name)
    return redirect(url_for("user_movies", user_id=user_id))


@app.route("/users/<uuid:user_id>/movies/<uuid:movie_id>/delete", methods=["POST"])
def delete_movie(user_id, movie_id):
    data_manager.delete_movie(movie_id)
    return redirect(url_for("user_movies", user_id=user_id))