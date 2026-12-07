# 🎬 MoviWebApp

A Flask and SQLAlchemy web application for managing user profiles and curated favorite movie lists. Movie metadata—including official titles, release years, directors, and poster artwork—is fetched automatically from the [OMDb API](https://www.omdbapi.com/), with all records keyed end-to-end using native UUIDs.

---

## ✨ Features

- **User Profile Management:** Register new users and browse each user's personal watchlist.
- **Full Movie CRUD:** Add, rename, and delete favorite movies through a decoupled `DataManager` data-access layer.
- **Automatic OMDb Enrichment:** Looks up director, release year, and poster URL when adding a title, with graceful fallback to the submitted title if OMDb is unreachable or returns no match.
- **Native UUID Primary & Foreign Keys:** Uses SQLAlchemy's `Uuid(as_uuid=True)` paired with Python's `uuid.uuid4` for portable, non-sequential IDs across models, `DataManager`, and Flask `<uuid:...>` routes.
- **Resilient Error Handling:** Catches `SQLAlchemyError` exceptions with automatic session rollbacks, provides Flask flash notifications for user feedback, and serves custom `404` and `500` error pages.
- **Responsive Cinema UI:** Styled with a dark-mode CSS grid layout (`static/style.css`), Font Awesome icons, poster fallbacks, and submit loading indicators.

---

## 📁 Project Structure

```text
MoviWebApp/
├── app.py                  # Flask routes, OMDb API lookup, flash messages, error handlers
├── data_manager.py         # DataManager class encapsulating SQLAlchemy CRUD & UUID validation
├── models.py               # SQLAlchemy User and Movie ORM models with Uuid(as_uuid=True)
├── test_data_manager.py    # Pytest unit test suite using an in-memory SQLite database
├── .env                    # Local environment variables (excluded from version control)
├── README.md               # Project documentation
├── static/
│   └── style.css           # Custom dark-theme CSS, grid layouts, and hover/loading states
└── templates/
    ├── base.html           # Shared layout, navbar, Font Awesome, and flash alerts
    ├── index.html          # Home page with user registration form and user cards
    ├── movies.html         # User movie grid with OMDb posters and edit/delete forms
    ├── 404.html            # Custom 404 Not Found page
    └── 500.html            # Custom 500 Internal Server Error page