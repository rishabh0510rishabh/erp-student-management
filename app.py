from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)

# --- Database Functions ---
DATABASE = 'college.db'

def get_db_connection():
    """Creates a database connection."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database using the schema.sql file."""
    with app.app_context():
        db = get_db_connection()
        with app.open_resource('database.sql', mode='r') as f:
            db.cursor().executescript(f.read())
        db.commit()


@app.cli.command('init-db')
def init_db_command():
    """Clear existing data and create new tables."""
    init_db()
    print('Initialized the database.')



@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Handles role-based login for students and faculty."""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']
        
        conn = get_db_connection()
        user = None

        if role == 'student':
            user = conn.execute('SELECT * FROM students WHERE email = ?', (email,)).fetchone()
        elif role == 'teacher':
            user = conn.execute('SELECT * FROM faculty WHERE email = ?', (email,)).fetchone()
        
        conn.close()

        if user and check_password_hash(user['password'], password):
            session.clear()
            session['user_id'] = user['student_id' if role == 'student' else 'faculty_id']
            session['name'] = user['name']
            session['role'] = role
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials or role. Please try again.', 'error')
            return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """Handles dynamic signup for students and faculty."""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        role = request.form['role']
        name = request.form['name']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])

        conn = get_db_connection()
        try:
            if role == 'student':
                roll_no = request.form['roll_no']
                if not roll_no:
                    flash('Roll Number is required for students.', 'error')
                    return redirect(url_for('signup'))
                conn.execute(
                    'INSERT INTO students (name, email, password, roll_no) VALUES (?, ?, ?, ?)',
                    (name, email, password, roll_no)
                )
            elif role == 'teacher':
                department = request.form['department']
                if not department:
                    flash('Department is required for teachers.', 'error')
                    return redirect(url_for('signup'))
                conn.execute(
                    'INSERT INTO faculty (name, email, password, department) VALUES (?, ?, ?, ?)',
                    (name, email, password, department)
                )
            conn.commit()
            flash('Account created successfully! You can now log in.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('An account with that email already exists.', 'error')
            return redirect(url_for('signup')) 
        finally:
            conn.close()

    return render_template('signup.html')

@app.route('/dashboard')
def dashboard():
    """Displays the main dashboard after login."""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_info = {
        'name': session.get('name'),
        'role': session.get('role')
    }
    return render_template('dashboard.html', user=user_info)

@app.route('/logout')
def logout():
    """Logs the user out."""
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('login'))

