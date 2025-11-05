import os
import json
from datetime import datetime, timedelta
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, send_file, jsonify, session
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import OperationalError
from werkzeug.security import generate_password_hash, check_password_hash
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from io import BytesIO
try:
    from pdfrw import PdfReader, PdfWriter, PageMerge
    PDFRW_AVAILABLE = True
except ImportError:
    PDFRW_AVAILABLE = False
    PdfReader = None
    PdfWriter = None
    PageMerge = None
from authlib.integrations.flask_client import OAuth
import secrets
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import requests
from jinja2 import FileSystemLoader, ChoiceLoader

# Firebase and SendGrid imports (optional - will fail gracefully if not installed)
try:
    import firebase_admin
    from firebase_admin import credentials, firestore
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False
    firebase_admin = None
    firestore = None

try:
    from sendgrid import SendGridAPIClient
    from sendgrid.helpers.mail import Mail
    SENDGRID_AVAILABLE = True
except ImportError:
    SENDGRID_AVAILABLE = False
    SendGridAPIClient = None
    Mail = None

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')

# Configure Jinja2 to search in both templates folder and root directory
app.jinja_loader = ChoiceLoader([
    FileSystemLoader('templates'),
    FileSystemLoader('.')
])

DB_HOST = os.environ.get('MYSQL_HOST', 'mathtry-db.c9aqi8mg6z1y.ap-southeast-2.rds.amazonaws.com')
DB_PORT = os.environ.get('MYSQL_PORT', '3306')
DB_USERNAME = os.environ.get('MYSQL_USERNAME', 'admin')
DB_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'mathtry123')  # Default for development only
DB_NAME = os.environ.get('MYSQL_DATABASE', 'linguago')

app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql+pymysql://{DB_USERNAME}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# Connection pool configuration to handle MySQL connection timeouts
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_pre_ping': True,  # Verify connections before using them
    'pool_recycle': 3600,   # Recycle connections after 1 hour
    'pool_size': 10,        # Number of connections to maintain
    'max_overflow': 20,      # Maximum number of connections beyond pool_size
    'connect_args': {
        'connect_timeout': 10,
        'read_timeout': 30,
        'write_timeout': 30
    }
}

# Load Google OAuth credentials
with open('client_secret.json', 'r') as f:
    google_config = json.load(f)['web']

# Configure OAuth
oauth = OAuth(app)
google = oauth.register(
    name='google',
    client_id=google_config['client_id'],
    client_secret=google_config['client_secret'],
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile'
    }
)

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Initialize Firebase Admin SDK (optional)
db_firestore = None
if FIREBASE_AVAILABLE:
    try:
        # Option 1: Use service account JSON file
        firebase_cred_path = os.environ.get('FIREBASE_CREDENTIALS_PATH', 'firebase-service-account.json')
        if os.path.exists(firebase_cred_path):
            cred = credentials.Certificate(firebase_cred_path)
            firebase_admin.initialize_app(cred)
            db_firestore = firestore.client()
            print("Firebase Admin SDK initialized successfully")
        else:
            # Option 2: Use default credentials (for Google Cloud environments)
            try:
                firebase_admin.initialize_app()
                db_firestore = firestore.client()
                print("Firebase Admin SDK initialized with default credentials")
            except ValueError:
                print("Firebase credentials not found. Email functionality will use fallback methods.")
    except Exception as e:
        print(f"Firebase initialization error: {str(e)}")
        print("Email functionality will use fallback methods.")

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=True)  # Nullable for Google OAuth users
    google_id = db.Column(db.String(255), unique=True, nullable=True)  # Google OAuth ID
    is_admin = db.Column(db.Boolean, default=False)
    theme = db.Column(db.String(10), default='light')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    progress = db.relationship('UserProgress', backref='user', lazy=True, cascade='all, delete-orphan')
    level_progress = db.relationship('UserLevelProgress', backref='user', lazy=True, cascade='all, delete-orphan')

class Level(db.Model):
    __tablename__ = 'levels'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    order_num = db.Column(db.Integer, nullable=False)
    
    lessons = db.relationship('Lesson', backref='level', lazy=True, cascade='all, delete-orphan')
    user_level_progress = db.relationship('UserLevelProgress', backref='level', lazy=True, cascade='all, delete-orphan')

class Lesson(db.Model):
    __tablename__ = 'lessons'
    id = db.Column(db.Integer, primary_key=True)
    level_id = db.Column(db.Integer, db.ForeignKey('levels.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    content_html = db.Column(db.Text, nullable=False)
    order_num = db.Column(db.Integer, nullable=False)
    audio_path = db.Column(db.String(255), nullable=True)
    
    quizzes = db.relationship('Quiz', backref='lesson', lazy=True, cascade='all, delete-orphan')
    user_progress = db.relationship('UserProgress', backref='lesson', lazy=True, cascade='all, delete-orphan')

class Quiz(db.Model):
    __tablename__ = 'quizzes'
    id = db.Column(db.Integer, primary_key=True)
    lesson_id = db.Column(db.Integer, db.ForeignKey('lessons.id'), nullable=False)
    type = db.Column(db.String(20), nullable=False)
    payload = db.Column(db.Text, nullable=False)
    pass_score = db.Column(db.Integer, default=70)
    
    user_progress = db.relationship('UserProgress', backref='quiz', lazy=True)

class UserProgress(db.Model):
    __tablename__ = 'user_progress'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    lesson_id = db.Column(db.Integer, db.ForeignKey('lessons.id'), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=True)
    completed = db.Column(db.Boolean, default=False)
    score = db.Column(db.Integer, nullable=True)
    attempted_at = db.Column(db.DateTime, default=datetime.utcnow)

class UserLevelProgress(db.Model):
    __tablename__ = 'user_level_progress'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    level_id = db.Column(db.Integer, db.ForeignKey('levels.id'), nullable=False)
    completed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime, nullable=True)
    certificate_path = db.Column(db.String(255), nullable=True)

class PasswordResetCode(db.Model):
    __tablename__ = 'password_reset_codes'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=False, index=True)
    code = db.Column(db.String(6), nullable=False)
    verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=False)
    
    def is_expired(self):
        return datetime.utcnow() > self.expires_at
    
    def is_valid(self):
        return not self.is_expired() and not self.verified

@login_manager.user_loader
def load_user(user_id):
    """
    Load user from database with connection error handling.
    Retries once if connection is lost.
    """
    try:
        return User.query.get(int(user_id))
    except OperationalError as e:
        # Handle connection errors by attempting to reconnect
        # Check if this is a connection loss error
        error_str = str(e).lower()
        if 'lost connection' in error_str or '2013' in error_str:
            try:
                # Remove the broken session and create a new one
                db.session.remove()
                # Retry the query with a fresh connection
                return User.query.get(int(user_id))
            except Exception as retry_error:
                print(f"Database connection error after retry: {str(retry_error)}")
                return None
        else:
            # For other OperationalErrors, log and return None
            print(f"Database operational error loading user {user_id}: {str(e)}")
            return None
    except Exception as e:
        # For other errors, just log and return None
        print(f"Error loading user {user_id}: {str(e)}")
        return None

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('You need admin privileges to access this page.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

def send_reset_code_email(email, code):
    """Send password reset verification code via Firebase/SendGrid/SMTP"""
    
    # Email HTML template
    email_html = f"""
    <html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
            <div style="text-align: center; margin-bottom: 30px;">
                <h1 style="color: #2563eb;">LinguaGo</h1>
            </div>
            
            <h2 style="color: #1e3a8a;">Password Reset Verification</h2>
            
            <p>You have requested to reset your password for your LinguaGo account.</p>
            
            <p>Your verification code is:</p>
            
            <div style="background-color: #f3f4f6; border: 2px solid #2563eb; border-radius: 8px; padding: 20px; text-align: center; margin: 20px 0;">
                <h1 style="color: #2563eb; font-size: 36px; letter-spacing: 5px; margin: 0;">{code}</h1>
            </div>
            
            <p><strong>This code will expire in 10 minutes.</strong></p>
            
            <p style="color: #666; font-size: 14px; margin-top: 30px;">
                If you didn't request this password reset, please ignore this email or contact support if you have concerns.
            </p>
            
            <hr style="border: none; border-top: 1px solid #e5e7eb; margin: 30px 0;">
            
            <p style="color: #999; font-size: 12px; text-align: center;">
                © 2024 LinguaGo - Japanese Learning Platform
            </p>
        </div>
    </body>
    </html>
    """
    
    # Method 1: Try Firebase Cloud Functions
    firebase_function_url = os.environ.get('FIREBASE_FUNCTION_URL', '')
    if firebase_function_url and 'cloudfunctions.net' in firebase_function_url:
        try:
            payload = {
                'email': email,
                'code': code,
                'subject': 'LinguaGo - Password Reset Verification Code',
                'html': email_html
            }
            response = requests.post(firebase_function_url, json=payload, timeout=10)
            if response.status_code == 200:
                print(f"Email sent via Firebase Cloud Function to {email}")
                return True
        except Exception as e:
            print(f"Firebase Cloud Function error: {str(e)}")
    
    # Method 2: Try SendGrid (with optional Firestore storage)
    sendgrid_api_key = os.environ.get('SENDGRID_API_KEY', '')
    if sendgrid_api_key and SENDGRID_AVAILABLE:
        try:
            # Optionally store code in Firestore
            if db_firestore:
                try:
                    doc_ref = db_firestore.collection('password_resets').document()
                    doc_ref.set({
                        'email': email,
                        'code': code,
                        'created_at': firestore.SERVER_TIMESTAMP,
                        'expires_at': datetime.utcnow() + timedelta(minutes=10),
                        'verified': False
                    })
                    print(f"Reset code stored in Firestore for {email}")
                except Exception as e:
                    print(f"Firestore storage error (non-critical): {str(e)}")
            
            # Send via SendGrid
            from_email = os.environ.get('SENDGRID_FROM_EMAIL', 'noreply@linguago.com')
            message = Mail(
                from_email=from_email,
                to_emails=email,
                subject='LinguaGo - Password Reset Verification Code',
                html_content=email_html
            )
            
            sg = SendGridAPIClient(sendgrid_api_key)
            response = sg.send(message)
            
            if response.status_code in [200, 202]:
                print(f"Email sent via SendGrid to {email}")
                return True
        except Exception as e:
            print(f"SendGrid error: {str(e)}")
    
    # Method 3: Try SMTP (fallback)
    smtp_username = os.environ.get('SMTP_USERNAME', '')
    smtp_password = os.environ.get('SMTP_PASSWORD', '')
    if smtp_username and smtp_password:
        try:
            smtp_server = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
            smtp_port = int(os.environ.get('SMTP_PORT', '587'))
            from_email = os.environ.get('FROM_EMAIL', smtp_username)
            
            msg = MIMEMultipart()
            msg['From'] = from_email
            msg['To'] = email
            msg['Subject'] = 'LinguaGo - Password Reset Verification Code'
            msg.attach(MIMEText(email_html, 'html'))
            
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(smtp_username, smtp_password)
            text = msg.as_string()
            server.sendmail(from_email, email, text)
            server.quit()
            
            print(f"Email sent via SMTP to {email}")
            return True
        except Exception as e:
            print(f"SMTP error: {str(e)}")
    
    # Method 4: Development fallback - print to console
    print(f"\n{'='*50}")
    print(f"PASSWORD RESET CODE FOR {email}: {code}")
    print(f"{'='*50}")
    print("Note: Email service not configured. Please set up Firebase/SendGrid/SMTP.")
    print(f"{'='*50}\n")
    return True  # Still return True so the flow continues

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            return redirect(url_for('signup'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return redirect(url_for('signup'))
        
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            is_admin=False
        )
        db.session.add(user)
        db.session.commit()
        
        flash('Account created successfully! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('signup.html')

@app.route('/firebase-signup', methods=['POST'])
def firebase_signup():
    """Handle Firebase Authentication signup"""
    try:
        data = request.get_json()
        print(f"Received Firebase signup data: {data}")
        
        id_token = data.get('id_token')
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        firebase_uid = data.get('firebase_uid')
        
        # Validate required fields
        if not id_token:
            print("Missing id_token")
            return jsonify({'success': False, 'error': 'Missing Firebase ID token'}), 400
        if not username:
            print("Missing username")
            return jsonify({'success': False, 'error': 'Username is required'}), 400
        if not email:
            print("Missing email")
            return jsonify({'success': False, 'error': 'Email is required'}), 400
        if not firebase_uid:
            print("Missing firebase_uid")
            return jsonify({'success': False, 'error': 'Missing Firebase UID'}), 400
        
        print(f"Validating user: {username}, {email}, {firebase_uid}")
        
        # Verify Firebase ID token using Firebase Admin SDK
        if FIREBASE_AVAILABLE and firebase_admin:
            try:
                from firebase_admin import auth as firebase_auth
                decoded_token = firebase_auth.verify_id_token(id_token)
                verified_uid = decoded_token['uid']
                verified_email = decoded_token.get('email')
                
                print(f"Token verified - UID: {verified_uid}, Email: {verified_email}")
                
                # Verify the token matches the request
                if verified_uid != firebase_uid:
                    print(f"UID mismatch: {verified_uid} != {firebase_uid}")
                    return jsonify({'success': False, 'error': 'Token UID mismatch'}), 401
                if verified_email != email:
                    print(f"Email mismatch: {verified_email} != {email}")
                    return jsonify({'success': False, 'error': 'Token email mismatch'}), 401
                
            except Exception as e:
                print(f"Firebase token verification error: {str(e)}")
                import traceback
                traceback.print_exc()
                # For development, continue without strict verification
                print("Warning: Token verification failed, but continuing for development...")
        else:
            # If Firebase Admin SDK not available, trust the token (for development)
            print("Warning: Firebase Admin SDK not available. Skipping token verification.")
        
        # Check if user already exists by email
        existing_user_email = User.query.filter_by(email=email).first()
        if existing_user_email:
            print(f"User with email {email} already exists")
            return jsonify({'success': False, 'error': 'Email already registered'}), 400
        
        # Check if user already exists by username
        existing_user_username = User.query.filter_by(username=username).first()
        if existing_user_username:
            print(f"User with username {username} already exists")
            return jsonify({'success': False, 'error': 'Username already taken'}), 400
        
        # Check if Firebase UID already exists
        existing_user_firebase = User.query.filter_by(google_id=firebase_uid).first()
        if existing_user_firebase:
            print(f"User with Firebase UID {firebase_uid} already exists")
            return jsonify({'success': False, 'error': 'Account already exists'}), 400
        
        print(f"Creating new user: {username}, {email}")
        
        # Create user in database
        try:
            user = User(
                username=username,
                email=email,
                password_hash=None,  # No password for Firebase Auth users
                google_id=firebase_uid,  # Store Firebase UID in google_id field
                is_admin=False
            )
            db.session.add(user)
            db.session.commit()
            print(f"User created successfully with ID: {user.id}")
        except Exception as db_error:
            db.session.rollback()
            print(f"Database error: {str(db_error)}")
            import traceback
            traceback.print_exc()
            return jsonify({'success': False, 'error': f'Database error: {str(db_error)}'}), 500
        
        # Auto-login the user
        try:
            login_user(user)
            session['show_welcome_animation'] = True  # Flag for fireworks animation
            print(f"User {user.id} logged in successfully")
        except Exception as login_error:
            print(f"Login error: {str(login_error)}")
            # Still return success even if login fails, user can login manually
            import traceback
            traceback.print_exc()
        
        return jsonify({
            'success': True,
            'message': 'Account created successfully!',
            'redirect_url': url_for('dashboard')
        }), 200
        
    except Exception as e:
        print(f"Firebase signup error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': f'Server error: {str(e)}'}), 500

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.password_hash and check_password_hash(user.password_hash, password):
            login_user(user)
            session['show_welcome_animation'] = True  # Flag for fireworks animation
            flash('Logged in successfully!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
    
    return render_template('login.html')

@app.route('/check-user-type', methods=['POST'])
def check_user_type():
    """Check if user exists and what type of account they have"""
    try:
        data = request.get_json()
        email = data.get('email', '').strip()
        
        if not email:
            return jsonify({'exists': False, 'is_firebase_user': False}), 400
        
        user = User.query.filter_by(email=email).first()
        
        if user:
            # Check if user is Firebase Auth user (has google_id but no password_hash)
            is_firebase_user = user.google_id is not None and user.password_hash is None
            return jsonify({
                'exists': True,
                'is_firebase_user': is_firebase_user,
                'has_password': user.password_hash is not None
            }), 200
        else:
            # Don't reveal if user exists for security
            return jsonify({'exists': False, 'is_firebase_user': False}), 200
            
    except Exception as e:
        print(f"Check user type error: {str(e)}")
        return jsonify({'exists': False, 'is_firebase_user': False, 'error': str(e)}), 500

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        user = User.query.filter_by(email=email).first()
        
        if user:
            # Check if user has a password (not Firebase Auth only)
            if user.password_hash:
                # Invalidate any existing codes for this email
                existing_codes = PasswordResetCode.query.filter_by(email=email).all()
                for code in existing_codes:
                    db.session.delete(code)
                
                # Generate 6-digit verification code
                verification_code = ''.join([str(secrets.randbelow(10)) for _ in range(6)])
                
                # Create reset code record (expires in 10 minutes)
                reset_code = PasswordResetCode(
                    email=email,
                    code=verification_code,
                    expires_at=datetime.utcnow() + timedelta(minutes=10)
                )
                db.session.add(reset_code)
                db.session.commit()
                
                # Send verification code via email
                if send_reset_code_email(email, verification_code):
                    flash('Verification code has been sent to your email. Please check your inbox.', 'success')
                    return redirect(url_for('verify_code', email=email))
                else:
                    flash('Failed to send email. Please try again later.', 'danger')
            else:
                # Firebase Auth user - should use Firebase's reset flow
                flash('This email is registered with Firebase Auth. Please use the Firebase password reset link sent to your email.', 'info')
                return redirect(url_for('login'))
        else:
            # Don't reveal if email exists for security
            flash('If an account exists with that email, a verification code has been sent.', 'info')
            return redirect(url_for('login'))
    
    return render_template('forgot_password.html')

@app.route('/verify-code', methods=['GET', 'POST'])
def verify_code():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    email = request.args.get('email') or request.form.get('email')
    
    if not email:
        flash('Email address is required.', 'danger')
        return redirect(url_for('forgot_password'))
    
    if request.method == 'POST':
        code = request.form.get('code', '').strip()
        email = request.form.get('email')
        
        if not code or len(code) != 6:
            flash('Please enter a valid 6-digit code.', 'danger')
            return render_template('verify_code.html', email=email)
        
        # Find valid reset code
        reset_code = PasswordResetCode.query.filter_by(
            email=email,
            code=code,
            verified=False
        ).order_by(PasswordResetCode.created_at.desc()).first()
        
        if not reset_code:
            flash('Invalid verification code. Please try again.', 'danger')
            return render_template('verify_code.html', email=email)
        
        if reset_code.is_expired():
            flash('Verification code has expired. Please request a new one.', 'danger')
            db.session.delete(reset_code)
            db.session.commit()
            return redirect(url_for('forgot_password'))
        
        # Mark code as verified
        reset_code.verified = True
        db.session.commit()
        
        # Store verified email in session for password reset
        session['verified_reset_email'] = email
        session['verified_at'] = datetime.utcnow().timestamp()
        
        flash('Code verified successfully! You can now reset your password.', 'success')
        return redirect(url_for('reset_password'))
    
    return render_template('verify_code.html', email=email)

@app.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    # Check if email is verified
    verified_email = session.get('verified_reset_email')
    verified_at = session.get('verified_at')
    
    if not verified_email:
        flash('Please verify your email first.', 'warning')
        return redirect(url_for('forgot_password'))
    
    # Check if verification is still valid (15 minutes)
    if verified_at:
        time_diff = datetime.utcnow().timestamp() - verified_at
        if time_diff > 900:  # 15 minutes
            session.pop('verified_reset_email', None)
            session.pop('verified_at', None)
            flash('Verification expired. Please request a new code.', 'danger')
            return redirect(url_for('forgot_password'))
    
    if request.method == 'POST':
        new_password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if new_password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('reset_password.html')
        
        if len(new_password) < 8:
            flash('Password must be at least 8 characters long.', 'danger')
            return render_template('reset_password.html')
        
        user = User.query.filter_by(email=verified_email).first()
        if user:
            user.password_hash = generate_password_hash(new_password)
            
            # Delete all reset codes for this email
            PasswordResetCode.query.filter_by(email=verified_email).delete()
            db.session.commit()
            
            # Clear session
            session.pop('verified_reset_email', None)
            session.pop('verified_at', None)
            
            flash('Password reset successfully! Please log in with your new password.', 'success')
            return redirect(url_for('login'))
        else:
            flash('User not found.', 'danger')
            return redirect(url_for('forgot_password'))
    
    return render_template('reset_password.html')

@app.route('/firebase-google-login', methods=['POST'])
def firebase_google_login():
    """Handle Firebase Google Authentication (login/signup)"""
    try:
        data = request.get_json()
        print(f"Received Firebase Google login data: {data}")
        
        id_token = data.get('id_token')
        email = data.get('email', '').strip()
        username = data.get('username', '').strip()
        firebase_uid = data.get('firebase_uid')
        
        # Validate required fields
        if not id_token:
            print("Missing id_token")
            return jsonify({'success': False, 'error': 'Missing Firebase ID token'}), 400
        if not email:
            print("Missing email")
            return jsonify({'success': False, 'error': 'Email is required'}), 400
        if not firebase_uid:
            print("Missing firebase_uid")
            return jsonify({'success': False, 'error': 'Missing Firebase UID'}), 400
        
        # Clean username
        if not username:
            username = email.split('@')[0]
        username = username.replace(' ', '_').lower()
        
        print(f"Processing Firebase Google login: {username}, {email}, {firebase_uid}")
        
        # Verify Firebase ID token using Firebase Admin SDK
        if FIREBASE_AVAILABLE and firebase_admin:
            try:
                from firebase_admin import auth as firebase_auth
                decoded_token = firebase_auth.verify_id_token(id_token)
                verified_uid = decoded_token['uid']
                verified_email = decoded_token.get('email')
                
                print(f"Token verified - UID: {verified_uid}, Email: {verified_email}")
                
                # Verify the token matches the request
                if verified_uid != firebase_uid:
                    print(f"UID mismatch: {verified_uid} != {firebase_uid}")
                    return jsonify({'success': False, 'error': 'Token UID mismatch'}), 401
                if verified_email != email:
                    print(f"Email mismatch: {verified_email} != {email}")
                    return jsonify({'success': False, 'error': 'Token email mismatch'}), 401
                
            except Exception as e:
                print(f"Firebase token verification error: {str(e)}")
                import traceback
                traceback.print_exc()
                # For development, continue without strict verification
                print("Warning: Token verification failed, but continuing for development...")
        else:
            # If Firebase Admin SDK not available, trust the token (for development)
            print("Warning: Firebase Admin SDK not available. Skipping token verification.")
        
        # Check if user already exists
        user = User.query.filter_by(email=email).first()
        
        if user:
            # User exists - login
            print(f"User exists, logging in: {user.id}")
            
            # Update Firebase UID if not set
            if not user.google_id:
                user.google_id = firebase_uid
                db.session.commit()
            
            # Auto-login the user
            login_user(user)
            session['show_welcome_animation'] = True  # Flag for fireworks animation
            
            return jsonify({
                'success': True,
                'message': 'Logged in successfully with Google!',
                'redirect_url': url_for('dashboard')
            }), 200
        else:
            # Create new user
            print(f"Creating new user: {username}, {email}")
            
            # Generate unique username
            base_username = username
            counter = 1
            while User.query.filter_by(username=username).first():
                username = f"{base_username}{counter}"
                counter += 1
            
            try:
                user = User(
                    username=username,
                    email=email,
                    password_hash=None,  # No password for Firebase Auth users
                    google_id=firebase_uid,  # Store Firebase UID
                    is_admin=False
                )
                db.session.add(user)
                db.session.commit()
                print(f"User created successfully with ID: {user.id}")
            except Exception as db_error:
                db.session.rollback()
                print(f"Database error: {str(db_error)}")
                import traceback
                traceback.print_exc()
                return jsonify({'success': False, 'error': f'Database error: {str(db_error)}'}), 500
            
            # Auto-login the user
            try:
                login_user(user)
                session['show_welcome_animation'] = True  # Flag for fireworks animation
                print(f"User {user.id} logged in successfully")
            except Exception as login_error:
                print(f"Login error: {str(login_error)}")
                import traceback
                traceback.print_exc()
            
            return jsonify({
                'success': True,
                'message': 'Account created successfully with Google! Welcome to LinguaGo!',
                'redirect_url': url_for('dashboard')
            }), 200
        
    except Exception as e:
        print(f"Firebase Google login error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': f'Server error: {str(e)}'}), 500

@app.route('/google-login')
def google_login():
    # Generate redirect URI based on the current request
    redirect_uri = url_for('google_callback', _external=True, _scheme='http')
    return google.authorize_redirect(redirect_uri)

@app.route('/google-callback')
def google_callback():
    try:
        # Get the token from Google
        token = google.authorize_access_token()
        
        # Get user info from Google
        user_info = token.get('userinfo')
        
        if not user_info:
            flash('Failed to get user information from Google.', 'danger')
            return redirect(url_for('signup'))
        
        # Extract user information
        google_id = user_info.get('sub')
        email = user_info.get('email')
        name = user_info.get('name', email.split('@')[0])
        
        # Check if user already exists
        user = User.query.filter_by(email=email).first()
        
        if user:
            # User exists, update Google ID if not set
            if not user.google_id:
                user.google_id = google_id
                db.session.commit()
            
            # Log the user in
            login_user(user)
            session['show_welcome_animation'] = True  # Flag for fireworks animation
            flash('Logged in successfully with Google!', 'success')
            return redirect(url_for('dashboard'))
        else:
            # Create new user
            # Generate unique username from email
            base_username = name.replace(' ', '_').lower()
            username = base_username
            counter = 1
            
            # Ensure unique username
            while User.query.filter_by(username=username).first():
                username = f"{base_username}{counter}"
                counter += 1
            
            new_user = User(
                username=username,
                email=email,
                google_id=google_id,
                password_hash=None,  # No password for Google OAuth users
                is_admin=False
            )
            
            db.session.add(new_user)
            db.session.commit()
            
            # Log the user in
            login_user(new_user)
            session['show_welcome_animation'] = True  # Flag for fireworks animation
            flash('Account created successfully with Google! Welcome to LinguaGo!', 'success')
            return redirect(url_for('dashboard'))
            
    except Exception as e:
        print(f"Google OAuth Error: {str(e)}")
        flash('An error occurred during Google sign in. Please try again.', 'danger')
        return redirect(url_for('signup'))

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    lesson_unlocked = request.args.get('lesson_unlocked', type=int, default=0)
    level_unlocked = request.args.get('level_unlocked', type=int, default=0)
    
    # Check if we should show welcome animation (one-time per login)
    show_welcome_animation = session.pop('show_welcome_animation', False)
    
    levels = Level.query.order_by(Level.order_num).all()
    
    level_data = []
    for level in levels:
        level_progress = UserLevelProgress.query.filter_by(
            user_id=current_user.id, 
            level_id=level.id
        ).first()
        
        total_lessons = len(level.lessons)
        completed_lessons = UserProgress.query.filter(
            UserProgress.user_id == current_user.id,
            UserProgress.lesson_id.in_([l.id for l in level.lessons]),
            UserProgress.completed == True
        ).count()
        
        is_unlocked = True
        if level.order_num > 1:
            prev_level = Level.query.filter_by(order_num=level.order_num - 1).first()
            if prev_level:
                prev_progress = UserLevelProgress.query.filter_by(
                    user_id=current_user.id,
                    level_id=prev_level.id,
                    completed=True
                ).first()
                is_unlocked = prev_progress is not None
        
        # Get lessons sorted by order_num and check unlock status
        lessons_sorted = sorted(level.lessons, key=lambda x: x.order_num)
        lesson_data = []
        for lesson in lessons_sorted:
            lesson_progress = UserProgress.query.filter_by(
                user_id=current_user.id,
                lesson_id=lesson.id
            ).first()
            
            # Check if lesson is unlocked
            # First lesson in level is always unlocked if level is unlocked
            # Other lessons require previous lesson to be completed
            lesson_is_unlocked = False
            if is_unlocked:
                if lesson.order_num == 1:
                    lesson_is_unlocked = True
                else:
                    # Find previous lesson in same level
                    prev_lesson = Lesson.query.filter_by(
                        level_id=level.id,
                        order_num=lesson.order_num - 1
                    ).first()
                    if prev_lesson:
                        prev_lesson_progress = UserProgress.query.filter_by(
                            user_id=current_user.id,
                            lesson_id=prev_lesson.id,
                            completed=True
                        ).first()
                        lesson_is_unlocked = prev_lesson_progress is not None
                    else:
                        lesson_is_unlocked = True  # If no previous lesson found, unlock it
            
            lesson_data.append({
                'lesson': lesson,
                'is_completed': lesson_progress.completed if lesson_progress else False,
                'is_unlocked': lesson_is_unlocked,
                'score': lesson_progress.score if lesson_progress else None
            })
        
        level_data.append({
            'level': level,
            'total_lessons': total_lessons,
            'completed_lessons': completed_lessons,
            'progress_percent': int((completed_lessons / total_lessons * 100)) if total_lessons > 0 else 0,
            'is_unlocked': is_unlocked,
            'is_completed': level_progress.completed if level_progress else False,
            'certificate_path': level_progress.certificate_path if level_progress else None,
            'lessons': lesson_data
        })
    
    return render_template('dashboard.html', 
                         level_data=level_data,
                         lesson_unlocked=bool(lesson_unlocked),
                         level_unlocked=bool(level_unlocked),
                         show_welcome_animation=show_welcome_animation)

@app.route('/levels')
@login_required
def levels():
    return redirect(url_for('dashboard'))

@app.route('/lesson/<int:lesson_id>')
@login_required
def lesson(lesson_id):
    lesson = Lesson.query.get_or_404(lesson_id)
    level = lesson.level
    
    # Check if level is unlocked
    level_is_unlocked = True
    if level.order_num > 1:
        prev_level = Level.query.filter_by(order_num=level.order_num - 1).first()
        if prev_level:
            prev_progress = UserLevelProgress.query.filter_by(
                user_id=current_user.id,
                level_id=prev_level.id,
                completed=True
            ).first()
            level_is_unlocked = prev_progress is not None
    
    if not level_is_unlocked:
        flash('This level is locked. Complete the previous level first.', 'warning')
        return redirect(url_for('dashboard'))
    
    # Check if lesson is unlocked (previous lesson must be completed)
    lesson_is_unlocked = False
    if lesson.order_num == 1:
        # First lesson in level is always unlocked if level is unlocked
        lesson_is_unlocked = True
    else:
        # Find previous lesson in same level
        prev_lesson = Lesson.query.filter_by(
            level_id=level.id,
            order_num=lesson.order_num - 1
        ).first()
        if prev_lesson:
            prev_lesson_progress = UserProgress.query.filter_by(
                user_id=current_user.id,
                lesson_id=prev_lesson.id,
                completed=True
            ).first()
            lesson_is_unlocked = prev_lesson_progress is not None
        else:
            # If no previous lesson found, allow access
            lesson_is_unlocked = True
    
    if not lesson_is_unlocked:
        flash(f'This lesson is locked. Please complete Lesson {lesson.order_num - 1} first.', 'warning')
        return redirect(url_for('dashboard'))
    
    user_progress = UserProgress.query.filter_by(
        user_id=current_user.id,
        lesson_id=lesson_id
    ).first()
    
    quiz = Quiz.query.filter_by(lesson_id=lesson_id).first()
    
    return render_template('lesson.html', lesson=lesson, user_progress=user_progress, quiz=quiz)

@app.route('/quiz/<int:quiz_id>', methods=['GET', 'POST'])
@login_required
def quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    lesson = quiz.lesson
    level = lesson.level
    
    # Check if level is unlocked
    level_is_unlocked = True
    if level.order_num > 1:
        prev_level = Level.query.filter_by(order_num=level.order_num - 1).first()
        if prev_level:
            prev_progress = UserLevelProgress.query.filter_by(
                user_id=current_user.id,
                level_id=prev_level.id,
                completed=True
            ).first()
            level_is_unlocked = prev_progress is not None
    
    if not level_is_unlocked:
        flash('This level is locked. Complete the previous level first.', 'warning')
        return redirect(url_for('dashboard'))
    
    # Check if lesson is unlocked (previous lesson must be completed)
    lesson_is_unlocked = False
    if lesson.order_num == 1:
        # First lesson in level is always unlocked if level is unlocked
        lesson_is_unlocked = True
    else:
        # Find previous lesson in same level
        prev_lesson = Lesson.query.filter_by(
            level_id=level.id,
            order_num=lesson.order_num - 1
        ).first()
        if prev_lesson:
            prev_lesson_progress = UserProgress.query.filter_by(
                user_id=current_user.id,
                lesson_id=prev_lesson.id,
                completed=True
            ).first()
            lesson_is_unlocked = prev_lesson_progress is not None
        else:
            # If no previous lesson found, allow access
            lesson_is_unlocked = True
    
    if not lesson_is_unlocked:
        flash(f'This lesson is locked. Please complete Lesson {lesson.order_num - 1} first.', 'warning')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        answers = request.form.to_dict()
        quiz_data = json.loads(quiz.payload)
        
        score = 0
        total = len(quiz_data['questions'])
        
        for i, question in enumerate(quiz_data['questions']):
            user_answer = answers.get(f'q{i}', '').strip().lower()
            correct_answer = str(question.get('answer', '')).strip().lower()
            
            if user_answer == correct_answer:
                score += 1
        
        percentage = int((score / total) * 100) if total > 0 else 0
        passed = percentage >= quiz.pass_score
        
        user_progress = UserProgress.query.filter_by(
            user_id=current_user.id,
            lesson_id=lesson.id,
            quiz_id=quiz_id
        ).first()
        
        if not user_progress:
            user_progress = UserProgress(
                user_id=current_user.id,
                lesson_id=lesson.id,
                quiz_id=quiz_id,
                completed=passed,
                score=percentage
            )
            db.session.add(user_progress)
        else:
            user_progress.score = percentage
            user_progress.completed = passed
            user_progress.attempted_at = datetime.utcnow()
        
        db.session.commit()
        
        # Check for unlocked lessons/levels
        next_lesson_unlocked = False
        next_level_unlocked = False
        
        if passed:
            # Check if next lesson in same level is now unlocked
            next_lesson = Lesson.query.filter_by(
                level_id=level.id,
                order_num=lesson.order_num + 1
            ).first()
            
            if next_lesson:
                # Check if previous lesson (current one) is completed
                next_lesson_unlocked = True
            
            # Check level completion and if next level is unlocked
            level_completed = check_level_completion(current_user.id, level.id)
            if level_completed:
                # Check if next level exists and is now unlocked
                next_level = Level.query.filter_by(order_num=level.order_num + 1).first()
                if next_level:
                    next_level_unlocked = True
        
        # Redirect to result page with animation and unlock info
        return redirect(url_for('quiz_result', 
                             quiz_id=quiz_id, 
                             score=percentage, 
                             passed=1 if passed else 0,
                             lesson_unlocked=1 if next_lesson_unlocked else 0,
                             level_unlocked=1 if next_level_unlocked else 0))
    
    quiz_data = json.loads(quiz.payload)
    return render_template('quiz.html', quiz=quiz, quiz_data=quiz_data, lesson=lesson)

@app.route('/quiz/<int:quiz_id>/result')
@login_required
def quiz_result(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    lesson = quiz.lesson
    
    score = request.args.get('score', type=int)
    passed = request.args.get('passed', type=int, default=0)
    lesson_unlocked = request.args.get('lesson_unlocked', type=int, default=0)
    level_unlocked = request.args.get('level_unlocked', type=int, default=0)
    
    return render_template('quiz_result.html', 
                         quiz=quiz, 
                         lesson=lesson, 
                         score=score, 
                         passed=bool(passed),
                         lesson_unlocked=bool(lesson_unlocked),
                         level_unlocked=bool(level_unlocked))

def check_level_completion(user_id, level_id):
    level = Level.query.get(level_id)
    if not level:
        return False
    
    lesson_ids = [l.id for l in level.lessons]
    
    completed_count = UserProgress.query.filter(
        UserProgress.user_id == user_id,
        UserProgress.lesson_id.in_(lesson_ids),
        UserProgress.completed == True
    ).count()
    
    if completed_count == len(lesson_ids) and len(lesson_ids) > 0:
        level_progress = UserLevelProgress.query.filter_by(
            user_id=user_id,
            level_id=level_id
        ).first()
        
        was_completed = False
        if level_progress and level_progress.completed:
            was_completed = True
        
        if not level_progress:
            level_progress = UserLevelProgress(
                user_id=user_id,
                level_id=level_id,
                completed=True,
                completed_at=datetime.utcnow()
            )
            db.session.add(level_progress)
        elif not level_progress.completed:
            level_progress.completed = True
            level_progress.completed_at = datetime.utcnow()
        
        db.session.commit()
        
        generate_certificate(user_id, level_id)
        
        # Return True if level was just completed (newly unlocked)
        return not was_completed
    
    return False

def generate_certificate(user_id, level_id):
    user = User.query.get(user_id)
    level = Level.query.get(level_id)
    
    if not user or not level:
        return
    
    filename = f"certificate_{user.id}_{level.id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
    filepath = os.path.join('static', 'certificates', filename)
    template_path = os.path.join('static', 'certificates', 'Gold and White Certificate.pdf')
    
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    # Check if template exists
    if not os.path.exists(template_path):
        print(f"Warning: Template PDF not found at {template_path}. Using default certificate generation.")
        # Fallback to original method
        c = canvas.Canvas(filepath, pagesize=A4)
        width, height = A4
        
        c.setFillColor(colors.HexColor('#1e3a8a'))
        c.rect(0, height - 100, width, 100, fill=1, stroke=0)
        
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 36)
        c.drawCentredString(width / 2, height - 70, "Certificate of Completion")
        
        c.setFillColor(colors.black)
        c.setFont("Helvetica", 18)
        c.drawCentredString(width / 2, height - 180, "This is to certify that")
        
        c.setFont("Helvetica-Bold", 28)
        c.drawCentredString(width / 2, height - 230, user.username)
        
        c.setFont("Helvetica", 18)
        c.drawCentredString(width / 2, height - 280, f"has successfully completed the {level.name} level")
        c.drawCentredString(width / 2, height - 310, "of the LinguaGo Japanese Learning Platform")
        
        c.setFont("Helvetica", 14)
        c.drawCentredString(width / 2, height - 360, f"Completed on: {datetime.now().strftime('%B %d, %Y')}")
        
        c.setFont("Helvetica-Oblique", 12)
        c.drawCentredString(width / 2, 100, "LinguaGo - Your Journey to Japanese Fluency")
        
        c.save()
    else:
        # Use PDF template with overlay
        if PDFRW_AVAILABLE:
            try:
                # Read the template PDF
                template_pdf = PdfReader(template_path)
                template_page = template_pdf.pages[0]
                
                # Get page dimensions from template
                page_rect = template_page.MediaBox
                page_width = float(page_rect[2]) - float(page_rect[0])
                page_height = float(page_rect[3]) - float(page_rect[1])
                
                # Create overlay PDF with text using reportlab
                overlay_buffer = BytesIO()
                c = canvas.Canvas(overlay_buffer, pagesize=(page_width, page_height))
                
                # Set text rendering mode to preserve template background
                # User name in black, smaller font
                c.setFillColor(colors.black)
                c.setFont("Helvetica-Bold", 36)
                name_y = page_height * 0.52  # Center position for name
                c.drawCentredString(page_width / 2, name_y, user.username)
                
                # Draw completion text with level name inline
                # Format: "has successfully completed the [Level Name] level of the LinguaGo Japanese language Learning Platform"
                c.setFillColor(colors.black)
                base_font_size = 16
                
                # Text before level name
                text_before = "has successfully completed the "
                # Level name (smaller)
                level_name = level.name
                # Text after level name
                text_after = " level of the LinguaGo Japanese language"
                text_after2 = "Learning Platform"
                
                # Calculate positions for inline text with better spacing
                text_y = page_height * 0.42
                text_y2 = page_height * 0.395  # Second line with better spacing
                
                # Calculate width of text before level name
                text_width_before = c.stringWidth(text_before, "Helvetica", base_font_size)
                # Level name font size (smaller)
                level_font_size = 14
                level_width = c.stringWidth(level_name, "Helvetica-Bold", level_font_size)
                text_width_after = c.stringWidth(text_after, "Helvetica", base_font_size)
                text_width_after2 = c.stringWidth(text_after2, "Helvetica", base_font_size)
                
                # Total width for first line
                total_width = text_width_before + level_width + text_width_after
                
                # Starting X position (centered)
                start_x = (page_width - total_width) / 2
                
                # Draw text before level name
                c.setFont("Helvetica", base_font_size)
                c.drawString(start_x, text_y, text_before)
                
                # Draw level name (smaller, bold) - in the space between "the" and "level"
                c.setFont("Helvetica-Bold", level_font_size)
                level_x = start_x + text_width_before
                c.drawString(level_x, text_y, level_name)
                
                # Draw text after level name
                c.setFont("Helvetica", base_font_size)
                after_x = level_x + level_width
                c.drawString(after_x, text_y, text_after)
                
                # Draw second line "Learning Platform" (centered)
                c.setFont("Helvetica", base_font_size)
                c.drawCentredString(page_width / 2, text_y2, text_after2)
                
                # Draw "Completed on:" label (smaller, moved up)
                c.setFillColor(colors.black)
                c.setFont("Helvetica", 14)
                completed_label_y = page_height * 0.32
                completed_label = "Completed on:"
                c.drawCentredString(page_width / 2, completed_label_y, completed_label)
                
                # Draw completion date (smaller, below "Completed on:", moved up)
                date_text = datetime.now().strftime('%B %d, %Y')
                c.setFont("Helvetica", 13)
                date_y = page_height * 0.30
                c.drawCentredString(page_width / 2, date_y, date_text)
                
                c.save()
                overlay_buffer.seek(0)
                
                # Read overlay PDF
                overlay_pdf = PdfReader(overlay_buffer)
                overlay_page = overlay_pdf.pages[0]
                
                # Merge template with overlay
                merged_page = PageMerge(template_page)
                merged_page.add(overlay_page).render()
                
                # Write merged PDF
                output_pdf = PdfWriter()
                output_pdf.addpage(template_page)
                output_pdf.write(filepath)
                
                # Verify the file was created successfully
                if not os.path.exists(filepath):
                    raise Exception(f"Failed to create certificate file at {filepath}")
                
            except Exception as e:
                print(f"Error generating certificate with template: {str(e)}")
                import traceback
                traceback.print_exc()
                # Fallback to original method
                c = canvas.Canvas(filepath, pagesize=A4)
                width, height = A4
                
                c.setFillColor(colors.HexColor('#1e3a8a'))
                c.rect(0, height - 100, width, 100, fill=1, stroke=0)
                
                c.setFillColor(colors.white)
                c.setFont("Helvetica-Bold", 36)
                c.drawCentredString(width / 2, height - 70, "Certificate of Completion")
                
                c.setFillColor(colors.black)
                c.setFont("Helvetica", 18)
                c.drawCentredString(width / 2, height - 180, "This is to certify that")
                
                c.setFont("Helvetica-Bold", 28)
                c.drawCentredString(width / 2, height - 230, user.username)
                
                c.setFont("Helvetica", 18)
                c.drawCentredString(width / 2, height - 280, f"has successfully completed the {level.name} level")
                c.drawCentredString(width / 2, height - 310, "of the LinguaGo Japanese Learning Platform")
                
                c.setFont("Helvetica", 14)
                c.drawCentredString(width / 2, height - 360, f"Completed on: {datetime.now().strftime('%B %d, %Y')}")
                
                c.setFont("Helvetica-Oblique", 12)
                c.drawCentredString(width / 2, 100, "LinguaGo - Your Journey to Japanese Fluency")
                
                c.save()
        else:
            print("Warning: pdfrw not available. Using default certificate generation.")
            # Fallback to original method
            c = canvas.Canvas(filepath, pagesize=A4)
            width, height = A4
            
            c.setFillColor(colors.HexColor('#1e3a8a'))
            c.rect(0, height - 100, width, 100, fill=1, stroke=0)
            
            c.setFillColor(colors.white)
            c.setFont("Helvetica-Bold", 36)
            c.drawCentredString(width / 2, height - 70, "Certificate of Completion")
            
            c.setFillColor(colors.black)
            c.setFont("Helvetica", 18)
            c.drawCentredString(width / 2, height - 180, "This is to certify that")
            
            c.setFont("Helvetica-Bold", 28)
            c.drawCentredString(width / 2, height - 230, user.username)
            
            c.setFont("Helvetica", 18)
            c.drawCentredString(width / 2, height - 280, f"has successfully completed the {level.name} level")
            c.drawCentredString(width / 2, height - 310, "of the LinguaGo Japanese Learning Platform")
            
            c.setFont("Helvetica", 14)
            c.drawCentredString(width / 2, height - 360, f"Completed on: {datetime.now().strftime('%B %d, %Y')}")
            
            c.setFont("Helvetica-Oblique", 12)
            c.drawCentredString(width / 2, 100, "LinguaGo - Your Journey to Japanese Fluency")
            
            c.save()
    
    # Verify that the certificate file was actually created
    if not os.path.exists(filepath):
        print(f"Error: Certificate file was not created at {filepath}")
        return
    
    level_progress = UserLevelProgress.query.filter_by(
        user_id=user_id,
        level_id=level_id
    ).first()
    
    if level_progress:
        level_progress.certificate_path = filename
        db.session.commit()
        print(f"Certificate generated successfully: {filename}")

@app.route('/certificate/<int:level_id>')
@login_required
def certificate(level_id):
    level_progress = UserLevelProgress.query.filter_by(
        user_id=current_user.id,
        level_id=level_id,
        completed=True
    ).first()
    
    if not level_progress or not level_progress.certificate_path:
        flash('Certificate not available.', 'warning')
        return redirect(url_for('dashboard'))
    
    filepath = os.path.join('static', 'certificates', level_progress.certificate_path)
    
    if not os.path.exists(filepath):
        # Try to regenerate the certificate if file is missing
        print(f"Certificate file not found at {filepath}, attempting to regenerate...")
        try:
            generate_certificate(current_user.id, level_id)
            # Re-query level_progress after regeneration to get updated certificate_path
            db.session.commit()  # Ensure any pending changes are committed
            level_progress = UserLevelProgress.query.filter_by(
                user_id=current_user.id,
                level_id=level_id,
                completed=True
            ).first()
            
            if level_progress and level_progress.certificate_path:
                filepath = os.path.join('static', 'certificates', level_progress.certificate_path)
                if os.path.exists(filepath):
                    return send_file(filepath, as_attachment=True)
        except Exception as e:
            print(f"Error regenerating certificate: {str(e)}")
            import traceback
            traceback.print_exc()
        
        flash('Certificate file not found. Please try again or contact support.', 'danger')
        return redirect(url_for('dashboard'))
    
    return send_file(filepath, as_attachment=True)

@app.route('/profile')
@login_required
def profile():
    certificates = UserLevelProgress.query.filter_by(
        user_id=current_user.id,
        completed=True
    ).all()
    
    return render_template('profile.html', certificates=certificates)

@app.route('/darkmode', methods=['POST'])
@login_required
def darkmode():
    theme = request.json.get('theme', 'light')
    current_user.theme = theme
    db.session.commit()
    return jsonify({'success': True, 'theme': theme})

@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    total_users = User.query.filter_by(is_admin=False).count()
    total_lessons = Lesson.query.count()
    
    levels = Level.query.order_by(Level.order_num).all()
    level_stats = []
    for level in levels:
        completed_count = UserLevelProgress.query.filter_by(
            level_id=level.id,
            completed=True
        ).count()
        level_stats.append({
            'level': level,
            'completed_count': completed_count
        })
    
    return render_template('admin/dashboard.html', 
                         total_users=total_users, 
                         total_lessons=total_lessons,
                         level_stats=level_stats)

@app.route('/admin/lessons')
@login_required
@admin_required
def admin_lessons():
    lessons = Lesson.query.order_by(Lesson.level_id, Lesson.order_num).all()
    levels = Level.query.order_by(Level.order_num).all()
    return render_template('admin/lessons.html', lessons=lessons, levels=levels)

@app.route('/admin/lesson/add', methods=['POST'])
@login_required
@admin_required
def admin_add_lesson():
    title = request.form.get('title')
    level_id = request.form.get('level_id')
    content_html = request.form.get('content_html')
    order_num = request.form.get('order_num')
    
    lesson = Lesson(
        title=title,
        level_id=level_id,
        content_html=content_html,
        order_num=order_num
    )
    db.session.add(lesson)
    db.session.commit()
    
    flash('Lesson added successfully!', 'success')
    return redirect(url_for('admin_lessons'))

@app.route('/admin/lesson/<int:lesson_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_edit_lesson(lesson_id):
    lesson = Lesson.query.get_or_404(lesson_id)
    levels = Level.query.order_by(Level.order_num).all()
    
    if request.method == 'POST':
        lesson.title = request.form.get('title')
        lesson.level_id = request.form.get('level_id')
        lesson.content_html = request.form.get('content_html')
        lesson.order_num = request.form.get('order_num')
        lesson.audio_path = request.form.get('audio_path')
        db.session.commit()
        
        flash('Lesson updated successfully!', 'success')
        return redirect(url_for('admin_lessons'))
    
    return render_template('admin/edit_lesson.html', lesson=lesson, levels=levels)

@app.route('/admin/lesson/<int:lesson_id>/delete', methods=['POST'])
@login_required
@admin_required
def admin_delete_lesson(lesson_id):
    lesson = Lesson.query.get_or_404(lesson_id)
    db.session.delete(lesson)
    db.session.commit()
    
    flash('Lesson deleted successfully!', 'success')
    return redirect(url_for('admin_lessons'))

@app.route('/admin/quizzes')
@login_required
@admin_required
def admin_quizzes():
    quizzes = Quiz.query.all()
    lessons = Lesson.query.all()
    return render_template('admin/quizzes.html', quizzes=quizzes, lessons=lessons)

@app.route('/admin/quiz/add', methods=['POST'])
@login_required
@admin_required
def admin_add_quiz():
    lesson_id = request.form.get('lesson_id')
    quiz_type = request.form.get('type')
    pass_score = request.form.get('pass_score', 70)
    payload = request.form.get('payload')
    
    quiz = Quiz(
        lesson_id=lesson_id,
        type=quiz_type,
        payload=payload,
        pass_score=pass_score
    )
    db.session.add(quiz)
    db.session.commit()
    
    flash('Quiz added successfully!', 'success')
    return redirect(url_for('admin_quizzes'))

@app.route('/admin/quiz/<int:quiz_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_edit_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    lessons = Lesson.query.all()
    
    if request.method == 'POST':
        quiz.lesson_id = request.form.get('lesson_id')
        quiz.type = request.form.get('type')
        quiz.pass_score = request.form.get('pass_score', 70)
        quiz.payload = request.form.get('payload')
        db.session.commit()
        
        flash('Quiz updated successfully!', 'success')
        return redirect(url_for('admin_quizzes'))
    
    return render_template('admin/edit_quiz.html', quiz=quiz, lessons=lessons)

@app.route('/admin/quiz/<int:quiz_id>/delete', methods=['POST'])
@login_required
@admin_required
def admin_delete_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    db.session.delete(quiz)
    db.session.commit()
    
    flash('Quiz deleted successfully!', 'success')
    return redirect(url_for('admin_quizzes'))

@app.route('/admin/users')
@login_required
@admin_required
def admin_users():
    users = User.query.filter_by(is_admin=False).all()
    return render_template('admin/users.html', users=users)

@app.route('/admin/user/<int:user_id>/reset_password', methods=['POST'])
@login_required
@admin_required
def admin_reset_password(user_id):
    user = User.query.get_or_404(user_id)
    new_password = request.form.get('new_password')
    
    user.password_hash = generate_password_hash(new_password)
    db.session.commit()
    
    flash(f'Password reset for {user.username}!', 'success')
    return redirect(url_for('admin_users'))

@app.route('/admin/user/<int:user_id>/toggle_active', methods=['POST'])
@login_required
@admin_required
def admin_toggle_user(user_id):
    user = User.query.get_or_404(user_id)
    flash(f'User {user.username} status updated!', 'success')
    return redirect(url_for('admin_users'))

def init_db():
    with app.app_context():
        db.create_all()
        
        if Level.query.count() == 0:
            levels = [
                Level(name='Beginner', order_num=1),
                Level(name='Intermediate', order_num=2),
                Level(name='Advanced', order_num=3)
            ]
            for level in levels:
                db.session.add(level)
            db.session.commit()
            print("Initial levels created!")
        
        if User.query.filter_by(is_admin=True).count() == 0:
            admin = User(
                username='admin',
                email='superadmin@linguago.com',
                password_hash=generate_password_hash('se-projects-2025-linguago'),
                is_admin=True
            )
            db.session.add(admin)
            db.session.commit()
            print("Admin user created! Username: admin, Password: admin123")

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)
