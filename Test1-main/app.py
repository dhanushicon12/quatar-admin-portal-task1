from flask import Flask, request, jsonify, session, send_from_directory
import sqlite3
import os
import uuid
import datetime

app = Flask(__name__, static_folder='sky')
app.secret_key = 'super_secret_key'
DB_FILE = 'admin.db'

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS opportunity (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admin_id INTEGER,
            name TEXT,
            duration TEXT,
            start_date TEXT,
            description TEXT,
            skills TEXT,
            category TEXT,
            future_opportunities TEXT,
            max_applicants TEXT,
            FOREIGN KEY(admin_id) REFERENCES admin(id)
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS password_reset (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT,
            token TEXT,
            expires_at DATETIME
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS collaborator (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admin_id INTEGER,
            name TEXT,
            email TEXT,
            role TEXT,
            courses_submitted INTEGER DEFAULT 0,
            status TEXT,
            FOREIGN KEY(admin_id) REFERENCES admin(id)
        )
    ''')
    conn.commit()
    conn.close()

init_db()

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    return send_from_directory('sky', 'admin.html')

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('sky', filename)

@app.route('/api/signup', methods=['POST'])
def signup():
    data = request.json
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT * FROM admin WHERE email = ?', (email,))
    if c.fetchone():
        conn.close()
        return jsonify({'error': 'Account already exists'}), 400
        
    c.execute('INSERT INTO admin (name, email, password) VALUES (?, ?, ?)', (name, email, password))
    conn.commit()
    conn.close()
    return jsonify({'success': True}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    remember = data.get('rememberMe', False)
    
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT * FROM admin WHERE email = ? AND password = ?', (email, password))
    user = c.fetchone()
    conn.close()
    
    if user:
        session.permanent = remember
        if not remember:
            app.permanent_session_lifetime = datetime.timedelta(minutes=60)
        else:
            app.permanent_session_lifetime = datetime.timedelta(days=30)
            
        session['admin_id'] = user['id']
        session['email'] = user['email']
        session['name'] = user['name']
        return jsonify({'success': True, 'email': user['email']})
    else:
        return jsonify({'error': 'Invalid email or password'}), 401

@app.route('/api/forgot-password', methods=['POST'])
def forgot_password():
    data = request.json
    email = data.get('email')
    
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT * FROM admin WHERE email = ?', (email,))
    user = c.fetchone()
    
    if user:
        reset_token = str(uuid.uuid4())
        expires_at = datetime.datetime.now() + datetime.timedelta(hours=1)
        c.execute('INSERT INTO password_reset (email, token, expires_at) VALUES (?, ?, ?)', 
                  (email, reset_token, expires_at))
        conn.commit()
        # Log it internally
        print(f"Reset link generated for {email}: /reset-password?token={reset_token}")
        
    conn.close()
    # Always return success to prevent email enumeration
    return jsonify({'success': True})

@app.route('/reset-password', methods=['GET'])
def reset_password():
    token = request.args.get('token')
    if not token:
        return "Invalid or missing token", 400
        
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT * FROM password_reset WHERE token = ?', (token,))
    reset_entry = c.fetchone()
    conn.close()
    
    if not reset_entry:
        return "Invalid token", 400
        
    expires_at = datetime.datetime.strptime(reset_entry['expires_at'], "%Y-%m-%d %H:%M:%S.%f")
    if datetime.datetime.now() > expires_at:
        return "Reset link expired", 400
        
    return "Valid reset link! Please enter your new password.", 200

@app.route('/api/check_session', methods=['GET'])
def check_session():
    if 'admin_id' in session:
        return jsonify({'loggedIn': True, 'email': session['email'], 'name': session['name']})
    return jsonify({'loggedIn': False}), 401

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True})

@app.route('/api/opportunities', methods=['GET', 'POST'])
def handle_opportunities():
    if 'admin_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
        
    admin_id = session['admin_id']
    conn = get_db()
    c = conn.cursor()
    
    if request.method == 'GET':
        c.execute('SELECT * FROM opportunity WHERE admin_id = ? ORDER BY id DESC', (admin_id,))
        rows = c.fetchall()
        opps = [dict(row) for row in rows]
        conn.close()
        return jsonify(opps)
        
    if request.method == 'POST':
        data = request.json
        c.execute('''
            INSERT INTO opportunity 
            (admin_id, name, duration, start_date, description, skills, category, future_opportunities, max_applicants) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            admin_id, 
            data.get('name'), 
            data.get('duration'), 
            data.get('startDate'), 
            data.get('description'), 
            data.get('skills'), 
            data.get('category'), 
            data.get('futureOpportunities'), 
            data.get('maxApplicants')
        ))
        conn.commit()
        opp_id = c.lastrowid
        c.execute('SELECT * FROM opportunity WHERE id = ?', (opp_id,))
        opp = dict(c.fetchone())
        conn.close()
        return jsonify(opp), 201

@app.route('/api/opportunities/<int:opp_id>', methods=['PUT', 'DELETE'])
def update_delete_opportunity(opp_id):
    if 'admin_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
        
    admin_id = session['admin_id']
    conn = get_db()
    c = conn.cursor()
    
    c.execute('SELECT * FROM opportunity WHERE id = ? AND admin_id = ?', (opp_id, admin_id))
    opp = c.fetchone()
    if not opp:
        conn.close()
        return jsonify({'error': 'Not found or unauthorized'}), 404
        
    if request.method == 'DELETE':
        c.execute('DELETE FROM opportunity WHERE id = ?', (opp_id,))
        conn.commit()
        conn.close()
        return jsonify({'success': True})
        
    if request.method == 'PUT':
        data = request.json
        c.execute('''
            UPDATE opportunity SET 
            name = ?, duration = ?, start_date = ?, description = ?, 
            skills = ?, category = ?, future_opportunities = ?, max_applicants = ?
            WHERE id = ?
        ''', (
            data.get('name'), 
            data.get('duration'), 
            data.get('startDate'), 
            data.get('description'), 
            data.get('skills'), 
            data.get('category'), 
            data.get('futureOpportunities'), 
            data.get('maxApplicants'),
            opp_id
        ))
        conn.commit()
        c.execute('SELECT * FROM opportunity WHERE id = ?', (opp_id,))
        updated_opp = dict(c.fetchone())
        conn.close()
        return jsonify(updated_opp)

@app.route('/api/collaborators', methods=['GET', 'POST'])
def handle_collaborators():
    if 'admin_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
        
    admin_id = session['admin_id']
    conn = get_db()
    c = conn.cursor()
    
    if request.method == 'GET':
        c.execute('SELECT * FROM collaborator WHERE admin_id = ? ORDER BY id DESC', (admin_id,))
        rows = c.fetchall()
        collabs = [dict(row) for row in rows]
        conn.close()
        return jsonify(collabs)
        
    if request.method == 'POST':
        data = request.json
        c.execute('''
            INSERT INTO collaborator 
            (admin_id, name, email, role, status) 
            VALUES (?, ?, ?, ?, ?)
        ''', (
            admin_id, 
            data.get('name'), 
            data.get('email'), 
            data.get('role'), 
            data.get('status')
        ))
        conn.commit()
        collab_id = c.lastrowid
        c.execute('SELECT * FROM collaborator WHERE id = ?', (collab_id,))
        collab = dict(c.fetchone())
        conn.close()
        return jsonify(collab), 201

@app.route('/api/collaborators/<int:collab_id>', methods=['PUT', 'DELETE'])
def update_delete_collaborator(collab_id):
    if 'admin_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
        
    admin_id = session['admin_id']
    conn = get_db()
    c = conn.cursor()
    
    c.execute('SELECT * FROM collaborator WHERE id = ? AND admin_id = ?', (collab_id, admin_id))
    collab = c.fetchone()
    if not collab:
        conn.close()
        return jsonify({'error': 'Not found or unauthorized'}), 404
        
    if request.method == 'DELETE':
        c.execute('DELETE FROM collaborator WHERE id = ?', (collab_id,))
        conn.commit()
        conn.close()
        return jsonify({'success': True})
        
    if request.method == 'PUT':
        data = request.json
        c.execute('''
            UPDATE collaborator SET 
            name = ?, email = ?, role = ?, status = ?
            WHERE id = ?
        ''', (
            data.get('name'), 
            data.get('email'), 
            data.get('role'), 
            data.get('status'), 
            collab_id
        ))
        conn.commit()
        c.execute('SELECT * FROM collaborator WHERE id = ?', (collab_id,))
        updated_collab = dict(c.fetchone())
        conn.close()
        return jsonify(updated_collab)

@app.route('/api/collaborators/<int:collab_id>/approve_course', methods=['POST'])
def approve_collab_course(collab_id):
    if 'admin_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
        
    admin_id = session['admin_id']
    conn = get_db()
    c = conn.cursor()
    
    c.execute('SELECT * FROM collaborator WHERE id = ? AND admin_id = ?', (collab_id, admin_id))
    collab = c.fetchone()
    if not collab:
        conn.close()
        return jsonify({'error': 'Not found or unauthorized'}), 404
        
    c.execute('UPDATE collaborator SET courses_submitted = courses_submitted + 1 WHERE id = ?', (collab_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
