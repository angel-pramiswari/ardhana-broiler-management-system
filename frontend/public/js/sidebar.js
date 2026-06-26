// ===== SIDEBAR COMPONENT =====
function renderSidebar() {
  const sidebarHTML = `
    <div class="sidebar" id="sidebar">
      <div class="sidebar-brand">
        <img src="/assets/logo.png" alt="Ardhana Broiler" onerror="this.style.display='none'">
        <div class="brand-text">
          <h2>ARDHANA BROILER</h2>
          <p>Management System</p>
        </div>
      </div>

      <nav class="sidebar-nav">
        <div class="nav-section">
          <div class="nav-label">Utama</div>
          <a href="dashboard.html" class="nav-item" data-page="dashboard">
            ${iconDashboard()} Dashboard
          </a>
          <a href="pesanan.html" class="nav-item" data-page="pesanan">
            ${iconPesanan()} Pesanan
          </a>
        </div>

        <div class="nav-section">
          <div class="nav-label">Data Master</div>
          <a href="produk.html" class="nav-item" data-page="produk">
            ${iconProduk()} Produk & Harga
          </a>
          <a href="stok.html" class="nav-item" data-page="stok">
            ${iconStok()} Stok Produk
          </a>
          <a href="pelanggan.html" class="nav-item" data-page="pelanggan">
            ${iconPelanggan()} Pelanggan
          </a>
        </div>

        <div class="nav-section">
          <div class="nav-label">Keuangan</div>
          <a href="pemasukan.html" class="nav-item" data-page="pemasukan">
            ${iconPemasukan()} Barang Masuk
          </a>
          <a href="pengeluaran.html" class="nav-item" data-page="pengeluaran">
            ${iconPengeluaran()} Pengeluaran
          </a>
          <a href="pembayaran.html" class="nav-item" data-page="pembayaran">
            ${iconPembayaran()} Pembayaran
          </a>
        </div>

        <div class="nav-section">
          <div class="nav-label">Laporan</div>
          <a href="laporan.html" class="nav-item" data-page="laporan">
            ${iconLaporan()} Laporan Penjualan
          </a>
        </div>
      </nav>

      <div class="sidebar-footer">
        <div class="user-card">
          <div class="user-avatar"></div>
          <div class="user-info">
            <h4 class="user-name">Loading...</h4>
            <p class="user-role">-</p>
          </div>
        </div>
        <button class="btn-logout">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9"/>
          </svg>
          Keluar
        </button>
      </div>
    </div>
  `;
  return sidebarHTML;
}

// SVG Icons
function iconDashboard() {
  return `<svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
    <rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/>
    <rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/>
  </svg>`;
}
function iconPesanan() {
  return `<svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
    <path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2M9 5a2 2 0 0 0 2 2h2a2 2 0 0 0 2-2M9 5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2"/>
  </svg>`;
}
function iconProduk() {
  return `<svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
    <path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/><line x1="3" y1="6" x2="21" y2="6"/><path d="M16 10a4 4 0 0 1-8 0"/>
  </svg>`;
}
function iconStok() {
  return `<svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
    <rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8M12 17v4"/>
  </svg>`;
}
function iconPelanggan() {
  return `<svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
    <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>
  </svg>`;
}
function iconPemasukan() {
  return `<svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
    <polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/>
  </svg>`;
}
function iconPengeluaran() {
  return `<svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
    <polyline points="23 18 13.5 8.5 8.5 13.5 1 6"/><polyline points="17 18 23 18 23 12"/>
  </svg>`;
}
function iconPembayaran() {
  return `<svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
    <rect x="1" y="4" width="22" height="16" rx="2"/><line x1="1" y1="10" x2="23" y2="10"/>
  </svg>`;
}
function iconLaporan() {
  return `<svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
    <line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/>
  </svg>`;
}
