from flask import Flask, render_template, request, redirect, session
import psycopg

app = Flask(__name__)
app.secret_key = "secret123"

# ПОДСТАВЬ свой пароль от postgres и имя базы
DB = "dbname=users_db user=postgres password=141011 host=localhost port=5432"


def db():
    return psycopg.connect(DB)


# Таблица создаётся один раз при запуске: login UNIQUE — база сама не даст дубликат
with db() as conn:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            login TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            name TEXT NOT NULL
        )
    """)


@app.route("/")
def index():
    return redirect("/login")


@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""

    if request.method == "POST":
        login = request.form["login"]
        password = request.form["password"]

        with db() as conn:
            # Параметры идут отдельно (%s), а не склейкой строк — защита от SQL-инъекций
            row = conn.execute(
                "SELECT name FROM users WHERE login=%s AND password=%s",
                (login, password)
            ).fetchone()

        if row:
            session["name"] = row[0]
            return redirect("/home")
        else:
            error = "Неверный логин или пароль!"

    return render_template("login.html", error=error)


@app.route("/register", methods=["GET", "POST"])
def register():
    error = ""

    if request.method == "POST":
        name = request.form["name"]
        login = request.form["login"]
        password = request.form["password"]

        with db() as conn:
            row = conn.execute("SELECT id FROM users WHERE login=%s", (login,)).fetchone()

            if row:
                error = "Этот логин уже занят!"
            elif len(password) < 4:
                error = "Пароль минимум 4 символа!"
            else:
                conn.execute(
                    "INSERT INTO users (login, password, name) VALUES (%s, %s, %s)",
                    (login, password, name)
                )
                return redirect("/login")

    return render_template("register.html", error=error)


@app.route("/home")
def home():
    if "name" not in session:
        return redirect("/login")
    return render_template("home.html", name=session["name"])


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)