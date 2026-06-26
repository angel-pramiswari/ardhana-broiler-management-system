from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import get_db

pemasukan_bp = Blueprint('pemasukan', __name__)

@pemasukan_bp.route('/', methods=['GET'])
@jwt_required()
def get_pemasukan():
    conn = get_db()
    bulan = request.args.get('bulan', '')
    query = '''
        SELECT bm.*, p.nama as nama_produk, u.nama_lengkap as user_nama
        FROM barang_masuk bm
        LEFT JOIN produk p ON bm.id_produk=p.id
        LEFT JOIN users u ON bm.id_user=u.id
        WHERE 1=1
    '''
    params = []
    if bulan:
        query += " AND strftime('%Y-%m', bm.tanggal)=?"
        params.append(bulan)
    query += " ORDER BY bm.tanggal DESC, bm.created_at DESC"
    rows = conn.execute(query, params).fetchall()
    total = conn.execute(f"SELECT COALESCE(SUM(total),0) FROM ({query.split('ORDER')[0]})", params).fetchone()[0]
    conn.close()
    return jsonify({'success': True, 'data': [dict(r) for r in rows], 'total': total})

@pemasukan_bp.route('/', methods=['POST'])
@jwt_required()
def create_pemasukan():
    user_id = get_jwt_identity()
    data = request.get_json()
    conn = get_db()
    try:
        total = data.get('jumlah', 0) * data.get('harga_beli', 0)
        conn.execute('''
            INSERT INTO barang_masuk (id_user, id_produk, tanggal, jumlah, harga_beli, total, keterangan)
            VALUES (?,?,?,?,?,?,?)
        ''', (user_id, data['id_produk'], data['tanggal'], data.get('jumlah',0),
              data.get('harga_beli',0), total, data.get('keterangan','')))
        # Update stok
        conn.execute('''
            UPDATE stok SET jumlah_stok = jumlah_stok + ?, updated_at=CURRENT_TIMESTAMP
            WHERE id_produk=?
        ''', (data.get('jumlah',0), data['id_produk']))
        conn.commit()
        return jsonify({'success': True, 'message': 'Barang masuk berhasil dicatat'})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'message': str(e)}), 400
    finally:
        conn.close()

@pemasukan_bp.route('/<int:bm_id>', methods=['DELETE'])
@jwt_required()
def delete_pemasukan(bm_id):
    conn = get_db()
    try:
        bm = conn.execute('SELECT * FROM barang_masuk WHERE id=?', (bm_id,)).fetchone()
        if bm:
            conn.execute('UPDATE stok SET jumlah_stok = jumlah_stok - ? WHERE id_produk=?', (bm['jumlah'], bm['id_produk']))
        conn.execute('DELETE FROM barang_masuk WHERE id=?', (bm_id,))
        conn.commit()
        return jsonify({'success': True, 'message': 'Data berhasil dihapus'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400
    finally:
        conn.close()
