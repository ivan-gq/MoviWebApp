import uuid
import pytest
from flask import Flask
from models import db, Movie
from data_manager import DataManager


@pytest.fixture
def data_manager():
    app = Flask(__name__)
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    db.init_app(app)

    with app.app_context():
        db.create_all()
        yield DataManager()
        db.session.remove()
        db.drop_all()


def test_create_and_get_users(data_manager):
    user1 = data_manager.create_user("Alice")
    user2 = data_manager.create_user("  Bob  ")

    assert user1 is not None
    assert isinstance(user1.id, uuid.UUID)
    assert user1.name == "Alice"
    assert user2.name == "Bob"

    users = data_manager.get_users()
    assert len(users) == 2
    assert [u.name for u in users] == ["Alice", "Bob"]


@pytest.mark.parametrize("bad_name", ["", "   ", None, 123, ["Alice"]])
def test_create_user_invalid_inputs(data_manager, bad_name):
    assert data_manager.create_user(bad_name) is None
    assert data_manager.get_users() == []


def test_add_and_get_movies(data_manager):
    alice = data_manager.create_user("Alice")
    bob = data_manager.create_user("Bob")

    m1 = Movie(name="Inception", director="Christopher Nolan", year=2010, user_id=alice.id)
    m2 = Movie(name="Parasite", user_id=alice.id)
    m3 = Movie(name="The Dark Knight", user_id=bob.id)

    saved_m1 = data_manager.add_movie(m1)
    data_manager.add_movie(m2)
    data_manager.add_movie(m3)

    assert isinstance(saved_m1.id, uuid.UUID)
    assert [m.name for m in data_manager.get_movies(alice.id)] == ["Inception", "Parasite"]
    assert [m.name for m in data_manager.get_movies(str(bob.id))] == ["The Dark Knight"]


@pytest.mark.parametrize("bad_movie", [None, "Inception", {"name": "Inception"}, 42])
def test_add_movie_wrong_type(data_manager, bad_movie):
    assert data_manager.add_movie(bad_movie) is None


def test_add_movie_db_constraint_rollback(data_manager):
    alice = data_manager.create_user("Alice")

    invalid_movie = Movie(name=None, user_id=alice.id)
    assert data_manager.add_movie(invalid_movie) is None

    valid_movie = Movie(name="Interstellar", user_id=alice.id)
    saved = data_manager.add_movie(valid_movie)
    assert saved is not None
    assert len(data_manager.get_movies(alice.id)) == 1


@pytest.mark.parametrize("bad_user_id", [uuid.uuid4(), "not-a-uuid", "123", None, -1])
def test_get_movies_missing_or_invalid_user(data_manager, bad_user_id):
    assert data_manager.get_movies(bad_user_id) == []


def test_update_movie(data_manager):
    alice = data_manager.create_user("Alice")
    movie = data_manager.add_movie(Movie(name="Inceptoin", user_id=alice.id))

    updated = data_manager.update_movie(movie.id, "  Inception  ")

    assert updated is not None
    assert updated.name == "Inception"


@pytest.mark.parametrize("bad_id", [uuid.uuid4(), "not-a-uuid", None, 123])
def test_update_movie_invalid_id(data_manager, bad_id):
    assert data_manager.update_movie(bad_id, "Valid Title") is None


@pytest.mark.parametrize("bad_name", ["", "   ", None, 12345])
def test_update_movie_invalid_name(data_manager, bad_name):
    alice = data_manager.create_user("Alice")
    movie = data_manager.add_movie(Movie(name="Original Title", user_id=alice.id))

    assert data_manager.update_movie(movie.id, bad_name) is None
    assert data_manager.get_movies(alice.id)[0].name == "Original Title"


def test_delete_movie(data_manager):
    alice = data_manager.create_user("Alice")
    movie = data_manager.add_movie(Movie(name="Pulp Fiction", user_id=alice.id))

    assert data_manager.delete_movie(movie.id) is True
    assert data_manager.get_movies(alice.id) == []


@pytest.mark.parametrize("bad_movie_id", [uuid.uuid4(), "not-a-uuid", None, 123])
def test_delete_movie_invalid_inputs(data_manager, bad_movie_id):
    alice = data_manager.create_user("Alice")
    data_manager.add_movie(Movie(name="Spirited Away", user_id=alice.id))

    assert data_manager.delete_movie(bad_movie_id) is False
    assert len(data_manager.get_movies(alice.id)) == 1