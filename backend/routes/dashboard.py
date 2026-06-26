from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from database import get_db

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/', methods=['GET'])
@jwt_required()
def get_dashboard():
    conn = get_db()
    c = conn.cursor()

    # Total omzet all time
    total_omzet = c.execute('SELECT COALESCE(SUM(total_harga),0) FROM pesanan').fetchone()[0]

    # Total pesanan
    total_pesanan = c.execute('SELECT COUNT(*) FROM pesanan').fetchone()[0]

    # Total pelanggan
    total_pelanggan = c.execute('SELECT COUNT(*) FROM pelanggan').fetchone()[0]

    # Status pembayaran
    lunas = c.execute("SELECT COUNT(*) FROM pesanan WHERE status_pembayaran='lunas'").fetchone()[0]
    belum_lunas = c.execute("SELECT COUNT(*) FROM pesanan WHERE status_pembayaran!='lunas'").fetchone()[0]
    total_lunas_nominal = c.execute("SELECT COALESCE(SUM(total_harga),0) FROM pesanan WHERE status_pembayaran='lunas'").fetchone()[0]

    # Produk terlaris
    top_produk = c.execute('''
        SELECT dp.nama_produk, SUM(dp.jumlah) as total_qty, SUM(dp.subtotal) as total_omzet
        FROM detail_pesanan dp
        GROUP BY dp.nama_produk
        ORDER BY total_qty DESC
        LIMIT 5
    ''').fetchall()

    # Order terbaru
    recent_orders = c.execute('''
        SELECT p.id, pl.nama as pelanggan, p.tanggal, p.total_harga, p.status_pembayaran
        FROM pesanan p
        JOIN pelanggan pl ON p.id_pelanggan = pl.id
        ORDER BY p.tanggal DESC, p.created_at DESC
        LIMIT 10
    ''').fetchall()

    # Omzet per bulan (last 6 months)
    monthly = c.execute('''
        SELECT strftime('%Y-%m', tanggal) as bulan,
               COUNT(*) as jumlah_pesanan,
               COALESCE(SUM(total_harga),0) as total_omzet
        FROM pesanan
        GROUP BY bulan
        ORDER BY bulan DESC
        LIMIT 6
    ''').fetchall()

    # Omzet April vs Mei
    april_omzet = c.execute("SELECT COALESCE(SUM(total_harga),0) FROM pesanan WHERE strftime('%Y-%m', tanggal)='2026-04'").fetchone()[0]
    mei_omzet = c.execute("SELECT COALESCE(SUM(total_harga),0) FROM pesanan WHERE strftime('%Y-%m', tanggal)='2026-05'").fetchone()[0]
    april_count = c.execute("SELECT COUNT(*) FROM pesanan WHERE strftime('%Y-%m', tanggal)='2026-04'").fetchone()[0]
    mei_count = c.execute("SELECT COUNT(*) FROM pesanan WHERE strftime('%Y-%m', tanggal)='2026-05'").fetchone()[0]

    # Top pelanggan
    top_pelanggan = c.execute('''
        SELECT pl.nama, COUNT(p.id) as total_pesanan, SUM(p.total_harga) as total_belanja
        FROM pesanan p
        JOIN pelanggan pl ON p.id_pelanggan = pl.id
        GROUP BY pl.id
        ORDER BY total_belanja DESC
        LIMIT 5
    ''').fetchall()

    conn.close()

    return jsonify({
        'success': True,
        'data': {
            'summary': {
                'total_omzet': total_omzet,
                'total_pesanan': total_pesanan,
                'total_pelanggan': total_pelanggan,
                'lunas': lunas,
                'belum_lunas': belum_lunas,
                'total_lunas_nominal': total_lunas_nominal,
            },
            'bulanan': {
                'april': {'omzet': april_omzet, 'pesanan': april_count},
                'mei': {'omzet': mei_omzet, 'pesanan': mei_count},
            },
            'top_produk': [dict(r) for r in top_produk],
            'recent_orders': [dict(r) for r in recent_orders],
            'monthly_chart': [dict(r) for r in monthly],
            'top_pelanggan': [dict(r) for r in top_pelanggan],
        }
    })
