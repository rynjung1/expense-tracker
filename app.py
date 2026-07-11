from flask import Flask, render_template, request, url_for, make_response, flash, redirect, Response
from flask_sqlalchemy import SQLAlchemy
from datetime import date, datetime, date as dt_date
from sqlalchemy import func

app = Flask(__name__) # creates Flask app object 

# tells SQLAlchemy that database lives in expenses.db
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///expenses.db'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False # turns off unneeded feature 
app.config['SECRET_KEY'] = 'my-secret-key'

db = SQLAlchemy(app) # connects SQLAlchemy to Flask app


# creates a database table called Expense and each row represents 
# one expense 
class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)                  # creates int column as primary key
    description = db.Column(db.String(120), nullable=False)       # creates str column, stores text (up to 120 chars), can't be empty
    amount = db.Column(db.Float, nullable=False)                  # creates float column, stores decimal numbers
    category = db.Column(db.String(50), nullable=False)           # creates str column, stores text (up to 50 chars), can't be empty
    date = db.Column(db.Date, nullable=False, default=date.today) # stores a date only, default is today's date


with app.app_context():
    db.create_all() # scans all defined models and creates database tables

CATEGORIES = ['Food', 'Transport', 'Rent', 'Utilities', 'Health']

def parse_date_or_none(s: str):
    if not s:
        return None
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        return None

# connects URLs to Python code 
@app.route("/") # registers the function with Flask's routing system
def index(): # finds index.html and returns HTML to the browser 

    # 1. read values from query string
    start_str = (request.args.get("start") or "").strip()
    end_str = (request.args.get("end") or "").strip()
    selected_category = (request.args.get("category") or "").strip()

    # 2. parsing
    start_date = parse_date_or_none(start_str)
    end_date = parse_date_or_none(end_str)

    # checks both dates exist and start_date is earlier than end_date
    if start_date and end_date and end_date < start_date:
        flash("End date cannot be before start date", "error")
        start_date = end_date = None
        start_str = end_str = ""

    q = Expense.query # creates a base query object 

    if start_date:
        q = q.filter(Expense.date >= start_date) # keeps expenses on or after the start date
    
    if end_date:
        q = q.filter(Expense.date <= end_date) # keeps expenses on or before the end date 

    if selected_category:
        q = q.filter(Expense.category == selected_category)

    expenses = q.order_by(Expense.date.desc(), Expense.id.desc()).all() # orders by newest date first 
    total = round(sum(e.amount for e in expenses), 2) # sums the amount and rounds to 2 decimal places 


    # pie chart
    cat_q = db.session.query(Expense.category, func.sum(Expense.amount))

    if start_date:
        cat_q = cat_q.filter(Expense.date >= start_date)
    
    if end_date:
        cat_q = cat_q.filter(Expense.date <= end_date)

    if selected_category:
        cat_q = cat_q.filter(Expense.category == selected_category)

    cat_rows = cat_q.group_by(Expense.category).all()
    cat_labels = [c for c, _ in cat_rows]
    cat_values = [round(float(s or 0), 2) for _, s in cat_rows]


    # day chart
    day_q = db.session.query(Expense.date, func.sum(Expense.amount))

    if start_date:
        day_q = day_q.filter(Expense.date >= start_date)
    
    if end_date:
        day_q = day_q.filter(Expense.date <= end_date)

    if selected_category:
        day_q = day_q.filter(Expense.category == selected_category)

    day_rows = day_q.group_by(Expense.category).order_by(Expense.date).all()
    
    day_labels = [d.isoformat() for d, _ in day_rows]
    day_values = [round(float(s or 0), 2) for _, s in day_rows]

    
    return render_template("index.html", 
                           categories=CATEGORIES,
                           today=date.today().isoformat(),
                           expenses=expenses,
                           total=total,
                           start_str=start_str,
                           end_str=end_str,
                           selected_category=selected_category,
                           cat_labels=cat_labels,
                           cat_values=cat_values,
                           day_labels=day_labels,
                           day_values=day_values)

# when browser sends a POST request to /add, run function below
@app.route("/add", methods=['POST'])
def add():

    # gets value from HTML form or "" and removes leading/trailing whitespace
    description = (request.form.get("description") or "").strip() 
    amount_str = (request.form.get("amount") or "").strip()       
    category = (request.form.get("category") or "").strip()
    date_str = (request.form.get("date") or "").strip()

    if not description or not amount_str or not category: # if description, amount, or category is empty
        flash("Please fill description, amount, category", "error") # message is shown on next page load
        return redirect(url_for("index"))
    
    try:
        amount = float(amount_str) # amount(string) is converted to float 
        if amount <= 0:
            raise ValueError # manually reject by raising error
    except ValueError:
        flash("Amount must be a positive number", "error") # message is shown on next page load 
        return redirect(url_for("index")) # sends the user back, prevents resubmission, displays flash message 
    
    # converts a string like "2026-01-01" into a datetime object
    # if they left it blank (ValueError is raised), use today's date
    try: 
        d = datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else date.today()
    except ValueError:
        d = date.today()
    
    # prepares rows
    e = Expense(description=description, amount=amount, category=category, date=d)
    db.session.add(e) # marks e as pending insertion
    db.session.commit() # writes the row to expenses.db and assigns primary key (id)

    flash("Expense added", "success") # stores a message in the user's session
    return redirect(url_for("index")) # prevents duplicate submissions, refresh re-posting data



@app.route('/delete/<int:expense_id>', methods=['POST']) # converts expense_id to int and only accepts POST
def delete(expense_id):
    e = Expense.query.get_or_404(expense_id) # queries the database by primary key, automatically returns 404 Not Found if missing
    db.session.delete(e) # marks the row for deletion
    db.session.commit() # permanently removes the row from DB
    flash("Expense deleted", "success")
    return redirect(url_for("index"))



@app.route('/edit/<int:expense_id>', methods=['GET']) # converts expense_id to int and only accepts GET
def edit(expense_id):
    e = Expense.query.get_or_404(expense_id)

    return render_template("edit.html", expense=e, categories=CATEGORIES, today=dt_date.today().isoformat())



@app.route('/edit/<int:expense_id>', methods=['POST']) # converts expense_id to int and only accepts GET
def edit_post(expense_id):
    e = Expense.query.get_or_404(expense_id)

    description = (request.form.get("description") or "").strip()
    amount_str = (request.form.get("amount") or "").strip()
    category = (request.form.get("category") or "").strip()
    date_str = (request.form.get("date") or "").strip()

    if not description or not amount_str or not category:
        flash("Fill description, amount, or category", "error")
        return redirect(url_for("edit", expense_id=expense_id))
    
    try:
        amount = float(amount_str)
        if amount <= 0:
            raise ValueError
    except ValueError:
        flash("Amount must be a positive number", "error")
        return redirect(url_for("edit", expense_id=expense_id))
    
    try:
        d = datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else dt_date.today()
    except ValueError:
        d = dt_date.today()

    e.description = description
    e.amount = amount
    e.category = category
    e.date = d

    db.session.commit()
    flash("Expense updated", "success")
    return redirect(url_for("index"))

    return render_template("edit.html", expense=e, categories=CATEGORIES, today=dt_date.today().isoformat())



@app.route("/export.csv")
def export_csv():

    start_str = (request.args.get("start") or "").strip()
    end_str = (request.args.get("end") or "").strip()
    selected_category = (request.args.get("category") or "").strip()

    start_date = parse_date_or_none(start_str)
    end_date = parse_date_or_none(end_str)

    q = Expense.query # creates a base query object 

    if start_date:
        q = q.filter(Expense.date >= start_date) # keeps expenses on or after the start date
    
    if end_date:
        q = q.filter(Expense.date <= end_date) # keeps expenses on or before the end date 

    if selected_category:
        q = q.filter(Expense.category == selected_category)

    expenses = q.order_by(Expense.date, Expense.id).all()

    lines = ["date, description, category, amount"]

    for e in expenses:
        lines.append(f"{e.date.isoformat()}, {e.description}, {e.category}, {e.amount:.2f}")
    csv_data = "\n".join(lines)

    fname_start = start_str or "all"
    fname_end = end_str or "all"
    filename = f"expenses_{fname_start}_to_{fname_end}.csv"


    return Response (csv_data,
                     headers = {"Content-Type": "text/csv",
                                "Content-Disposition": f"attachment; filename={filename}"})


if __name__ == "__main__": 
    app.run(debug=True, port=4848)