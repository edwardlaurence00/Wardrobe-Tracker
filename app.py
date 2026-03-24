import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from functools import wraps
from werkzeug.security import check_password_hash, generate_password_hash


# Configure application
app = Flask(__name__)


# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)


# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///wardrobe.db")


DEFAULT_LOCATION = "self"


def login_required(f):
    """
    Decorate routes to require login.

    https://flask.palletsprojects.com/en/latest/patterns/viewdecorators/
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)

    return decorated_function


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/", methods=["GET","POST"])
@login_required
def index():
    # Update clothing locations
    if request.method == "POST":
        # Get all locations for the current useruser_id
        user_locations = db.execute(
            "SELECT id FROM locations WHERE user_id = ?",
            session["user_id"]
        )
        valid_location_ids = {str(loc['id']) for loc in user_locations}

        # Loop through all form fields
        for key, value in request.form.items():
            if key.startswith("location_") and value in valid_location_ids:
                clothing_id = key.split("_")[1]  # get clothing id
                db.execute(
                    "UPDATE clothes SET location_id = ? WHERE id = ? AND user_id = ?",
                    value,
                    clothing_id,
                    session["user_id"]
                )

        return redirect("/")

    # Display clothing locations
    else:
        user_locations = db.execute(
            "SELECT * FROM locations WHERE user_id = ?",
            session["user_id"]
        )

        user_clothes = db.execute(
                    """
                    SELECT clothes.id, clothes.name, clothes.description, location_id, locations.name AS location_name
                    FROM clothes
                    JOIN locations ON clothes.location_id = locations.id
                    WHERE clothes.user_id = ?
                    ORDER BY location_id, clothes.name
                    """,
            session["user_id"]
        )
        print(user_clothes)
        return render_template("home.html", locations=user_locations, clothes=user_clothes)


@app.route("/clothes", methods=["GET", "POST"])
@login_required
def clothes():
    # Add new clothes
    if request.method == "POST":
        name = request.form.get("name")
        description = request.form.get("description")
        location_id = request.form.get("location_id")

        # Missing Required Fields
        if not name or not location_id:
            flash("Missing Required Fields.")
            return redirect("/clothes")

        # Make sure name is unique
        rows = db.execute(
            "SELECT id FROM clothes WHERE user_id = ? AND name = ?",
            session["user_id"],
            name
        )
        if len(rows) != 0:
            flash("Item already exists.")
            return redirect("/clothes")

        # Ensure location belongs to user
        location = db.execute(
            "SELECT id FROM locations where id = ? AND user_id = ?",
            location_id,
            session["user_id"]
        )
        if not location:
            flash("Invalid location selected.")
            return redirect("/clothes")

        # Insert new location
        new_clothes = db.execute(
            "INSERT INTO clothes (user_id, location_id, name, description) VALUES (?, ?, ?, ?)",
            session["user_id"],
            location_id,
            name,
            description
        )

        return redirect("/clothes")

    # Display user clothes
    else:
        user_locations = db.execute(
            "SELECT * FROM locations WHERE user_id = ?",
            session["user_id"]
        )

        user_clothes = db.execute(
                    """
                    SELECT clothes.id, clothes.name, clothes.description, locations.name AS location_name
                    FROM clothes
                    JOIN locations ON clothes.location_id = locations.id
                    WHERE clothes.user_id = ?
                    ORDER BY locations.name, clothes.name
                    """,
            session["user_id"]
        )
        return render_template("clothes.html", locations=user_locations, clothes=user_clothes)


@app.route("/delete_clothes", methods=["POST"])
@login_required
def delete_clothes():
    item_id = request.form.get("item_id")
    item = db.execute(
        "SELECT name FROM clothes WHERE id = ? AND user_id = ?",
        item_id,
        session["user_id"]
    )

    # Ensure location id is present
    if not item_id:
        flash("Invalid item.")
        return redirect("/clothes")
    # Ensure ownership of item
    elif not item:
        flash("Deleting of location is not allowed.")
        return redirect("/clothes")

    item_name = item[0]['name']

    # Delete item
    db.execute(
        "DELETE FROM clothes WHERE id = ? AND user_id = ?",
        item_id,
        session["user_id"]
    )

    return redirect("/clothes")


@app.route("/locations", methods=["GET", "POST"])
@login_required
def locations():
    # Add new location
    if request.method == "POST":

        name = request.form.get("name")

        # Make sure name is valid
        if not name:
            flash("Invalid name.")
            return redirect("/locations.")

        # Make sure name is unique
        rows = db.execute(
            "SELECT id FROM locations WHERE user_id = ? AND name = ?",
            session["user_id"],
            name
        )
        if len(rows) != 0:
            flash("Location already exists.")
            return redirect("/locations")

        # Insert new location
        new_location = db.execute(
            "INSERT INTO locations (user_id, name) VALUES (?, ?)",
            session["user_id"],
            name
        )

        return redirect("/locations")

    # Display user locations
    else:
        user_locations = db.execute(
            "SELECT * FROM locations WHERE user_id = ?",
            session["user_id"]
        )
        return render_template("locations.html", locations=user_locations)


@app.route("/delete_location", methods=["POST"])
@login_required
def delete_location():
    location_id = request.form.get("location_id")
    location = db.execute(
        "SELECT name FROM locations WHERE id = ? AND user_id = ?",
        location_id,
        session["user_id"]
    )

    # Ensure location id is present
    if not location_id:
        flash("Missing fields.")
        return redirect("/locations")
    # Ensure ownership of location
    elif not location:
        flash("Deleting of location is not allowed.")
        return redirect("/locations")
    # Prevent deleting of default location
    elif location[0]['name'] == DEFAULT_LOCATION:
        flash(f"Deleting \"{DEFAULT_LOCATION}\" is not allowed.")
        return redirect("/locations")

    # Get DEFAULT_LOCATION id of user
    default_location_id = db.execute(
        "SELECT id FROM locations WHERE user_id = ? AND name = ?",
        session["user_id"],
        DEFAULT_LOCATION
    )[0]['id']

    # Move clothes from the location to be deleted to the default location
    db.execute(
        "UPDATE clothes SET location_id = ? WHERE location_id = ? AND user_id = ?",
        default_location_id,
        location_id,
        session["user_id"]
    )

    # Delete location
    db.execute(
        "DELETE FROM locations WHERE id = ? AND user_id = ?",
        location_id,
        session["user_id"]
    )

    return redirect("/locations")



@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    flashed_messages = session.get("_flashes", [])
    session.clear()
    if flashed_messages:
        session["_flashes"] = flashed_messages

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            flash("Must provide username.")
            return redirect("/login")

        # Ensure password was submitted
        elif not request.form.get("password"):
            flash("Must provide password.")
            return redirect("/login")

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            flash("Invalid username and/or password.")
            return redirect("/login")

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")
        # Ensure username was submitted
        if not username:
            flash("Must provide username.")
            return redirect("/register")

        # Ensure password was submitted
        elif not password:
            flash("Must provide password.")
            return redirect("/register")

        # Ensure confirm password was submitted
        elif not request.form.get("confirm-password"):
            flash("Must provide confirm password.")
            return redirect("/register")

        # Ensure password and confirm password match
        elif request.form.get("password") != request.form.get("confirm-password"):
            flash("Password and confirm password does not match.")
            return redirect("/register")

        # Ensure username is unique
        rows = db.execute(
            "SELECT id FROM users WHERE username = ?",
            username
        )
        if len(rows) != 0:
            flash("Username already taken.")
            return redirect("/register")

        # Insert into database
        user_id = db.execute(
            "INSERT INTO users (username, hash) VALUES (?, ?)",
            username,
            generate_password_hash(password)
        )
        db.execute(
            "INSERT INTO locations (user_id, name) VALUES (?, ?)",
            user_id,
            DEFAULT_LOCATION
        )

        return render_template("login.html")

    else:
        return render_template("register.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/login")
