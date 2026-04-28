from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    db = get_db()
    db.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY, title TEXT, user_id INTEGER)")
    db.commit()

create_tables()

@app.route('/')
def home():
    if 'user_id' not in session:
        return redirect('/login')
    db = get_db()
    tasks = db.execute("SELECT * FROM tasks WHERE user_id=?", (session['user_id'],)).fetchall()
    return render_template("index.html", tasks=tasks)

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']
        db = get_db()
        db.execute("INSERT INTO users (username,password) VALUES (?,?)",(u,p))
        db.commit()
        return redirect('/login')
    return render_template("register.html")

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username=? AND password=?", (u,p)).fetchone()
        if user:
            session['user_id'] = user['id']
            return redirect('/')
    return render_template("login.html")

@app.route('/add', methods=['POST'])
def add():
    title = request.form['title']
    db = get_db()
    db.execute("INSERT INTO tasks (title,user_id) VALUES (?,?)",(title,session['user_id']))
    db.commit()
    return redirect('/')

@app.route('/delete/<int:id>')
def delete(id):
    db = get_db()
    db.execute("DELETE FROM tasks WHERE id=?", (id,))
    db.commit()
    return redirect('/')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

if __name__ == "__main__":
    app.run(debug=True)
