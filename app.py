from flask import Flask, render_template, request, redirect, jsonify, session
import sqlite3
from datetime import datetime

app = Flask(__name__)

app.secret_key = "smartparking123"

TOTAL_SLOTS = 20


def connect_db():

    conn = sqlite3.connect("parking.db")

    conn.row_factory = sqlite3.Row

    return conn


def initialize_db():

    conn = connect_db()

    cursor = conn.cursor()

    cursor.execute("""

    CREATE TABLE IF NOT EXISTS parking(

    id INTEGER PRIMARY KEY,

    status TEXT

    )

    """)

    cursor.execute("""

    CREATE TABLE IF NOT EXISTS logs(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    message TEXT,

    time TEXT

    )

    """)

    cursor.execute("""

    CREATE TABLE IF NOT EXISTS booking_confirmation(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    username TEXT,

    slot_id INTEGER,

    booking_date TEXT,

    booking_time TEXT,

    status TEXT

    )

    """)

    cursor.execute(

    "SELECT COUNT(*) FROM parking"

    )

    if cursor.fetchone()[0] == 0:

        for i in range(1, TOTAL_SLOTS+1):

            cursor.execute(

            "INSERT INTO parking(id,status) VALUES(?,?)",

            (i, "Available")

            )

    conn.commit()

    conn.close()


def add_log(message):

    conn = connect_db()

    conn.execute(

    "INSERT INTO logs(message,time) VALUES(?,?)",

    (

    message,

    datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    )

    )

    conn.commit()

    conn.close()


@app.route("/")
def login():

    return render_template("login.html")


@app.route("/authenticate", methods=["POST"])
def authenticate():

    username = request.form["username"]

    password = request.form["password"]

    if username == "admin" and password == "1234":

        session["username"] = username

        return redirect("/dashboard")

    return render_template(

    "login.html",

    error="Invalid username or password"

    )


@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")


@app.route("/dashboard")
def dashboard():

    if "username" not in session:

        return redirect("/")

    conn = connect_db()

    available = conn.execute(

    "SELECT COUNT(*) FROM parking WHERE status='Available'"

    ).fetchone()[0]

    occupied = TOTAL_SLOTS - available

    conn.close()

    return render_template(

    "dashboard.html",

    available=available,

    occupied=occupied,

    username=session["username"]

    )


@app.route("/booking")
def booking():

    if "username" not in session:

        return redirect("/")

    return render_template(

    "booking.html",

    username=session["username"]

    )


@app.route("/get_data")
def get_data():

    conn = connect_db()

    slots = conn.execute(

    "SELECT * FROM parking"

    ).fetchall()

    logs = conn.execute(

    "SELECT * FROM logs ORDER BY id DESC LIMIT 10"

    ).fetchall()

    conn.close()

    return jsonify({

    "slots":[dict(x) for x in slots],

    "logs":[dict(x) for x in logs]

    })


@app.route("/reserve/<int:slot_id>")
def reserve(slot_id):

    conn = connect_db()

    current = conn.execute(

    "SELECT status FROM parking WHERE id=?",

    (slot_id,)

    ).fetchone()

    if current["status"] == "Occupied":

        conn.close()

        return jsonify({"success":False})

    conn.execute(

    "UPDATE parking SET status='Occupied' WHERE id=?",

    (slot_id,)

    )

    conn.execute(

    """

    INSERT INTO booking_confirmation

    (username,slot_id,booking_date,booking_time,status)

    VALUES(?,?,?,?,?)

    """,

    (

    session["username"],

    slot_id,

    datetime.now().strftime("%d-%m-%Y"),

    datetime.now().strftime("%H:%M:%S"),

    "Confirmed"

    )

    )

    conn.commit()

    conn.close()

    add_log(

    f'{session["username"]} booked Slot {slot_id}'

    )

    return jsonify({"success":True})


@app.route("/release/<int:slot_id>")
def release(slot_id):

    conn = connect_db()

    conn.execute(

    "UPDATE parking SET status='Available' WHERE id=?",

    (slot_id,)

    )

    conn.commit()

    conn.close()

    add_log(

    f'{session["username"]} released Slot {slot_id}'

    )

    return jsonify({"success":True})


@app.route("/confirmation")
def confirmation():

    if "username" not in session:

        return redirect("/")

    conn = connect_db()

    bookings = conn.execute(

    """

    SELECT *

    FROM booking_confirmation

    ORDER BY id DESC

    """

    ).fetchall()

    conn.close()

    return render_template(

    "confirmation.html",

    bookings=bookings,

    username=session["username"]

    )


if __name__ == "__main__":

    initialize_db()

    app.run(debug=True)