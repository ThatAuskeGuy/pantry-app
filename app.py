from flask import Flask, render_template, request, redirect, url_for, flash

import sqlite3
import os

DATABASE = "pantry.db"


app = Flask(__name__)
app.secret_key = "dev-secret-key"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                quantity TEXT,
                unit TEXT
            )
        """)

@app.route("/")
def index():
    return "Pantry app is alive!"

@app.route("/pantry", methods=["GET", "POST"])
def pantry():
    if request.method == "POST":
        # read the form fields using request.form
        name = request.form["name"].strip()
        quantity = request.form["quantity"].strip()
        unit = request.form["unit"].strip()

        errors = []
        if not name:
            errors.append("Item name is required.")
        if not quantity:
            errors.append("Quantity is required.")
        elif int(quantity) < 0:
            errors.append("Quantity must be a non-negative number.")
        
        if errors:
            for error in errors:
                flash(error, "error")
            return redirect(url_for("pantry"))
        
        with get_db() as conn:
            conn.execute(
                "INSERT INTO items (name, quantity, unit) VALUES (?, ?, ?)",
                (name, quantity, unit)
            )
        flash("Item added!", "success")
        return redirect(url_for("pantry")) # redirect to avoid duplicate submissions
    
    q = request.args.get("q", "").strip()
    with get_db() as conn:
        if q:
            items = conn.execute(
                "SELECT * FROM items WHERE name LIKE ?",
                (f"%{q}%",)
            ).fetchall()
        else:
            items = conn.execute("SELECT * FROM items").fetchall()
    return render_template("index.html", name="Auske", items=items, q=q)

@app.route("/pantry/delete/<int:item_id>", methods=["POST"])
def delete_item(item_id):
    with get_db() as conn:
        conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
    flash("Item deleted!", "success")
    return redirect(url_for("pantry"))

@app.route("/pantry/edit/<int:item_id>", methods=["GET", "POST"])
def edit_item(item_id):
    if request.method == "POST":
        name = request.form["name"]
        quantity = request.form["quantity"]
        unit = request.form["unit"]
        with get_db() as conn:
            conn.execute(
                "UPDATE items SET name = ?, quantity = ?, unit = ? WHERE id = ?",
                (name, quantity, unit, item_id)
            )
        flash("Item updated!", "success")
        return redirect(url_for("pantry"))
    
    with get_db() as conn:
        item = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    return render_template("edit.html", item=item)


init_db()  # Initialize the database when the app starts
if __name__ == "__main__":
    app.run(debug=True)