
from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

# Flask secret key
app.secret_key = "change-this-to-a-long-random-secret-key"


# MySQL Database Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'JANANI@123',
    'database': 'login_system'
}


# Database Connection
def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


# Home Page - Redirect to Login
@app.route('/')
def home():
    return redirect(url_for('login'))


# User Registration
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name'].strip()
        email = request.form['email'].strip()
        password = request.form['password']

        if not name or not email or not password:
            flash('All fields are required!')
            return redirect(url_for('register'))

        hashed_password = generate_password_hash(password)

        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
                (name, email, hashed_password)
            )

            connection.commit()

            flash('Registration successful! Please login.')
            return redirect(url_for('login'))

        except mysql.connector.IntegrityError:
            flash('Email already registered!')

        finally:
            cursor.close()
            connection.close()

    return render_template('register.html')


# User Login
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email'].strip()
        password = request.form['password']

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM users WHERE email = %s",
            (email,)
        )

        user = cursor.fetchone()

        cursor.close()
        connection.close()

        if user and check_password_hash(user['password'], password):

            session.clear()
            session['user_id'] = user['id']
            session['user_name'] = user['name']

            return redirect(url_for('dashboard'))

        else:
            flash('Invalid email or password!')

    return render_template('login.html')


# Dashboard
@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        flash('Please login first!')
        return redirect(url_for('login'))

    return render_template(
        'dashboard.html',
        name=session['user_name']
    )


# User Logout
@app.route('/logout')
def logout():

    session.clear()

    flash('You have been logged out successfully!')

    return redirect(url_for('login'))


# Run Flask Application
if __name__ == '__main__':
    app.run(debug=True)
