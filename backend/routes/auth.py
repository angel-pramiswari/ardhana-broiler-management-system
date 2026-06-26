from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from database import get_db
import hashlib

auth_bp = Blueprint('auth', __name__)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'Data tidak valid'}), 400

    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username or not password:
        return jsonify({'success': False, 'message': 'Username dan password wajib diisi'}), 400

    conn = get_db()
    user = conn.execute(
        'SELECT * FROM users WHERE username = ?', (username,)
    ).fetchone()
    conn.close()

    if not user or user['password'] != hash_password(password):
        return jsonify({'success': False, 'message': 'Username atau password salah'}), 401

    token = create_access_token(identity=str(user['id']))
    return jsonify({
        'success': True,
        'token': token,
        'user': {
            'id': user['id'],
            'username': user['username'],
            'nama_lengkap': user['nama_lengkap'],
            'role': user['role']
        }
    })

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def me():
    user_id = get_jwt_identity()
    conn = get_db()
    user = conn.execute('SELECT id, username, nama_lengkap, role FROM users WHERE id = ?', (user_id,)).fetchone()
    conn.close()
    if not user:
        return jsonify({'success': False, 'message': 'User tidak ditemukan'}), 404
    return jsonify({'success': True, 'user': dict(user)})

@auth_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    conn = get_db()
    users = conn.execute('SELECT id, username, nama_lengkap, role, created_at FROM users').fetchall()
    conn.close()
    return jsonify({'success': True, 'data': [dict(u) for u in users]})

@auth_bp.route('/users', methods=['POST'])
@jwt_required()
def create_user():
    data = request.get_json()
    conn = get_db()
    try:
        conn.execute(
            'INSERT INTO users (username, password, nama_lengkap, role) VALUES (?,?,?,?)',
            (data['username'], hash_password(data['password']), data.get('nama_lengkap',''), data.get('role','staff'))
        )
        conn.commit()
        return jsonify({'success': True, 'message': 'User berhasil ditambahkan'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400
    finally:
        conn.close()

@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    user_id = get_jwt_identity()
    data = request.get_json()
    old_pw = hash_password(data.get('old_password',''))
    conn = get_db()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    if not user or user['password'] != old_pw:
        conn.close()
        return jsonify({'success': False, 'message': 'Password lama salah'}), 400
    conn.execute('UPDATE users SET password = ? WHERE id = ?', (hash_password(data['new_password']), user_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'Password berhasil diubah'})
