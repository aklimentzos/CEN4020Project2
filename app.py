import webbrowser
from threading import Timer
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
import pandas as pd
import os

# Get app.py directory
base_dir = os.path.abspath(os.path.dirname(__file__))

# Build the path to uploads
upload_path = os.path.join(base_dir, 'uploads', 'Bellini Classes S25.xlsx')

app = Flask(__name__)

# SQLAlchemy configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(base_dir, 'bellini_college.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# 2. Define the table structure
class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    crn = db.Column(db.String(20), unique=True)
    subj = db.Column(db.String(10))
    course_num = db.Column(db.String(10))
    title = db.Column(db.String(200))
    section = db.Column(db.String(10))
    days = db.Column(db.String(20))
    times = db.Column(db.String(100))
    room = db.Column(db.String(100))
    instructor = db.Column(db.String(100))
    instructor_email = db.Column(db.String(100))
    grad_ta = db.Column(db.String(200))
    ug_ta = db.Column(db.String(200))
    semester = db.Column(db.String(20))

# 3. Function to Import Excel to Database
def import_data(filename, semester_label):
    df = pd.read_excel(upload_path)
    
    # Remove spaces from column names
    df.columns = [c.strip() for c in df.columns]
    
    for _, row in df.iterrows():
        existing = Course.query.filter_by(crn=str(row['CRN'])).first()
        if not existing:
            new_course = Course(
                crn=str(row['CRN']),
                subj=row['SUBJ'],
                course_num=row['CRSE_NUMB'],
                title=row['CRSE_TITLE'],
                section=row['CRSE_SECTION'],
                days=row['MEETING_DAYS'],
                times=row['MEETING_TIMES'],
                room=row['MEETING_ROOM'],
                instructor=row['INSTRUCTOR'],
                instructor_email=row['INSTRUCTOR EMAIL'],
                grad_ta=row['Graduate TA(s)'],
                ug_ta=row['UGTA(s)'],
                semester=semester_label
            )
            db.session.add(new_course)
    db.session.commit()

@app.route('/')
def index():
    # Query the database
    all_courses = Course.query.all()
    return render_template('index.html', classes=all_courses)

def open_browser():
    """Function to open the browser after a short delay."""
    webbrowser.open_new("http://127.0.0.1:5000")

if __name__ == '__main__':
    with app.app_context():
        print("Creating database...")
        db.create_all()
        print("Database created!")
        import_data('Bellini Classes S25.xlsx', 'Spring 2025')
        if not os.environ.get("WERKZEUG_RUN_MAIN"):
            Timer(1.5, open_browser).start()
    app.run(debug=True)