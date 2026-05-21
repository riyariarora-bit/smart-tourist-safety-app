import click
from flask.cli import with_appcontext
from app import create_app, db, bcrypt
from app.models import User, Tourist, Device, Alert # Baaki models ko bhi import karein

app = create_app()

# --- NEW: Database Initialization Command ---
@app.cli.command("init-db")
def init_db_command():
    """Creates the database tables from the models."""
    try:
        db.create_all()
        print("Database tables created successfully!")
    except Exception as e:
        print(f"Error creating database tables: {e}")

# --- Admin Creation Command (yeh pehle se hai) ---
@app.cli.command("create-admin")
@click.option("--email", prompt="Enter admin email", help="The email for the new admin.")
@click.option("--password", prompt="Enter admin password", hide_input=True, confirmation_prompt=True, help="The password for the new admin.")
def create_admin(email, password):
    """Creates a new admin user."""
    # Check if the table exists first, to avoid errors
    if not db.engine.dialect.has_table(db.engine.connect(), "user"):
         print("Error: 'user' table not found. Please run 'flask --app manage init-db' first.")
         return

    if User.query.filter_by(email=email).first():
        print(f"Error: User with email {email} already exists.")
        return

    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    new_admin = User(email=email, password_hash=hashed_password, role='admin')
    
    try:
        db.session.add(new_admin)
        db.session.commit()
        print(f"Admin user {email} created successfully!")
    except Exception as e:
        db.session.rollback()
        print(f"Error creating admin: {e}")

if __name__ == '__main__':
    app.run()