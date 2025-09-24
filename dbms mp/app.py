from flask import Flask, render_template, request, redirect, url_for, flash, session
import hashlib
import sqlite3

app = Flask(__name__)
app.secret_key = 'your_super_secret_key' # Change this for a real application
DATABASE = 'voting.db'

# --- Helper Functions ---
def get_db_connection():
    """Establishes a connection to the database."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row # This allows accessing columns by name
    return conn

def hash_password(password):
    """Hashes the password using SHA-256 for security."""
    return hashlib.sha256(password.encode()).hexdigest()

# --- Main Routes ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        voter_id = request.form['voter_id']
        password = request.form['password']
        hashed_pass = hash_password(password)

        conn = get_db_connection()
        try:
            # SQL: Insert the new user into the users table
            conn.execute('INSERT INTO users (voter_id, password_hash) VALUES (?, ?)', (voter_id, hashed_pass))
            conn.commit()
            flash('✅ Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('❌ Voter ID already exists. Please choose another one.', 'error')
        finally:
            conn.close()
            
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        voter_id = request.form['voter_id']
        password = request.form['password']
        hashed_pass = hash_password(password)

        conn = get_db_connection()
        # SQL: Fetch the user from the database
        user = conn.execute('SELECT * FROM users WHERE voter_id = ? AND password_hash = ?', (voter_id, hashed_pass)).fetchone()
        conn.close()

        if user:
            if user['has_voted']:
                flash('⚠️ You have already voted.', 'warning')
                return redirect(url_for('results'))
            
            session['voter_id'] = user['voter_id'] # Store user in session to remember they are logged in
            flash('✅ Login successful!', 'success')
            return redirect(url_for('vote'))
        else:
            flash('❌ Invalid Voter ID or password.', 'error')

    return render_template('login.html')

@app.route('/vote', methods=['GET', 'POST'])
def vote():
    if 'voter_id' not in session: # Protect this page from non-logged-in users
        return redirect(url_for('login'))

    conn = get_db_connection()
    if request.method == 'POST':
        candidate_name = request.form['candidate']
        voter_id = session['voter_id']

        # SQL: Update the user's status to show they have voted
        conn.execute('UPDATE users SET has_voted = 1 WHERE voter_id = ?', (voter_id,))
        conn.commit()
        
        # Also, log the vote itself in a simple text file for easy counting
        with open('votes.log', 'a') as f:
            f.write(candidate_name + '\n')
        
        conn.close()
        
        flash(f'🗳️ Thank you! Your vote for {candidate_name} has been recorded.', 'success')
        session.pop('voter_id', None) # Log user out after voting to ensure security
        
        # --- THIS IS THE CHANGED LINE ---
        return redirect(url_for('index')) # Redirect to the home page instead of results
    
    # GET request: Fetch candidates from DB to display on the page
    candidates_cursor = conn.execute('SELECT name FROM candidates').fetchall()
    candidates = [row['name'] for row in candidates_cursor]
    conn.close()
    
    return render_template('vote.html', candidates=candidates)

@app.route('/results')
def results():
    """Tabulates and displays the election results from the log file."""
    vote_counts = {}
    try:
        with open('votes.log', 'r') as f:
            for line in f:
                candidate = line.strip()
                vote_counts[candidate] = vote_counts.get(candidate, 0) + 1
    except FileNotFoundError: # Handle case where no one has voted yet
        pass

    sorted_results = sorted(vote_counts.items(), key=lambda item: item[1], reverse=True)
    return render_template('results.html', results=sorted_results, vote_counts=vote_counts)

@app.route('/logout')
def logout():
    session.pop('voter_id', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)