# Expense Tracker

A lightweight personal expense tracker built with Flask. Log expenses, filter them by date range or category, view spending breakdowns in charts, and export results to CSV.

## Features

- **Add, edit, and delete expenses** — each with a description, amount, category, and date
- **Filter** by start/end date and category
- **Dashboard charts** (via Chart.js) showing spending by category and by day
- **CSV export** of the current filtered view
- **Flash messages** for validation errors and confirmations
- SQLite storage via SQLAlchemy — no external database required

## Tech stack

- [Flask](https://flask.palletsprojects.com/) — web framework
- [Flask-SQLAlchemy](https://flask-sqlalchemy.palletsprojects.com/) — ORM / SQLite storage
- [Tailwind CSS](https://tailwindcss.com/) (via CDN) — styling
- [Chart.js](https://www.chartjs.org/) (via CDN) — charts

## Getting started

### Prerequisites

- Python 3.10+

### Setup

```bash
# Clone the repo
git clone <repo-url>
cd expense-tracker

# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Run the app

```bash
flask run --port 4848
```

Or directly:

```bash
python app.py
```

The app will be available at [http://localhost:4848](http://localhost:4848). A SQLite database (`instance/expenses.db`) is created automatically on first run.

## Project structure

```
expense-tracker/
├── app.py              # Flask app, routes, and database model
├── templates/
│   ├── base.html        # Shared layout
│   ├── index.html       # Dashboard: list, filters, charts, add form
│   └── edit.html        # Edit-expense form
├── instance/
│   └── expenses.db      # SQLite database (created at runtime)
├── requirements.txt
└── .flaskenv            # FLASK_APP / FLASK_DEBUG config
```

## Routes

| Method | Route                | Description                                  |
|--------|-----------------------|-----------------------------------------------|
| GET    | `/`                   | Dashboard — list, filter, and chart expenses  |
| POST   | `/add`                | Add a new expense                             |
| GET    | `/edit/<id>`          | Edit-expense form                             |
| POST   | `/edit/<id>`          | Save changes to an expense                    |
| POST   | `/delete/<id>`        | Delete an expense                             |
| GET    | `/export.csv`         | Export the current filtered expenses as CSV   |

## Notes

- The app runs with `debug=True` by default (see `app.py`) — turn this off before deploying anywhere public.
- `SECRET_KEY` in `app.py` is a placeholder; replace it with a proper secret before any real deployment.
