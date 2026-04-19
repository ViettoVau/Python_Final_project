import os
import sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'supersecretkey123'

DATABASE = os.path.join(app.instance_path, 'feedback.db')

def get_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with app.app_context():
        db = get_db()
        db.execute('''
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                rating INTEGER NOT NULL,
                comment TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        db.execute('''
            CREATE TABLE IF NOT EXISTS admin (
                id INTEGER PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            )
        ''')
        cur = db.execute("SELECT COUNT(*) FROM admin")
        if cur.fetchone()[0] == 0:
            db.execute(
                "INSERT INTO admin (username, password_hash) VALUES (?, ?)",
                ('admin', generate_password_hash('admin123'))
            )
        db.commit()
        db.close()

@app.before_request
def setup():
    if not os.path.exists(DATABASE):
        os.makedirs(app.instance_path, exist_ok=True)
        init_db()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_logged_in' not in session:
            flash('Пожалуйста, войдите для доступа к админ-панели.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/submit', methods=['POST'])
def submit():
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    rating_str = request.form.get('rating', '').strip()
    comment = request.form.get('comment', '').strip()

    errors = []
    if not name or len(name) < 2:
        errors.append('Имя должно содержать не менее 2 символов.')
    if not email or '@' not in email or '.' not in email:
        errors.append('Введите корректный email.')
    if not rating_str:
        errors.append('Оценка обязательна.')
    else:
        try:
            rating = int(rating_str)
            if rating < 1 or rating > 10:
                errors.append('Оценка должна быть от 1 до 10.')
        except ValueError:
            errors.append('Оценка должна быть числом.')

    if errors:
        for err in errors:
            flash(err, 'danger')
        return redirect(url_for('index', _anchor='contact'))

    db = get_db()
    db.execute(
        "INSERT INTO feedback (name, email, rating, comment) VALUES (?, ?, ?, ?)",
        (name, email, rating, comment)
    )
    db.commit()
    db.close()

    flash('Спасибо за вашу заявку! Мы свяжемся с вами в ближайшее время.', 'success')
    return redirect(url_for('index'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        db = get_db()
        user = db.execute("SELECT * FROM admin WHERE username = ?", (username,)).fetchone()
        db.close()
        if user and check_password_hash(user['password_hash'], password):
            session['admin_logged_in'] = True
            session['admin_username'] = username
            flash('Вы успешно вошли.', 'success')
            return redirect(url_for('admin'))
        else:
            flash('Неверное имя пользователя или пароль.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Вы вышли из системы.', 'info')
    return redirect(url_for('index'))

@app.route('/admin')
@login_required
def admin():
    db = get_db()
    feedbacks = db.execute("SELECT * FROM feedback ORDER BY created_at DESC").fetchall()
    stats = db.execute("SELECT COUNT(*) as total, AVG(rating) as avg_rating FROM feedback").fetchone()
    db.close()
    total = stats['total'] if stats else 0
    avg = round(stats['avg_rating'], 2) if stats['avg_rating'] else 0
    return render_template('admin.html', feedbacks=feedbacks, total=total, avg=avg)

@app.route('/delete/<int:feedback_id>', methods=['POST'])
@login_required
def delete_feedback(feedback_id):
    db = get_db()
    db.execute("DELETE FROM feedback WHERE id = ?", (feedback_id,))
    db.commit()
    db.close()
    flash('Заявка удалена.', 'success')
    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(debug=True)