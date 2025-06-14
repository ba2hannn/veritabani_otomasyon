USE veritabani_projedb;

CREATE TABLE Urunler (
    urun_id INT AUTO_INCREMENT PRIMARY KEY,
    urun_ad VARCHAR(255) NOT NULL,
    barkod_no VARCHAR(50) UNIQUE,
    alis_fiyat DECIMAL(10, 2) NOT NULL CHECK (alis_fiyat >= 0),
    satis_fiyat DECIMAL(10, 2) NOT NULL CHECK (satis_fiyat >= 0),
    stok_miktari INT NOT NULL CHECK (stok_miktari >= 0)
);

CREATE TABLE Satislar (
    satis_id INT AUTO_INCREMENT PRIMARY KEY,
    satis_tarih_saat DATETIME NOT NULL
);

CREATE TABLE SatisDetaylari (
    satis_detay_id INT AUTO_INCREMENT PRIMARY KEY,
    satis_id INT NOT NULL,
    urun_id INT NOT NULL,
    satilan_miktar INT NOT NULL CHECK (satilan_miktar > 0),
    urun_satis_fiyat DECIMAL(10, 2) NOT NULL CHECK (urun_satis_fiyat >= 0),
    alt_toplam DECIMAL(10, 2) NOT NULL CHECK (alt_toplam >= 0),

    FOREIGN KEY (satis_id) REFERENCES Satislar(satis_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    FOREIGN KEY (urun_id) REFERENCES Urunler(urun_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

CREATE INDEX idx_satis_id ON SatisDetaylari(satis_id);
CREATE INDEX idx_urun_id ON SatisDetaylari(urun_id);
