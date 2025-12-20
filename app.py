from flask import Flask, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE,
            password TEXT
        )
    """)
    conn.commit()
    conn.close()

@app.route("/")
def home():
    if "user" in session:
        return f"""
        <h1>Welcome {session['user']}</h1>
        <a href="/logout">Logout</a>
        """
    return """
    <h1>Contact Share App</h1>
    <a href="/login">Login</a><br>
    <a href="/register">Register</a>
    """

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users (email, password) VALUES (?, ?)", (email, password))
            conn.commit()
            conn.close()
            return redirect("/login")
        except:
            conn.close()
            return "User already exists"

    return """
    <h2>Register</h2>
    <form method="post">
        <input name="email" placeholder="Email"><br>
        <input name="password" placeholder="Password"><br>
        <button>Register</button>
    </form>
    """

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE email=? AND password=?", (email, password))
        user = c.fetchone()
        conn.close()

        if user:
            session["user"] = email
            return redirect("/")
        return "Invalid login"

    return """
    <h2>Login</h2>
    <form method="post">
        <input name="email"><br>
        <input name="password"><br>
        <button>Login</button>
    </form>
    """

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

init_db()

if __name__ == "__main__":
    app.run()
