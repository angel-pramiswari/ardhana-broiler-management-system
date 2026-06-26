from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from database import get_db

pelanggan_bp = Blueprint('pelanggan', __name__)

@pelanggan_bp.route('/', methods=['GET'])
@jwt_required()
def get_pelanggan():
    conn = get_db()
    search = request.args.get('search', '')
    if search:
        rows = conn.execute(
            'SELECT * FROM pelanggan WHERE nama LIKE ? OR alamat LIKE ? ORDER BY nama',
            (f'%{search}%', f'%{search}%')
        ).fetchall()
    else:
        rows = conn.execute('SELECT * FROM pelanggan ORDER BY nama').fetchall()
    conn.close()
    return jsonify({'success': True, 'data': [dict(r) for r in rows]})

@pelanggan_bp.route('/<plg_id>', methods=['GET'])
@jwt_required()
def get_pelanggan_detail(plg_id):
    conn = get_db()
    plg = conn.execute('SELECT * FROM pelanggan WHERE id=?', (plg_id,)).fetchone()
    if not plg:
        conn.close()
        return jsonify({'success': False, 'message': 'Pelanggan tidak ditemukan'}), 404
    # History pesanan
    history = conn.execute('''
        SELECT id, tanggal, total_harga, status_pembayaran FROM pesanan
        WHERE id_pelanggan=? ORDER BY tanggal DESC LIMIT 20
    ''', (plg_id,)).fetchall()
    total_belanja = conn.execute('SELECT COALESCE(SUM(total_harga),0) FROM pesanan WHERE id_pelanggan=?', (plg_id,)).fetchone()[0]
    conn.close()
    return jsonify({
        'success': True,
        'data': {**dict(plg), 'history': [dict(h) for h in history], 'total_belanja': total_belanja}
    })

@pelanggan_bp.route('/', methods=['POST'])
@jwt_required()
def create_pelanggan():
    data = request.get_json()
    conn = get_db()
    try:
        count = conn.execute('SELECT COUNT(*) FROM pelanggan').fetchone()[0]
        new_id = f"PLG{count+1:03d}"
        conn.execute(
            'INSERT INTO pelanggan (id, nama, alamat, no_telepon) VALUES (?,?,?,?)',
            (new_id, data['nama'], data.get('alamat',''), data.get('no_telepon',''))
        )
        conn.commit()
        return jsonify({'success': True, 'message': 'Pelanggan berhasil ditambahkan', 'id': new_id})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400
    finally:
        conn.close()

@pelanggan_bp.route('/<plg_id>', methods=['PUT'])
@jwt_required()
def update_pelanggan(plg_id):
    data = request.get_json()
    conn = get_db()
    try:
        conn.execute(
            'UPDATE pelanggan SET nama=?, alamat=?, no_telepon=? WHERE id=?',
            (data['nama'], data.get('alamat',''), data.get('no_telepon',''), plg_id)
        )
        conn.commit()
        return jsonify({'success': True, 'message': 'Pelanggan berhasil diperbarui'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400
    finally:
        conn.close()

@pelanggan_bp.route('/<plg_id>', methods=['DELETE'])
@jwt_required()
def delete_pelanggan(plg_id):
    conn = get_db()
    try:
        conn.execute('DELETE FROM pelanggan WHERE id=?', (plg_id,))
        conn.commit()
        return jsonify({'success': True, 'message': 'Pelanggan berhasil dihapus'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400
    finally:
        conn.close()
