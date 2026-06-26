from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import get_db

pengeluaran_bp = Blueprint('pengeluaran', __name__)

@pengeluaran_bp.route('/', methods=['GET'])
@jwt_required()
def get_pengeluaran():
    conn = get_db()
    bulan = request.args.get('bulan', '')
    query = '''
        SELECT pe.*, u.nama_lengkap as user_nama
        FROM pengeluaran pe LEFT JOIN users u ON pe.id_user=u.id WHERE 1=1
    '''
    params = []
    if bulan:
        query += " AND strftime('%Y-%m', pe.tanggal)=?"
        params.append(bulan)
    query += " ORDER BY pe.tanggal DESC"
    rows = conn.execute(query, params).fetchall()
    total = conn.execute(f"SELECT COALESCE(SUM(jumlah),0) FROM ({query.split('ORDER')[0]})", params).fetchone()[0]
    conn.close()
    return jsonify({'success': True, 'data': [dict(r) for r in rows], 'total': total})

@pengeluaran_bp.route('/', methods=['POST'])
@jwt_required()
def create_pengeluaran():
    user_id = get_jwt_identity()
    data = request.get_json()
    conn = get_db()
    try:
        conn.execute('''
            INSERT INTO pengeluaran (id_user, tanggal, kategori, keterangan, jumlah)
            VALUES (?,?,?,?,?)
        ''', (user_id, data['tanggal'], data.get('kategori','Operasional'), data.get('keterangan',''), data.get('jumlah',0)))
        conn.commit()
        return jsonify({'success': True, 'message': 'Pengeluaran berhasil dicatat'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400
    finally:
        conn.close()

@pengeluaran_bp.route('/<int:pe_id>', methods=['DELETE'])
@jwt_required()
def delete_pengeluaran(pe_id):
    conn = get_db()
    conn.execute('DELETE FROM pengeluaran WHERE id=?', (pe_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'Pengeluaran berhasil dihapus'})
