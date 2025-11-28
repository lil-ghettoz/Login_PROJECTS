from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
import hashlib

# -----------------------
# Database Connection
# -----------------------
def database_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="demo_db"
    )

# -----------------------
# Flask App Setup
# -----------------------
app = Flask(__name__)
app.secret_key = " "   

# -----------------------
# Routes
# -----------------------

@app.route("/")
def home():
    return redirect(url_for("login"))

# ---- LOGIN ----
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if not username or not password:
            flash("Please fill in all fields.", "error")
            return redirect(url_for("login"))

        # Hash the password for comparison
        hashed_password = hashlib.sha256(password.encode()).hexdigest()

        conn = database_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", (username, hashed_password))
        user = cursor.fetchone()
        conn.close()

        if user:
           session["username"] = user["username"]
           return redirect(url_for("dashboard"))

        else:
            flash("Invalid username or password", "error")

    return render_template("login.html")

# ---- REGISTER ----
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")

        if not username or not email or not password:
            flash("All fields are required!", "error")
            return redirect(url_for("register"))

        # Hash password before saving
        hashed_password = hashlib.sha256(password.encode()).hexdigest()

        conn = database_connection()
        cursor = conn.cursor(dictionary=True)

        # Check if username exists
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        existing_user = cursor.fetchone()

        if existing_user:
            flash("Username already taken!", "error")
        else:
            cursor.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
                           (username, email, hashed_password))
            conn.commit()
            flash("Registration successful! Please login.", "success")
            conn.close()
            return redirect(url_for("login"))

        conn.close()

    return render_template("register.html")

# ---- DASHBOARD ----
@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect(url_for("login"))
    
    conn = database_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, username, email FROM users")
    users = cursor.fetchall()
    conn.close()

    return render_template("dashboard.html", users=users)

# ---- ADD USER ----
@app.route("/add_user", methods=["POST"])
def add_user():
    if "username" not in session:
        return redirect(url_for("login"))

    username = request.form.get("username")
    email = request.form.get("email")
    password = request.form.get("password")
    hashed_password = hashlib.sha256(password.encode()).hexdigest()

    conn = database_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)", 
                   (username, email, hashed_password))
    conn.commit()
    conn.close()
    return redirect(url_for("dashboard"))

# ---- EDIT USER ----
@app.route("/edit_user/<int:user_id>", methods=["GET", "POST"])
def edit_user(user_id):
    if "username" not in session:
        return redirect(url_for("login"))

    conn = database_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        if password:
            hashed_password = hashlib.sha256(password.encode()).hexdigest()
            cursor.execute("UPDATE users SET username=%s, email=%s, password=%s WHERE id=%s", 
                           (username, email, hashed_password, user_id))
        else:
            cursor.execute("UPDATE users SET username=%s, email=%s WHERE id=%s", 
                           (username, email, user_id))
        conn.commit()
        conn.close()
        return redirect(url_for("dashboard"))

    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    user = cursor.fetchone()
    conn.close()
    return render_template("edit_user.html", user=user)

# ---- DELETE USER ----
@app.route("/delete_user/<int:user_id>", methods=["POST"])
def delete_user(user_id):
    if "username" not in session:
        return redirect(url_for("login"))

    conn = database_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("dashboard"))


# ---- EDIT ITEM ----
@app.route("/edit/<int:item_id>", methods=["GET", "POST"])
def edit_item(item_id):
    if "username" not in session:
        return redirect(url_for("login"))

    conn = database_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form.get("name")
        description = request.form.get("description")
        cursor.execute("UPDATE items SET name=%s, description=%s WHERE id=%s", (name, description, item_id))
        conn.commit()
        conn.close()
        flash("Item updated successfully!", "success")
        return redirect(url_for("dashboard"))

    # Fetch item details for the form
    cursor.execute("SELECT * FROM items WHERE id=%s", (item_id,))
    item = cursor.fetchone()
    conn.close()

    if not item:
        flash("Item not found.", "error")
        return redirect(url_for("dashboard"))

    return render_template("edit_user.html", item=item)



# ---- LOGOUT ----
@app.route("/logout", methods=["POST"])
def logout():
    session.pop("username", None)
    return redirect(url_for("login"))



# -----------------------
# Run Flask
# -----------------------
if __name__ == "__main__":
    app.run(debug=True)
