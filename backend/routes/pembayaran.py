from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from database import get_db

pembayaran_bp = Blueprint('pembayaran', __name__)

@pembayaran_bp.route('/', methods=['GET'])
@jwt_required()
def get_pembayaran():
    conn = get_db()
    status = request.args.get('status', '')
    bulan = request.args.get('bulan', '')
    query = '''
        SELECT pb.*, pl.nama as pelanggan, p.tanggal as tanggal_pesanan, p.total_harga
        FROM pembayaran pb
        JOIN pesanan p ON pb.id_pesanan=p.id
        JOIN pelanggan pl ON p.id_pelanggan=pl.id
        WHERE 1=1
    '''
    params = []
    if status:
        query += " AND pb.status=?"
        params.append(status)
    if bulan:
        query += " AND strftime('%Y-%m', pb.tanggal_bayar)=?"
        params.append(bulan)
    query += " ORDER BY pb.created_at DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return jsonify({'success': True, 'data': [dict(r) for r in rows]})

@pembayaran_bp.route('/update-status', methods=['POST'])
@jwt_required()
def update_status():
    data = request.get_json()
    conn = get_db()
    try:
        conn.execute(
            'UPDATE pembayaran SET status=?, metode=? WHERE id_pesanan=?',
            (data['status'], data.get('metode','transfer'), data['id_pesanan'])
        )
        conn.execute(
            'UPDATE pesanan SET status_pembayaran=? WHERE id=?',
            (data['status'], data['id_pesanan'])
        )
        conn.commit()
        return jsonify({'success': True, 'message': 'Status pembayaran berhasil diperbarui'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400
    finally:
        conn.close()
