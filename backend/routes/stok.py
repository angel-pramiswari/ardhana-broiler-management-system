from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from database import get_db

stok_bp = Blueprint('stok', __name__)

@stok_bp.route('/', methods=['GET'])
@jwt_required()
def get_stok():
    conn = get_db()
    rows = conn.execute('''
        SELECT p.id, p.nama, p.satuan, p.harga_satuan, COALESCE(s.jumlah_stok,0) as jumlah_stok, s.updated_at
        FROM produk p LEFT JOIN stok s ON p.id=s.id_produk
        ORDER BY p.nama
    ''').fetchall()
    conn.close()
    return jsonify({'success': True, 'data': [dict(r) for r in rows]})

@stok_bp.route('/update', methods=['POST'])
@jwt_required()
def update_stok():
    data = request.get_json()
    conn = get_db()
    try:
        existing = conn.execute('SELECT id FROM stok WHERE id_produk=?', (data['id_produk'],)).fetchone()
        if existing:
            conn.execute(
                'UPDATE stok SET jumlah_stok=?, updated_at=CURRENT_TIMESTAMP WHERE id_produk=?',
                (data['jumlah_stok'], data['id_produk'])
            )
        else:
            conn.execute('INSERT INTO stok (id_produk, jumlah_stok) VALUES (?,?)', (data['id_produk'], data['jumlah_stok']))
        conn.commit()
        return jsonify({'success': True, 'message': 'Stok berhasil diperbarui'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400
    finally:
        conn.close()
