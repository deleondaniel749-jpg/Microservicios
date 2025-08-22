# users_service/app.py
import sqlite3
from flask import Flask, jsonify, request

app = Flask(__name__)
DATABASE = 'users.db'

def init_db():
    """Inicializa la base de datos de usuarios."""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE
        );
    ''')
    conn.commit()
    conn.close()

@app.route('/users', methods=['POST'])
def create_user():
    """Crea un nuevo usuario."""
    try:
        data = request.json
        username = data.get('username')
        email = data.get('email')

        if not username or not email:
            return jsonify({'error': 'Username y email son requeridos'}), 400

        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (username, email) VALUES (?, ?);", (username, email))
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()

        return jsonify({'message': 'Usuario creado', 'user_id': user_id}), 201
    except sqlite3.IntegrityError:
        return jsonify({'error': 'El usuario o email ya existe'}), 409
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Obtiene los detalles de un usuario por su ID."""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, email FROM users WHERE id = ?;", (user_id,))
    user = cursor.fetchone()
    conn.close()

    if user:
        return jsonify({'id': user[0], 'username': user[1], 'email': user[2]}), 200
    return jsonify({'error': 'Usuario no encontrado'}), 404

@app.route('/users', methods=['GET'])
def get_all_users():
    """Obtiene todos los usuarios."""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, email FROM users;")
    users = [{'id': row[0], 'username': row[1], 'email': row[2]} for row in cursor.fetchall()]
    conn.close()
    return jsonify(users), 200

if __name__ == '__main__':
    init_db()
    app.run(port=5001, debug=True)
