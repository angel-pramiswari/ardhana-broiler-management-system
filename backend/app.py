from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from database import init_db
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.pesanan import pesanan_bp
from routes.pelanggan import pelanggan_bp
from routes.produk import produk_bp
from routes.stok import stok_bp
from routes.pemasukan import pemasukan_bp
from routes.pengeluaran import pengeluaran_bp
from routes.pembayaran import pembayaran_bp
from routes.laporan import laporan_bp

app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = 'ardhana-broiler-management-system-secret-key-2024'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = False

CORS(app, origins=['http://localhost:3000', 'http://127.0.0.1:3000',
                   'http://localhost:5500', 'http://127.0.0.1:5500',
                   'null', '*'])

jwt = JWTManager(app)

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
app.register_blueprint(pesanan_bp, url_prefix='/api/pesanan')
app.register_blueprint(pelanggan_bp, url_prefix='/api/pelanggan')
app.register_blueprint(produk_bp, url_prefix='/api/produk')
app.register_blueprint(stok_bp, url_prefix='/api/stok')
app.register_blueprint(pemasukan_bp, url_prefix='/api/pemasukan')
app.register_blueprint(pengeluaran_bp, url_prefix='/api/pengeluaran')
app.register_blueprint(pembayaran_bp, url_prefix='/api/pembayaran')
app.register_blueprint(laporan_bp, url_prefix='/api/laporan')

if __name__ == '__main__':
    init_db()
    print("\n✅ Ardhana Broiler Management System")
    print("🚀 Backend berjalan di http://localhost:5000")
    print("📋 API Docs: http://localhost:5000/api/")
    app.run(debug=True, host='0.0.0.0', port=5000)
