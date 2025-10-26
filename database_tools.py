from langchain.tools import tool
from sqlalchemy import create_engine, text
import bcrypt 
import os

def ensure_database_and_tables():
    """Ensure database file and tables exist"""
    try:
        # Ensure instance directory exists with absolute path
        current_dir = os.path.dirname(os.path.abspath(__file__))
        instance_dir = os.path.join(current_dir, 'instance')
        os.makedirs(instance_dir, exist_ok=True)
        
        # Use absolute path for database
        db_path = os.path.join(instance_dir, 'sudhamrit.db')
        engine = create_engine(f"sqlite:///{db_path}")
        
        with engine.connect() as connection:
            # Create user table if it doesn't exist
            connection.execute(text("""
                CREATE TABLE IF NOT EXISTS user (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username VARCHAR(80) UNIQUE NOT NULL,
                    email VARCHAR(120) UNIQUE NOT NULL,
                    password VARCHAR(80) NOT NULL
                )
            """))
            
            connection.commit()
    except Exception as e:
        print(f"Error ensuring database tables: {e}")
        raise



@tool("user_registration_tool")
def user_registration_tool(username: str, email: str, password: str) -> str:
    """A tool to register the new user in the database.
    Args:
        username (str): The username of the new user.
        email (str): The email of the new user.
        password (str): The password of the new user.
        
    Returns:
        str: A message indicating the result of the registration.
    """
    try:
        # Ensure database and tables exist
        ensure_database_and_tables()
        
        # Use absolute path for database
        current_dir = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(current_dir, 'instance', 'sudhamrit.db')
        engine = create_engine(f"sqlite:///{db_path}")
        
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        with engine.connect() as connection:
            existing_user = connection.execute(
                text("SELECT * FROM user WHERE username=:username OR email=:email"),
                {"username": username, "email": email}
            ).fetchone()
            
            if existing_user:
                return "Username or email already exists."
            
            connection.execute(
                text("INSERT INTO user (username, email, password) VALUES (:username, :email, :password)"),
                {"username": username, "email": email, "password": hashed_password.decode('utf-8')}
            )
            connection.commit()
            return f"User registered successfully. Username: {username}, Email: {email}"
            
    except Exception as e:
        print(f"Database error in user_registration_tool: {e}")
        return "There was an error with the registration tool. Please try again later."


@tool("login_tool")
def login_tool(email: str, password: str) -> str:
    """A tool to login the user from the database.
    Args:
        email (str): The email of the user.
        password (str): The password of the user.
    Returns:
        str: A message indicating the result of the login with user details.
    """
    try:
        # Ensure database and tables exist
        ensure_database_and_tables()
        
        # Use absolute path for database
        current_dir = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(current_dir, 'instance', 'sudhamrit.db')
        engine = create_engine(f"sqlite:///{db_path}")
        
        with engine.connect() as connection:
            # Find the user by email
            result = connection.execute(
                text("SELECT id, username, email, password FROM user WHERE email=:email"),
                {"email": email}
            ).fetchone()

            if not result:
                return "Invalid email or password."
            
            # Handle both Row object and tuple
            if hasattr(result, '_mapping'):
                # SQLAlchemy Row object
                user_id = result.id
                username = result.username
                user_email = result.email
                stored_hashed_password = result.password
            else:
                # Tuple
                user_id = result[0]
                username = result[1]
                user_email = result[2]
                stored_hashed_password = result[3]
            
            if bcrypt.checkpw(password.encode('utf-8'), stored_hashed_password.encode('utf-8')):
                return f"User login successful. User ID: {user_id}, Username: {username}, Email: {user_email}"
            else:
                return "Invalid email or password."
                
    except Exception as e:
        print(f"Database error in login_tool: {e}")
        return "There was an error with the login tool. Please try again later."
