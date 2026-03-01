import os
import psycopg2
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'airbus-adlu-key-99')

# Config for Aircraft ADLU (EFS Mount)
ADLU_PATH = '/mnt/efs/uploads'
DB_CONFIG = {
    'host': os.environ.get('DB_HOST'),
    'database': os.environ.get('DB_NAME'),
    'user': os.environ.get('DB_USER'),
    'password': os.environ.get('DB_PASS')
}

def get_db():
    return psycopg2.connect(**DB_CONFIG)

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        pwd = request.form['password']
        
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT password FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user and user[0] == pwd:
            session['user'] = email
            return redirect(url_for('upload'))
        
        flash("Access Denied: Invalid ADLU Credentials.")
    return render_template('login.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if 'user' not in session: 
        return redirect(url_for('login'))

    if request.method == 'POST':
        file = request.files.get('file')
        if file:
            filename = secure_filename(file.filename)
            if not os.path.exists(ADLU_PATH):
                os.makedirs(ADLU_PATH)
            
            file.save(os.path.join(ADLU_PATH, filename))
            
            # ADLU Audit Timestamp
            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            flash(f"Uploaded {filename} to aircraft ADLU at {ts}!")

    return render_template('upload.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
