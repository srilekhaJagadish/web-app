import os
import psycopg2
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-key-123')

# Config for RDS and EFS
EFS_PATH = '/mnt/efs/uploads'
DB_CONFIG = {
    'host': os.environ.get('DB_HOST'),
    'database': os.environ.get('DB_NAME'),
    'user': os.environ.get('DB_USER'),
    'password': os.environ.get('DB_PASS')
}

def get_db():
    return psycopg2.connect(**DB_CONFIG)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email, pwd = request.form['email'], request.form['password']
        conn = get_db()
        cur = conn.cursor()
        # We select the plain password column directly
        cur.execute("SELECT password FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
        cur.close()
        conn.close()

        # Direct string comparison instead of check_password_hash
        if user and user[0] == pwd:
            session['user'] = email
            return redirect(url_for('upload'))

        flash("Invalid login.")
    return render_template('login.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if 'user' not in session: return redirect(url_for('login'))

    if request.method == 'POST':
        file = request.files.get('file')
        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(EFS_PATH, filename))
            flash(f"Uploaded {filename} to EFS!")

    return render_template('upload.html')

if __name__ == '__main__':
    if not os.path.exists(EFS_PATH): os.makedirs(EFS_PATH)
    app.run(host='0.0.0.0', port=5000)

