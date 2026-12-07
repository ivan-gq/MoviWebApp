import logging
import uuid
from sqlalchemy.exc import SQLAlchemyError
from models import db, User, Movie

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataManager:
    @staticmethod
    def _to_uuid(value) -> uuid.UUID | None:
        if isinstance(value, uuid.UUID):
            return value
        if isinstance(value, str):
            try:
                return uuid.UUID(value)
            except ValueError:
                return None
        return None

    def create_user(self, name):
        if not isinstance(name, str) or not name.strip():
            logger.warning("Invalid user name provided: %r", name)
            return None

        new_user = User(name=name.strip())
        try:
            db.session.add(new_user)
            db.session.commit()
            return new_user
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error("Database error creating user '%s': %s", name, e)
            return None

    def get_users(self):
        try:
            return User.query.all()
        except SQLAlchemyError as e:
            logger.error("Database error fetching users: %s", e)
            return []

    def get_movies(self, user_id):
        parsed_user_id = self._to_uuid(user_id)
        if not parsed_user_id:
            logger.warning("Invalid UUID for user_id: %r", user_id)
            return []

        try:
            return Movie.query.filter_by(user_id=parsed_user_id).all()
        except SQLAlchemyError as e:
            logger.error("Database error fetching movies for user %s: %s", parsed_user_id, e)
            return []

    def add_movie(self, movie):
        if not isinstance(movie, Movie):
            logger.warning("Expected Movie instance, got %s", type(movie).__name__)
            return None

        try:
            db.session.add(movie)
            db.session.commit()
            return movie
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error("Database error adding movie '%s': %s", movie.name, e)
            return None

    def update_movie(self, movie_id, new_name):
        parsed_movie_id = self._to_uuid(movie_id)
        if not parsed_movie_id or not isinstance(new_name, str) or not new_name.strip():
            logger.warning("Invalid arguments to update_movie: id=%r, new_name=%r", movie_id, new_name)
            return None

        try:
            movie = db.session.get(Movie, parsed_movie_id)
            if not movie:
                return None
            movie.name = new_name.strip()
            db.session.commit()
            return movie
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error("Database error updating movie %s: %s", parsed_movie_id, e)
            return None

    def delete_movie(self, movie_id):
        parsed_movie_id = self._to_uuid(movie_id)
        if not parsed_movie_id:
            logger.warning("Invalid UUID for movie_id: %r", movie_id)
            return False

        try:
            movie = db.session.get(Movie, parsed_movie_id)
            if not movie:
                return False
            db.session.delete(movie)
            db.session.commit()
            return True
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error("Database error deleting movie %s: %s", parsed_movie_id, e)
            return False