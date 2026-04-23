from flask import Flask
from app.models import db

app = Flask(__name__)

# Configure SQLite database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///Zentax.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Create the database and tables
with app.app_context():
    db.create_all()
    print("Database and table created successfully!")