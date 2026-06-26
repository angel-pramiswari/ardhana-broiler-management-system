# ARDHANA BROILER MANAGEMENT SYSTEM

## Deskripsi Sistem

Ardhana Broiler Management System merupakan sistem informasi berbasis web yang dikembangkan untuk membantu proses pengelolaan operasional usaha Ardhana Broiler. Sistem ini digunakan oleh pemilik (owner) dan staf dalam mengelola data pesanan, pelanggan, produk, stok, barang masuk, pengeluaran, pembayaran, serta laporan penjualan secara terintegrasi.

Sistem dikembangkan sebagai implementasi hasil analisis kebutuhan pada kegiatan Praktik Pengembangan Perangkat Lunak (PPL) sehingga mampu mendukung proses pencatatan dan pengelolaan data usaha secara lebih efektif, efisien, dan terdokumentasi.

---

## Tujuan Pengembangan

Pengembangan sistem ini bertujuan untuk:

* Membantu proses pencatatan data usaha secara terkomputerisasi.
* Mempermudah pengelolaan data pesanan, pelanggan, produk, dan stok.
* Memudahkan pemantauan pembayaran pelanggan.
* Menyediakan laporan penjualan yang lebih cepat dan akurat.
* Mengurangi risiko kesalahan pencatatan data secara manual.

---

## Teknologi yang Digunakan

| Komponen           | Teknologi             |
| ------------------ | --------------------- |
| Backend            | Python Flask          |
| Frontend           | HTML, CSS, JavaScript |
| Database           | SQLite                |
| API                | REST API              |
| Visualisasi Grafik | Chart.js              |
| IDE                | Visual Studio Code    |

---

## Struktur Project

```text
ardhana-broiler/
├── backend/
│   ├── app.py
│   ├── database.py
│   ├── requirements.txt
│   └── routes/
│       ├── auth.py
│       ├── dashboard.py
│       ├── pesanan.py
│       ├── pelanggan.py
│       ├── produk.py
│       ├── stok.py
│       ├── pemasukan.py
│       ├── pengeluaran.py
│       ├── pembayaran.py
│       └── laporan.py
│
├── frontend/
│   ├── server.py
│   └── public/
│       ├── login.html
│       ├── dashboard.html
│       ├── pesanan.html
│       ├── pelanggan.html
│       ├── produk.html
│       ├── stok.html
│       ├── pemasukan.html
│       ├── pengeluaran.html
│       ├── pembayaran.html
│       ├── laporan.html
│       ├── assets/
│       ├── css/
│       └── js/
│
└── database/
    └── ardhana_broiler.db
```

---

## Cara Instalasi

### Persyaratan

Pastikan perangkat telah terpasang:

* Python versi 3.8 atau yang lebih baru
* Visual Studio Code
* Peramban (*browser*) seperti Google Chrome, Microsoft Edge, atau Mozilla Firefox

### Instalasi *Dependency*

Masuk ke folder **backend**.

```bash
cd backend
```

Kemudian instal seluruh *dependency*.

```bash
pip install -r requirements.txt
```

Apabila file `requirements.txt` tidak tersedia, jalankan:

```bash
pip install flask flask-jwt-extended flask-cors
```

---

## Cara Menjalankan Sistem

### Menjalankan Backend

Masuk ke folder backend kemudian jalankan perintah berikut.

```bash
python app.py
```

Backend akan berjalan pada alamat:

```text
http://localhost:5000
```

### Menjalankan Frontend

Buka terminal baru, kemudian masuk ke folder frontend.

```bash
cd frontend
```

Jalankan perintah berikut.

```bash
python server.py
```

Frontend akan berjalan pada alamat:

```text
http://localhost:3000
```

### Membuka Sistem

Buka *browser*, kemudian akses alamat berikut.

```text
http://localhost:3000
```

---

## Akun Login

| Role  | Username | Password |
| ----- | -------- | -------- |
| Owner | owner    | owner123 |
| Staff | staff    | staff123 |
| Admin | admin    | admin123 |

---

## Cara Menggunakan Sistem

### Dashboard

Menampilkan informasi utama mengenai kondisi usaha, seperti jumlah pesanan, omzet, grafik penjualan, produk terlaris, jumlah pelanggan, dan status pembayaran.

### Pesanan

Digunakan untuk menambah, mengubah, menghapus, serta melihat data pesanan pelanggan.

### Pelanggan

Digunakan untuk mengelola data pelanggan beserta riwayat transaksi.

### Produk

Digunakan untuk mengelola data produk beserta harga jual.

### Stok

Digunakan untuk memantau dan memperbarui jumlah stok produk.

### Barang Masuk

Digunakan untuk mencatat barang yang masuk sehingga stok produk diperbarui secara otomatis.

### Pengeluaran

Digunakan untuk mencatat seluruh biaya operasional usaha.

### Pembayaran

Digunakan untuk memperbarui status pembayaran pelanggan.

### Laporan Penjualan

Digunakan untuk melihat ringkasan penjualan berdasarkan periode tertentu dalam bentuk tabel maupun grafik.

---

## Data Awal Sistem

Data awal yang telah dimuat ke dalam sistem meliputi:

* Data pesanan bulan April 2026.
* Data pesanan awal bulan Mei 2026.
* Data pelanggan.
* Data produk beserta harga.
* Data stok awal.

Data pada bulan berikutnya dapat ditambahkan secara langsung melalui sistem tanpa perlu mengubah kode program.

---

## Database

Sistem menggunakan **SQLite** sebagai sistem basis data sehingga tidak memerlukan instalasi DBMS tambahan seperti MySQL maupun PostgreSQL.

Database tersimpan pada file:

```text
database/ardhana_broiler.db
```

Tabel utama yang tersedia meliputi:

* users
* pelanggan
* produk
* stok
* pesanan
* detail_pesanan
* barang_masuk
* pengeluaran
* pembayaran

Seluruh data yang ditambahkan, diubah, maupun dihapus melalui sistem akan tersimpan secara otomatis pada database.

---

## API Endpoint

| Method | Endpoint                      | Keterangan                    |
| ------ | ----------------------------- | ----------------------------- |
| POST   | /api/auth/login               | Login pengguna                |
| GET    | /api/dashboard                | Menampilkan data dashboard    |
| GET    | /api/pesanan                  | Menampilkan data pesanan      |
| POST   | /api/pesanan                  | Menambah pesanan              |
| PUT    | /api/pesanan/{id}             | Mengubah pesanan              |
| DELETE | /api/pesanan/{id}             | Menghapus pesanan             |
| GET    | /api/pelanggan                | Menampilkan data pelanggan    |
| POST   | /api/pelanggan                | Menambah pelanggan            |
| GET    | /api/produk                   | Menampilkan data produk       |
| POST   | /api/stok/update              | Memperbarui stok              |
| POST   | /api/pemasukan                | Menambah data barang masuk    |
| POST   | /api/pengeluaran              | Menambah data pengeluaran     |
| POST   | /api/pembayaran/update-status | Memperbarui status pembayaran |
| GET    | /api/laporan/penjualan        | Menampilkan laporan penjualan |

---

## Troubleshooting

### Backend tidak dapat dijalankan

Pastikan seluruh *dependency* telah terpasang.

```bash
pip install -r requirements.txt
```

### Modul Flask tidak ditemukan

Instal kembali *dependency* berikut.

```bash
pip install flask flask-jwt-extended flask-cors
```

### Database mengalami kesalahan

Hapus file berikut.

```text
database/ardhana_broiler.db
```

Kemudian jalankan kembali backend agar database dibuat ulang secara otomatis.

### Frontend tidak dapat terhubung ke backend

Pastikan backend telah berjalan pada:

```text
http://localhost:5000
```

dan frontend berjalan pada:

```text
http://localhost:3000
```

---

## Pengembangan Selanjutnya

Pengembangan sistem yang dapat dilakukan pada tahap berikutnya antara lain:

* *Export* laporan ke format PDF.
* *Export* laporan ke Microsoft Excel.
* Notifikasi stok minimum.
* Pencadangan (*backup*) database secara otomatis.
* Integrasi WhatsApp untuk notifikasi pesanan.
* Pengelolaan data untuk beberapa cabang usaha.

---

## Tim Pengembang

Proyek ini dikembangkan sebagai bagian dari Mata Kuliah Praktik Pengembangan Perangkat Lunak (PPL).

| Nama                    | NPM        |
| ----------------------- | ---------- |
| Destya Angel Pramiswari | 2410501132 |
| Nabila Ramadhani        | 2410501113 |
| Nadhirah Dwi Lindra     | 2410501108 |

Program Studi D3 Sistem Informasi
Fakultas Ilmu Komputer
Universitas Pembangunan Nasional "Veteran" Jakarta
2026

## Lisensi

Perangkat lunak ini dikembangkan untuk keperluan akademik sebagai bagian dari Mata Kuliah Praktik Pengembangan Perangkat Lunak (PPL), Program Studi D3 Sistem Informasi, Fakultas Ilmu Komputer, Universitas Pembangunan Nasional "Veteran" Jakarta. Penggunaan sistem di luar kepentingan akademik dapat disesuaikan dengan kebijakan pengembang dan mitra.
