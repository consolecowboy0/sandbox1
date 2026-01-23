import os
import subprocess
from flask import Flask, render_template, redirect, url_for, request, flash, jsonify, session
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_bcrypt import Bcrypt
from app.config import config
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'default_dev_key')
# Ensure we have a hash to check against.
# If not in env, we should probably warn, but for now we rely on it.
ADMIN_HASH = os.getenv('ADMIN_PASSWORD_HASH')

bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

class User(UserMixin):
    def __init__(self, id):
        self.id = id

@login_manager.user_loader
def load_user(user_id):
    if user_id == 'admin':
        return User('admin')
    return None

@app.route('/gemini')
def gemini():
    return render_template('gemini.html')

@app.route('/calorie-tracker')
def calorie_tracker():
    return render_template('calorie_tracker.html')

@app.route('/')
@login_required
def index():
    return render_template('portal.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        password = request.form.get('password')
        if password and ADMIN_HASH and bcrypt.check_password_hash(ADMIN_HASH, password):
            user = User('admin')
            login_user(user)
            return redirect(url_for('index'))
        else:
            flash('Invalid password', 'error')

    return render_template('login.html')

@app.route('/secure-storage')
@login_required
def dashboard():
    return render_template('dashboard.html', bucket_name=config.BUCKET_NAME)

@app.route('/api/run-autorate', methods=['POST'])
@login_required
def run_autorate():
    import sys
    script_path = os.path.join(os.path.dirname(__file__), 'autofix_rotation.py')
    if not os.path.exists(script_path):
            return jsonify({'success': False, 'error': 'Script not found'}), 404
    try:
        result = subprocess.run(
            [sys.executable, script_path], 
            capture_output=True, 
            text=True,
            check=False
        )
        if result.returncode == 0:
            return jsonify({'success': True, 'output': result.stdout})
        else:
            return jsonify({'success': False, 'error': result.stderr or result.stdout})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
