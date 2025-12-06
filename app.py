# app.py
import os
from flask import Flask, render_template, request, redirect, url_for, session, send_file, flash
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from flask import Blueprint
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email
from datetime import datetime
import hashlib
import dotenv import load_dotenv

# --------------------------- Flask App Setup -----------------------------
app = Flask(__name__)
app.secret_key = "mykey123"  # Required for Flask-WTF forms

# SQLite database (placeholder). Replace with Oracle later if needed.
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///messages.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = os.getenv('SECRET_KEY', 'default_secret_key')  # fallback to default if not set
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///messages.db')  # default to SQLite in development


db = SQLAlchemy(app)

# --------------------------- Database Model -----------------------------
class ContactMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<ContactMessage {self.id} {self.email}>"

# --------------------------- Flask-WTF Form -----------------------------
class ContactForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    message = TextAreaField('Message', validators=[DataRequired()])
    submit = SubmitField('Send Message')

# --------------------------- Context Processor -----------------------------
@app.context_processor
def inject_current_year():
    """Make current_year available in all templates automatically."""
    return {'current_year': datetime.now().year}

# --------------------------- Routes --------------------------------------

@app.route('/')
def index():
    faculties = ['Business & Management', 'Computing', 'Engineering', 'Law', 'Medicine & Dentistry', 'Architecture']
    return render_template('index.html', faculties=faculties)


@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/services')
def services():
    services_list = ['Consulting', 'University Shortlisting', 'Visa Support', 'SOP & LOR Review']
    return render_template('services.html', services=services_list)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        # Save message to database
        msg = ContactMessage(
            name=form.name.data,
            email=form.email.data,
            message=form.message.data
        )
        db.session.add(msg)
        db.session.commit()
        flash('Thanks! Your message has been received.', 'success')
        return redirect(url_for('contact'))
    return render_template('contact.html', form=form)


@app.route('/destination/<country>')
def destination(country):
    # Define info for each country
    country_info = {
        'uk': {
            'name': 'United Kingdom',
            'headline': 'Your Dream Education in the UK',
            'content': 'Explore top universities like Oxford, Cambridge, and Imperial College. Learn about scholarships, application tips, and more.'
        },
        'australia': {
            'name': 'Australia',
            'headline': 'Your Dream Education in Australia',
            'content': 'Study at globally recognized institutions such as XXXXXX, XXXXXX, and XXXXX. Discover life as an international student in Australia.'
        }
        # add more later
    }

    # Check if country exists
    if country not in country_info:
        return render_template('destination.html', title='Destination Not Found', info=None)

    # Use country-specific template if it exists
    template_name = f'destination_{country}.html'
    template_path = os.path.join('templates', template_name)

    if os.path.exists(template_path):
        # render page like destination_uk.html
        return render_template(template_name, title=country_info[country]['name'], info=country_info[country])
    else:
        # fallback to generic destination.html
        return render_template('destination.html', title=country_info[country]['name'], info=country_info[country])


@app.route('/scholarship/<country>')
def scholarship(country):
    # Define info for each country
    country_info = {
        'uk': {
            'name': 'United Kingdom',
            'headline': 'Available Scholarships in the UK',
            'content': 'XXXXXXXXXXXXXXXXXXXXXXXXXXX'
        },
        'australia': {
            'name': 'Australia',
            'headline': 'Available Scholarships in Australia',
            'content': 'YYYYYYYYYYYYYYYYYYYYYYYYYYY'
        }
        # add more later
    }

    # Check if country exists
    if country not in country_info:
        return render_template('scholarship.html', title='Scholarship Not Found', info=None)

    # Use country-specific template if it exists
    template_name = f'scholarship_{country}.html'
    template_path = os.path.join('templates', template_name)

    if os.path.exists(template_path):
        # render page like scholarship_uk.html
        return render_template(template_name, title=country_info[country]['name'], info=country_info[country])
    else:
        # fallback to generic scholarship.html
        return render_template('scholarship.html', title=country_info[country]['name'], info=country_info[country])

























#-------------------------------------------------------------------My apnel-------------------------------------------------------------------
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD_HASH = hashlib.sha256("mykey123".encode()).hexdigest()

# ---------------------------
# Admin Login
# ---------------------------
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == "admin" and password == "mykey123":
            session['admin_logged_in'] = True
            return redirect('/admin/dashboard')
        else:
            return render_template("admin/login.html", error="Invalid Credentials")

    return render_template("admin/login.html")


# Redirect /admin → login
@app.route('/admin')
def admin_root():
    return redirect('/admin/login')


# Dashboard
@app.route('/admin/dashboard')
def admin_dashboard():
    if 'admin_logged_in' not in session:
        return redirect('/admin/login')

    return render_template(
        "admin/dashboard.html",
        total_messages=10,
        total_users=1
    )


# Messages page
@app.route('/admin/messages')
def admin_messages():
    if 'admin_logged_in' not in session:
        return redirect('/admin/login')
    return render_template("admin/messages.html")


# Users Page
@app.route('/admin/users')
def admin_users():
    if 'admin_logged_in' not in session:
        return redirect('/admin/login')
    return render_template("admin/users.html")


# Settings Page
@app.route('/admin/settings')
def admin_settings():
    if 'admin_logged_in' not in session:
        return redirect('/admin/login')
    return render_template("admin/settings.html")


# Logout
@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    return redirect('/admin/login')


# --------------------------- Main ----------------------------------------
if __name__ == '__main__':
    # Create database tables inside Flask application context
    with app.app_context():
        db.create_all()
    # Run Flask development server
    #app.run(host='0.0.0.0',debug=True,port=5001)
    app.run()
