import sqlite3
import hashlib
import os

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'ardhana_broiler.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_db()
    c = conn.cursor()

    # Users
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        nama_lengkap TEXT,
        role TEXT DEFAULT 'staff',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')

    # Pelanggan
    c.execute('''CREATE TABLE IF NOT EXISTS pelanggan (
        id TEXT PRIMARY KEY,
        nama TEXT NOT NULL,
        alamat TEXT,
        no_telepon TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')

    # Produk
    c.execute('''CREATE TABLE IF NOT EXISTS produk (
        id TEXT PRIMARY KEY,
        nama TEXT NOT NULL,
        satuan TEXT DEFAULT 'Kg',
        harga_satuan REAL DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')

    # Stok
    c.execute('''CREATE TABLE IF NOT EXISTS stok (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        id_produk TEXT,
        jumlah_stok REAL DEFAULT 0,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (id_produk) REFERENCES produk(id)
    )''')

    # Pesanan (header)
    c.execute('''CREATE TABLE IF NOT EXISTS pesanan (
        id TEXT PRIMARY KEY,
        id_pelanggan TEXT,
        id_user INTEGER,
        tanggal DATE NOT NULL,
        total_harga REAL DEFAULT 0,
        status_pembayaran TEXT DEFAULT 'lunas',
        catatan TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (id_pelanggan) REFERENCES pelanggan(id),
        FOREIGN KEY (id_user) REFERENCES users(id)
    )''')

    # Detail pesanan
    c.execute('''CREATE TABLE IF NOT EXISTS detail_pesanan (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        id_pesanan TEXT,
        id_produk TEXT,
        nama_produk TEXT,
        jumlah REAL,
        harga_satuan REAL,
        subtotal REAL,
        FOREIGN KEY (id_pesanan) REFERENCES pesanan(id),
        FOREIGN KEY (id_produk) REFERENCES produk(id)
    )''')

    # Barang masuk
    c.execute('''CREATE TABLE IF NOT EXISTS barang_masuk (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        id_user INTEGER,
        id_produk TEXT,
        tanggal DATE NOT NULL,
        jumlah REAL,
        harga_beli REAL,
        total REAL,
        keterangan TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (id_produk) REFERENCES produk(id)
    )''')

    # Pengeluaran
    c.execute('''CREATE TABLE IF NOT EXISTS pengeluaran (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        id_user INTEGER,
        tanggal DATE NOT NULL,
        kategori TEXT,
        keterangan TEXT,
        jumlah REAL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')

    # Pembayaran
    c.execute('''CREATE TABLE IF NOT EXISTS pembayaran (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        id_pesanan TEXT,
        tanggal_bayar DATE,
        jumlah_bayar REAL,
        metode TEXT DEFAULT 'transfer',
        status TEXT DEFAULT 'lunas',
        keterangan TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (id_pesanan) REFERENCES pesanan(id)
    )''')

    conn.commit()

    # Seed data if empty
    seed_data(conn)
    conn.close()
    print("✅ Database initialized successfully")


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def seed_data(conn):
    c = conn.cursor()

    # Users
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        users = [
            ('owner', hash_password('owner123'), 'Bapak Pujono', 'owner'),
            ('staff', hash_password('staff123'), 'Staff Operasional', 'staff'),
            ('admin', hash_password('admin123'), 'Admin', 'staff'),
        ]
        c.executemany("INSERT INTO users (username, password, nama_lengkap, role) VALUES (?,?,?,?)", users)

    # Pelanggan
    c.execute("SELECT COUNT(*) FROM pelanggan")
    if c.fetchone()[0] == 0:
        pelanggan = [
            ('PLG001', 'Arief', 'Pondok Gede', ''),
            ('PLG002', 'Edi', 'Ciracas', ''),
            ('PLG003', 'Mega', 'Ciracas', ''),
            ('PLG004', 'Titus', 'Kalisari', ''),
            ('PLG005', 'Topan', 'Jonggol', ''),
            ('PLG006', 'Wilhan', 'Bantar Gebang', ''),
        ]
        c.executemany("INSERT INTO pelanggan (id, nama, alamat, no_telepon) VALUES (?,?,?,?)", pelanggan)

    # Produk
    c.execute("SELECT COUNT(*) FROM produk")
    if c.fetchone()[0] == 0:
        produk = [
            ('PRD001', 'Dada', 'Kg', 46000),
            ('PRD002', 'Paha', 'Kg', 44000),
            ('PRD003', 'Kulit', 'Kg', 33000),
            ('PRD004', 'Udang', 'Kg', 85000),
            ('PRD005', 'Aji+', 'Kg', 52000),
            ('PRD006', 'Lada', 'Kg', 200000),
            ('PRD007', 'Putih Telur', 'Kantong', 85000),
            ('PRD008', 'Plastik Kecil (Shrimp)', 'Kg', 56000),
            ('PRD009', 'Tepung Roti', '10 Kg', 207000),
            ('PRD010', 'Plastik Gede', 'Kg', 56000),
            ('PRD011', 'Bumbu Ngoyong', 'Kg', 130000),
        ]
        c.executemany("INSERT INTO produk (id, nama, satuan, harga_satuan) VALUES (?,?,?,?)", produk)
        # Init stok
        for p in produk:
            c.execute("INSERT INTO stok (id_produk, jumlah_stok) VALUES (?,?)", (p[0], 0))

    # Seed pesanan dari Excel data
    c.execute("SELECT COUNT(*) FROM pesanan")
    if c.fetchone()[0] == 0:
        seed_pesanan(c)

    conn.commit()


def seed_pesanan(c):
    """Seed order data from Excel"""
    raw_orders = [
        # Format: (tanggal, pelanggan, [(produk, jumlah, harga)])
        ('2026-04-02', 'Arief', [('Dada',15,46000),('Paha',75,44000),('Kulit',60,33000),('Udang',10,85000),('Aji+',3,52000),('Lada',1,200000),('Putih Telur',2,85000)]),
        ('2026-04-03', 'Wilhan', [('Kulit',80,33000),('Paha',60,44000),('Plastik Kecil (Shrimp)',1,56000),('Putih Telur',1,85000),('Udang',1,85000)]),
        ('2026-04-03', 'Mega', [('Paha',60,44000),('Kulit',70,33000),('Dada',20,46000),('Udang',8,85000),('Aji+',3,52000),('Plastik Kecil (Shrimp)',2,56000),('Tepung Roti',2,207000)]),
        ('2026-04-03', 'Arief', [('Paha',50,44000),('Kulit',30,33000),('Dada',20,46000)]),
        ('2026-04-04', 'Edi', [('Paha',100,44000),('Kulit',100,33000),('Dada',30,46000),('Udang',10,85000)]),
        ('2026-04-04', 'Titus', [('Paha',15,44000),('Kulit',15,33000),('Udang',5,85000),('Aji+',1,52000)]),
        ('2026-04-05', 'Mega', [('Paha',60,44000),('Kulit',70,33000),('Dada',30,46000),('Udang',8,85000),('Tepung Roti',2,207000)]),
        ('2026-04-05', 'Arief', [('Paha',50,44000),('Kulit',40,33000),('Dada',20,46000),('Udang',5,85000)]),
        ('2026-04-07', 'Wilhan', [('Kulit',80,33000),('Paha',60,44000),('Udang',5,85000),('Plastik Kecil (Shrimp)',1,56000)]),
        ('2026-04-07', 'Mega', [('Paha',60,44000),('Kulit',70,33000),('Dada',20,46000),('Udang',8,85000),('Aji+',3,52000)]),
        ('2026-04-08', 'Arief', [('Dada',15,46000),('Paha',75,44000),('Kulit',60,33000),('Udang',10,85000)]),
        ('2026-04-08', 'Titus', [('Paha',20,44000),('Kulit',20,33000),('Udang',3,85000)]),
        ('2026-04-09', 'Mega', [('Paha',55,44000),('Kulit',65,33000),('Dada',25,46000),('Udang',6,85000),('Tepung Roti',2,207000)]),
        ('2026-04-10', 'Edi', [('Paha',100,44000),('Kulit',80,33000),('Dada',30,46000)]),
        ('2026-04-10', 'Arief', [('Paha',50,44000),('Kulit',40,33000),('Dada',20,46000),('Udang',5,85000),('Aji+',2,52000)]),
        ('2026-04-11', 'Wilhan', [('Kulit',80,33000),('Paha',60,44000),('Udang',3,85000)]),
        ('2026-04-12', 'Mega', [('Paha',60,44000),('Kulit',70,33000),('Dada',30,46000),('Udang',8,85000),('Tepung Roti',2,207000),('Plastik Gede',2,56000)]),
        ('2026-04-12', 'Titus', [('Paha',20,44000),('Kulit',20,33000),('Udang',3,85000),('Tepung Roti',1,207000)]),
        ('2026-04-14', 'Arief', [('Dada',20,46000),('Paha',75,44000),('Kulit',60,33000),('Udang',10,85000),('Aji+',3,52000)]),
        ('2026-04-14', 'Edi', [('Paha',100,44000),('Kulit',100,33000),('Dada',30,46000),('Udang',5,85000)]),
        ('2026-04-15', 'Mega', [('Paha',60,44000),('Kulit',70,33000),('Dada',25,46000),('Udang',8,85000),('Tepung Roti',2,207000)]),
        ('2026-04-16', 'Wilhan', [('Kulit',80,33000),('Paha',60,44000),('Udang',5,85000),('Plastik Kecil (Shrimp)',1,56000),('Putih Telur',1,85000)]),
        ('2026-04-17', 'Arief', [('Paha',50,44000),('Kulit',40,33000),('Dada',20,46000),('Udang',5,85000)]),
        ('2026-04-17', 'Titus', [('Paha',20,44000),('Kulit',15,33000),('Udang',2,85000),('Aji+',1,52000)]),
        ('2026-04-18', 'Mega', [('Paha',60,44000),('Kulit',70,33000),('Dada',30,46000),('Udang',10,85000),('Tepung Roti',2,207000),('Plastik Gede',3,56000)]),
        ('2026-04-19', 'Edi', [('Paha',100,44000),('Kulit',80,33000),('Dada',30,46000)]),
        ('2026-04-21', 'Arief', [('Dada',20,46000),('Paha',75,44000),('Kulit',60,33000),('Udang',10,85000),('Aji+',3,52000),('Lada',1,200000)]),
        ('2026-04-21', 'Wilhan', [('Kulit',80,33000),('Paha',60,44000),('Udang',5,85000)]),
        ('2026-04-22', 'Mega', [('Paha',60,44000),('Kulit',70,33000),('Dada',25,46000),('Udang',8,85000),('Tepung Roti',2,207000)]),
        ('2026-04-23', 'Titus', [('Paha',20,44000),('Kulit',20,33000),('Udang',3,85000),('Tepung Roti',1,207000),('Aji+',1,52000)]),
        ('2026-04-24', 'Edi', [('Paha',100,44000),('Kulit',100,33000),('Dada',30,46000),('Udang',10,85000)]),
        ('2026-04-24', 'Arief', [('Paha',50,44000),('Kulit',40,33000),('Dada',20,46000)]),
        ('2026-04-25', 'Mega', [('Paha',60,44000),('Kulit',70,33000),('Dada',30,46000),('Udang',8,85000),('Tepung Roti',2,207000),('Plastik Gede',2,56000)]),
        ('2026-04-26', 'Wilhan', [('Kulit',80,33000),('Paha',60,44000),('Udang',5,85000),('Plastik Kecil (Shrimp)',1,56000)]),
        ('2026-04-28', 'Arief', [('Dada',20,46000),('Paha',75,44000),('Kulit',60,33000),('Udang',10,85000),('Aji+',3,52000)]),
        ('2026-04-28', 'Titus', [('Paha',20,44000),('Kulit',15,33000),('Udang',2,85000)]),
        ('2026-04-29', 'Edi', [('Paha',100,44000),('Kulit',80,33000),('Dada',30,46000)]),
        ('2026-04-29', 'Mega', [('Paha',55,44000),('Kulit',65,33000),('Dada',25,46000),('Udang',6,85000)]),
        ('2026-04-30', 'Arief', [('Paha',50,44000),('Kulit',40,33000),('Dada',20,46000),('Udang',5,85000)]),
        ('2026-04-30', 'Mega', [('Paha',55,44000),('Dada',50,46000),('Kulit',70,33000),('Tepung Roti',2,207000),('Plastik Gede',3,56000)]),
        # Mei awal
        ('2026-05-01', 'Titus', [('Paha',20,44000),('Kulit',20,33000),('Udang',2,85000),('Tepung Roti',1,207000),('Aji+',1,52000)]),
        ('2026-05-03', 'Arief', [('Dada',20,46000),('Kulit',30,33000),('Paha',10,44000),('Putih Telur',2,85000),('Tepung Roti',1,207000)]),
        ('2026-05-04', 'Mega', [('Paha',60,44000),('Dada',50,46000),('Kulit',80,33000),('Tepung Roti',2,207000),('Udang',4,85000)]),
    ]

    # Pelanggan name to id map
    plg_map = {'Arief':'PLG001','Edi':'PLG002','Mega':'PLG003','Titus':'PLG004','Topan':'PLG005','Wilhan':'PLG006'}
    # Produk name to id map
    prd_map = {'Dada':'PRD001','Paha':'PRD002','Kulit':'PRD003','Udang':'PRD004','Aji+':'PRD005','Lada':'PRD006',
               'Putih Telur':'PRD007','Plastik Kecil (Shrimp)':'PRD008','Tepung Roti':'PRD009','Plastik Gede':'PRD010','Bumbu Ngoyong':'PRD011'}

    order_counter = {}
    for idx, (tanggal, plg_nama, items) in enumerate(raw_orders):
        plg_id = plg_map.get(plg_nama, 'PLG001')
        date_key = tanggal.replace('-', '')
        order_counter[date_key] = order_counter.get(date_key, 0) + 1
        order_id = f"ORD{date_key}{order_counter[date_key]:02d}"

        total = sum(j * h for _, j, h in items)

        c.execute('''INSERT INTO pesanan (id, id_pelanggan, id_user, tanggal, total_harga, status_pembayaran)
                     VALUES (?,?,?,?,?,?)''', (order_id, plg_id, 1, tanggal, total, 'lunas'))

        for prod_nama, jumlah, harga in items:
            prod_id = prd_map.get(prod_nama, 'PRD001')
            subtotal = jumlah * harga
            c.execute('''INSERT INTO detail_pesanan (id_pesanan, id_produk, nama_produk, jumlah, harga_satuan, subtotal)
                         VALUES (?,?,?,?,?,?)''', (order_id, prod_id, prod_nama, jumlah, harga, subtotal))

        # Insert pembayaran
        c.execute('''INSERT INTO pembayaran (id_pesanan, tanggal_bayar, jumlah_bayar, metode, status)
                     VALUES (?,?,?,?,?)''', (order_id, tanggal, total, 'transfer', 'lunas'))
