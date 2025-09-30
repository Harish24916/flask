from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = "replace_this_with_a_random_secret"

# MySQL configuration - change to match your MySQL server
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "nanuthu",   # <-- change this
    "database": "student_db"  # <-- DB name used in schema.sql
}

def get_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print("Error connecting to MySQL:", e)
        return None

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        roll = request.form.get("roll", "").strip()
        place = request.form.get("place", "").strip()

        # basic validation
        if not name or not roll or not place:
            flash("All fields are required.", "error")
            return redirect(url_for("index"))

        conn = get_connection()
        if conn is None:
            flash("Database connection failed.", "error")
            return redirect(url_for("index"))

        try:
            cursor = conn.cursor()
            insert_sql = "INSERT INTO students (name, roll_number, place) VALUES (%s, %s, %s)"
            cursor.execute(insert_sql, (name, roll, place))
            conn.commit()
            flash("Record added successfully.", "success")
        except Error as e:
            print("Error inserting:", e)
            flash("Failed to add record.", "error")
        finally:
            cursor.close()
            conn.close()
        return redirect(url_for("index"))

    # GET: fetch all students
    conn = get_connection()
    students = []
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT id, name, roll_number, place, created_at FROM students ORDER BY id DESC")
            students = cursor.fetchall()
        except Error as e:
            print("Error fetching records:", e)
            flash("Failed to fetch records.", "error")
        finally:
            cursor.close()
            conn.close()
    else:
        flash("Database connection failed.", "error")

    return render_template("index.html", students=students)

@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM students WHERE id = %s", (student_id,))
            conn.commit()
            flash("Record deleted.", "success")
        except Error as e:
            print("Error deleting:", e)
            flash("Failed to delete record.", "error")
        finally:
            cursor.close()
            conn.close()
    else:
        flash("Database connection failed.", "error")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
