from flask import Flask, request, redirect, session, render_template_string
import sqlite3
import bcrypt

app = Flask(__name__)
app.secret_key = "supersecretkey"  # change this in real apps

def init_db():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password BLOB
    )
    """)
    conn.commit()
    conn.close()

init_db()

register_page = """
<h2>Register</h2>
<form method="POST">
    Username: <input name="username"><br><br>
    Password: <input type="password" name="password"><br><br>
    <button type="submit">Register</button>
</form>
<a href="/login">Login</a>
<p>{{msg}}</p>
"""

login_page = """
<h2>Login</h2>
<form method="POST">
    Username: <input name="username"><br><br>
    Password: <input type="password" name="password"><br><br>
    <button type="submit">Login</button>
</form>
<a href="/register">Register</a>
<p>{{msg}}</p>
"""

dashboard_page = """
<h2>Welcome {{user}}</h2>
<a href="/logout">Logout</a>
"""


@app.route("/register", methods=["GET", "POST"])
def register():
    msg = ""
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if len(username) < 3 or len(password) < 5:
            msg = "Invalid input (username >=3, password >=5)"
        else:
            hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

            try:
                conn = sqlite3.connect("users.db")
                cursor = conn.cursor()
                cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed_pw))
                conn.commit()
                conn.close()
                msg = "Registered successfully!"
            except:
                msg = "Username already exists"

    return render_template_string(register_page, msg=msg)


@app.route("/login", methods=["GET", "POST"])
def login():
    msg = ""
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()
        cursor.execute("SELECT password FROM users WHERE username=?", (username,))
        result = cursor.fetchone()
        conn.close()

        if result and bcrypt.checkpw(password.encode('utf-8'), result[0]):
            session["user"] = username
            return redirect("/dashboard")
        else:
            msg = "Invalid credentials"

    return render_template_string(login_page, msg=msg)


@app.route("/dashboard")def dashboard():
    if "user" in session:
        return render_template_string(dashboard_page, user=session["user"])
    return redirect("/login")


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)