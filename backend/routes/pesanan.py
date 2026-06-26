from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import get_db
from datetime import date

pesanan_bp = Blueprint('pesanan', __name__)

def generate_order_id(conn, tanggal):
    date_key = tanggal.replace('-', '')
    count = conn.execute(
        "SELECT COUNT(*) FROM pesanan WHERE tanggal=?", (tanggal,)
    ).fetchone()[0]
    return f"ORD{date_key}{count+1:02d}"

@pesanan_bp.route('/', methods=['GET'])
@jwt_required()
def get_pesanan():
    conn = get_db()
    search = request.args.get('search', '')
    bulan = request.args.get('bulan', '')
    status = request.args.get('status', '')
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))
    offset = (page - 1) * per_page

    query = '''
        SELECT p.id, pl.nama as pelanggan, pl.id as id_pelanggan,
               p.tanggal, p.total_harga, p.status_pembayaran, p.catatan,
               p.created_at
        FROM pesanan p
        JOIN pelanggan pl ON p.id_pelanggan = pl.id
        WHERE 1=1
    '''
    params = []

    if search:
        query += " AND (pl.nama LIKE ? OR p.id LIKE ?)"
        params += [f'%{search}%', f'%{search}%']
    if bulan:
        query += " AND strftime('%Y-%m', p.tanggal) = ?"
        params.append(bulan)
    if status:
        query += " AND p.status_pembayaran = ?"
        params.append(status)

    total = conn.execute(f"SELECT COUNT(*) FROM ({query})", params).fetchone()[0]
    query += " ORDER BY p.tanggal DESC, p.created_at DESC LIMIT ? OFFSET ?"
    params += [per_page, offset]

    rows = conn.execute(query, params).fetchall()
    conn.close()

    return jsonify({
        'success': True,
        'data': [dict(r) for r in rows],
        'total': total,
        'page': page,
        'per_page': per_page,
        'total_pages': (total + per_page - 1) // per_page
    })

@pesanan_bp.route('/<order_id>', methods=['GET'])
@jwt_required()
def get_pesanan_detail(order_id):
    conn = get_db()
    pesanan = conn.execute('''
        SELECT p.*, pl.nama as pelanggan_nama, pl.alamat as pelanggan_alamat
        FROM pesanan p JOIN pelanggan pl ON p.id_pelanggan = pl.id
        WHERE p.id = ?
    ''', (order_id,)).fetchone()

    if not pesanan:
        conn.close()
        return jsonify({'success': False, 'message': 'Pesanan tidak ditemukan'}), 404

    detail = conn.execute(
        'SELECT * FROM detail_pesanan WHERE id_pesanan = ?', (order_id,)
    ).fetchall()

    conn.close()
    return jsonify({
        'success': True,
        'data': {**dict(pesanan), 'detail': [dict(d) for d in detail]}
    })

@pesanan_bp.route('/', methods=['POST'])
@jwt_required()
def create_pesanan():
    user_id = get_jwt_identity()
    data = request.get_json()

    if not data.get('id_pelanggan') or not data.get('tanggal') or not data.get('items'):
        return jsonify({'success': False, 'message': 'Data tidak lengkap'}), 400

    conn = get_db()
    try:
        order_id = generate_order_id(conn, data['tanggal'])
        total = sum(item['jumlah'] * item['harga_satuan'] for item in data['items'])

        conn.execute('''
            INSERT INTO pesanan (id, id_pelanggan, id_user, tanggal, total_harga, status_pembayaran, catatan)
            VALUES (?,?,?,?,?,?,?)
        ''', (order_id, data['id_pelanggan'], user_id, data['tanggal'], total,
              data.get('status_pembayaran', 'belum_lunas'), data.get('catatan', '')))

        for item in data['items']:
            conn.execute('''
                INSERT INTO detail_pesanan (id_pesanan, id_produk, nama_produk, jumlah, harga_satuan, subtotal)
                VALUES (?,?,?,?,?,?)
            ''', (order_id, item['id_produk'], item['nama_produk'],
                  item['jumlah'], item['harga_satuan'], item['jumlah'] * item['harga_satuan']))

        # Auto-insert pembayaran if lunas
        if data.get('status_pembayaran') == 'lunas':
            conn.execute('''
                INSERT INTO pembayaran (id_pesanan, tanggal_bayar, jumlah_bayar, metode, status)
                VALUES (?,?,?,?,?)
            ''', (order_id, data['tanggal'], total, data.get('metode_bayar', 'transfer'), 'lunas'))

        conn.commit()
        return jsonify({'success': True, 'message': 'Pesanan berhasil ditambahkan', 'id': order_id})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        conn.close()

@pesanan_bp.route('/<order_id>', methods=['PUT'])
@jwt_required()
def update_pesanan(order_id):
    data = request.get_json()
    conn = get_db()
    try:
        # Update header
        if 'status_pembayaran' in data:
            conn.execute(
                'UPDATE pesanan SET status_pembayaran=?, catatan=? WHERE id=?',
                (data['status_pembayaran'], data.get('catatan',''), order_id)
            )
            # Update or insert pembayaran record
            if data['status_pembayaran'] == 'lunas':
                existing = conn.execute('SELECT id FROM pembayaran WHERE id_pesanan=?', (order_id,)).fetchone()
                pesanan = conn.execute('SELECT * FROM pesanan WHERE id=?', (order_id,)).fetchone()
                if not existing:
                    conn.execute('''
                        INSERT INTO pembayaran (id_pesanan, tanggal_bayar, jumlah_bayar, metode, status)
                        VALUES (?,?,?,?,?)
                    ''', (order_id, date.today().isoformat(), pesanan['total_harga'], 'transfer', 'lunas'))
                else:
                    conn.execute('UPDATE pembayaran SET status=? WHERE id_pesanan=?', ('lunas', order_id))

        # Update items if provided
        if 'items' in data and data['items']:
            conn.execute('DELETE FROM detail_pesanan WHERE id_pesanan=?', (order_id,))
            total = 0
            for item in data['items']:
                subtotal = item['jumlah'] * item['harga_satuan']
                total += subtotal
                conn.execute('''
                    INSERT INTO detail_pesanan (id_pesanan, id_produk, nama_produk, jumlah, harga_satuan, subtotal)
                    VALUES (?,?,?,?,?,?)
                ''', (order_id, item['id_produk'], item['nama_produk'],
                      item['jumlah'], item['harga_satuan'], subtotal))
            conn.execute('UPDATE pesanan SET total_harga=? WHERE id=?', (total, order_id))

        conn.commit()
        return jsonify({'success': True, 'message': 'Pesanan berhasil diperbarui'})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        conn.close()

@pesanan_bp.route('/<order_id>', methods=['DELETE'])
@jwt_required()
def delete_pesanan(order_id):
    conn = get_db()
    try:
        conn.execute('DELETE FROM detail_pesanan WHERE id_pesanan=?', (order_id,))
        conn.execute('DELETE FROM pembayaran WHERE id_pesanan=?', (order_id,))
        conn.execute('DELETE FROM pesanan WHERE id=?', (order_id,))
        conn.commit()
        return jsonify({'success': True, 'message': 'Pesanan berhasil dihapus'})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        conn.close()
