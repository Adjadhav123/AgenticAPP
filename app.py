from flask import Flask, render_template, request, redirect, url_for, flash, session
from database_agents import agent
import asyncio
import os
import threading
from models import db, User
import sqlite3
import nest_asyncio


app = Flask(__name__)
app.secret_key = 'your-secret-key-here'


nest_asyncio.apply()

instance_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance')
database_path = os.path.join(instance_dir, 'sudhamrit.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{database_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)


loop = asyncio.new_event_loop()


def start_loop(loop):
    """Run a background event loop forever."""
    asyncio.set_event_loop(loop)
    loop.run_forever()



threading.Thread(target=start_loop, args=(loop,), daemon=True).start()


@app.route('/')
def home():
    """Home page with natural language query interface"""
    return render_template('register.html')


@app.route('/process_query', methods=['POST'])
def process_query():
    """Process natural language query through LangGraph agent"""
    user_query = request.form.get('query')

    if not user_query:
        flash('Please enter a query', 'error')
        return redirect(url_for('home'))

    async def agent_task():
        """Async task to handle the agent response."""
        response = await agent.ainvoke({
            "messages": [
                {"role": "user", "content": user_query}
            ]
        })
        return response

    try:
        
        future = asyncio.run_coroutine_threadsafe(agent_task(), loop)
        response = future.result(timeout=30)  

        result_message = response["messages"][-1].content

        
        if "registered successfully" in result_message.lower():
            flash('Registration successful! Please login below.', 'success')
            return redirect(url_for('login'))

        elif "login successful" in result_message.lower():
            try:
                if "User ID:" in result_message and "Username:" in result_message and "Email:" in result_message:
                    parts = result_message.split(", ")
                    user_id = parts[0].split("User ID: ")[1]
                    username = parts[1].split("Username: ")[1]
                    email = parts[2].split("Email: ")[1]
                else:
                    user_id = 1
                    username = 'User'
                    email = 'user@example.com'

                session['user_id'] = int(user_id)
                session['username'] = username
                session['email'] = email

            except Exception as e:
                print(f"Error parsing login response: {e}")
                session['user_id'] = 1
                session['username'] = 'User'
                session['email'] = 'user@example.com'

            flash('Login successful! Welcome!', 'success')
            return redirect(url_for('dashboard'))

        else:
            flash(result_message, 'info')
            return redirect(url_for('home'))

    except asyncio.TimeoutError:
        flash("The request took too long. Please try again.", "error")
        return redirect(url_for('home'))

    except Exception as e:
        print(f"Error in process_query: {e}")
        flash("There was an error processing your request. Please try again.", "error")
        return redirect(url_for('home'))


@app.route('/login')
def login():
    """Login page"""
    return render_template('login.html')


@app.route('/dashboard')
def dashboard():
    """Dashboard after login"""
    if 'username' not in session:
        flash('Please login to access the dashboard', 'warning')
        return redirect(url_for('login'))

    user = {
        'username': session.get('username', 'Guest User'),
        'email': session.get('email', 'user@example.com'),
        'user_id': session.get('user_id', 1)
    }

    return render_template('dashboard.html', user=user)


@app.route('/products')
def products():
    """Products page"""
    return render_template('products.html')


@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    flash('You have been logged out successfully', 'success')
    return redirect(url_for('home'))



if __name__ == '__main__':
    os.makedirs(instance_dir, exist_ok=True)

    try:
        with app.app_context():
            db_path = os.path.join(instance_dir, 'sudhamrit.db')
            print(f"Database will be created at: {db_path}")

            try:
                conn = sqlite3.connect(db_path)
                conn.close()
                db.create_all()
                print("Database tables created successfully!")
            except Exception as db_error:
                print(f"Database creation error: {db_error}")
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS user (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username VARCHAR(80) UNIQUE NOT NULL,
                        email VARCHAR(120) UNIQUE NOT NULL,
                        password VARCHAR(120) NOT NULL
                    )
                ''')
                conn.commit()
                conn.close()
                print("Database created manually with SQLite!")

    except Exception as e:
        print(f"Warning: Could not create database tables: {e}")

    app.run(debug=True, use_reloader=False)
