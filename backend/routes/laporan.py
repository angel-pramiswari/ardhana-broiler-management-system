from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from database import get_db

laporan_bp = Blueprint('laporan', __name__)

@laporan_bp.route('/penjualan', methods=['GET'])
@jwt_required()
def laporan_penjualan():
    conn = get_db()
    bulan = request.args.get('bulan', '')
    tahun = request.args.get('tahun', '2026')

    where = f"WHERE strftime('%Y', tanggal)='{tahun}'"
    if bulan:
        where = f"WHERE strftime('%Y-%m', tanggal)='{bulan}'"

    # Summary
    summary = conn.execute(f'''
        SELECT COUNT(*) as total_pesanan, COALESCE(SUM(total_harga),0) as total_omzet,
               COUNT(CASE WHEN status_pembayaran='lunas' THEN 1 END) as pesanan_lunas,
               COUNT(CASE WHEN status_pembayaran!='lunas' THEN 1 END) as pesanan_belum_lunas
        FROM pesanan {where}
    ''').fetchone()

    # By pelanggan
    by_pelanggan = conn.execute(f'''
        SELECT pl.nama, COUNT(p.id) as total_pesanan, SUM(p.total_harga) as total_omzet
        FROM pesanan p JOIN pelanggan pl ON p.id_pelanggan=pl.id
        {where}
        GROUP BY pl.id ORDER BY total_omzet DESC
    ''').fetchall()

    # By produk
    by_produk = conn.execute(f'''
        SELECT dp.nama_produk, SUM(dp.jumlah) as total_qty, SUM(dp.subtotal) as total_omzet
        FROM detail_pesanan dp JOIN pesanan p ON dp.id_pesanan=p.id
        {where}
        GROUP BY dp.nama_produk ORDER BY total_omzet DESC
    ''').fetchall()

    # By date (daily)
    by_date = conn.execute(f'''
        SELECT tanggal, COUNT(*) as total_pesanan, SUM(total_harga) as total_omzet
        FROM pesanan {where}
        GROUP BY tanggal ORDER BY tanggal
    ''').fetchall()

    conn.close()
    return jsonify({
        'success': True,
        'data': {
            'summary': dict(summary),
            'by_pelanggan': [dict(r) for r in by_pelanggan],
            'by_produk': [dict(r) for r in by_produk],
            'by_date': [dict(r) for r in by_date],
        }
    })
