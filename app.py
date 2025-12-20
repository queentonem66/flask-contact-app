from flask import Flask, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"   # simple secret

# ---------- DATABASE ----------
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

# ---------- ROUTES ----------
@app.route("/")
def home():
    if "user" in session:
        return f"""
        <h1>Welcome {session['user']}</h1>
        <a href='/logout'>Logout</a>
        """
    return """
    <h1>Contact Share App</h1>
    <a href='/login'>Login</a>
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
            return redirect(url_for("home"))
        else:
            return "Invalid login"

    return """
    <h2>Login</h2>
    <form method="post">
        <input name="email" placeholder="Email"><br>
        <input name="password" placeholder="Password"><br>
        <button type="submit">Login</button>
    </form>
    <p>Test user: test@test.com / 1234</p>
    """

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

# ---------- START ----------
init_db()

# create test user once
conn = get_db()
c = conn.cursor()
try:
    c.execute("INSERT INTO users (email, password) VALUES (?, ?)", ("test@test.com", "1234"))
    conn.commit()
except:
    pass
conn.close()

if __name__ == "__main__":
    app.run()
