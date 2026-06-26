from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import get_db

produk_bp = Blueprint('produk', __name__)

@produk_bp.route('/', methods=['GET'])
@jwt_required()
def get_produk():
    conn = get_db()
    rows = conn.execute('''
        SELECT p.*, COALESCE(s.jumlah_stok,0) as jumlah_stok
        FROM produk p LEFT JOIN stok s ON p.id=s.id_produk
        ORDER BY p.nama
    ''').fetchall()
    conn.close()
    return jsonify({'success': True, 'data': [dict(r) for r in rows]})

@produk_bp.route('/', methods=['POST'])
@jwt_required()
def create_produk():
    data = request.get_json()
    conn = get_db()
    try:
        count = conn.execute('SELECT COUNT(*) FROM produk').fetchone()[0]
        new_id = f"PRD{count+1:03d}"
        conn.execute(
            'INSERT INTO produk (id, nama, satuan, harga_satuan) VALUES (?,?,?,?)',
            (new_id, data['nama'], data.get('satuan','Kg'), data.get('harga_satuan',0))
        )
        conn.execute('INSERT INTO stok (id_produk, jumlah_stok) VALUES (?,?)', (new_id, 0))
        conn.commit()
        return jsonify({'success': True, 'message': 'Produk berhasil ditambahkan', 'id': new_id})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400
    finally:
        conn.close()

@produk_bp.route('/<prd_id>', methods=['PUT'])
@jwt_required()
def update_produk(prd_id):
    data = request.get_json()
    conn = get_db()
    try:
        conn.execute(
            'UPDATE produk SET nama=?, satuan=?, harga_satuan=? WHERE id=?',
            (data['nama'], data.get('satuan','Kg'), data.get('harga_satuan',0), prd_id)
        )
        conn.commit()
        return jsonify({'success': True, 'message': 'Produk berhasil diperbarui'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400
    finally:
        conn.close()

@produk_bp.route('/<prd_id>', methods=['DELETE'])
@jwt_required()
def delete_produk(prd_id):
    conn = get_db()
    try:
        conn.execute('DELETE FROM stok WHERE id_produk=?', (prd_id,))
        conn.execute('DELETE FROM produk WHERE id=?', (prd_id,))
        conn.commit()
        return jsonify({'success': True, 'message': 'Produk berhasil dihapus'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400
    finally:
        conn.close()
