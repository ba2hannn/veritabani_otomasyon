USE veritabani_projedb;

IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'veresiye_musteriler')
BEGIN
    CREATE TABLE veresiye_musteriler (
        musteri_id INT IDENTITY(1,1) PRIMARY KEY,
        ad_soyad NVARCHAR(100) NOT NULL,
        telefon NVARCHAR(20),
        adres NVARCHAR(MAX),
        toplam_borc DECIMAL(10,2) DEFAULT 0.00,
        son_odeme_tarihi DATE,
        created_at DATETIME DEFAULT GETDATE()
    )
END

IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'veresiye_satislar')
BEGIN
    CREATE TABLE veresiye_satislar (
        veresiye_satis_id INT IDENTITY(1,1) PRIMARY KEY,
        musteri_id INT,
        satis_id INT,
        borc_miktari DECIMAL(10,2) NOT NULL,
        odenen_miktar DECIMAL(10,2) DEFAULT 0.00,
        kalan_borc DECIMAL(10,2) NOT NULL,
        son_odeme_tarihi DATE,
        odendi BIT DEFAULT 0,
        created_at DATETIME DEFAULT GETDATE(),
        FOREIGN KEY (musteri_id) REFERENCES veresiye_musteriler(musteri_id),
        FOREIGN KEY (satis_id) REFERENCES satislar(satis_id)
    )
END

IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'veresiye_odemeler')
BEGIN
    CREATE TABLE veresiye_odemeler (
        odeme_id INT IDENTITY(1,1) PRIMARY KEY,
        veresiye_satis_id INT,
        odeme_miktari DECIMAL(10,2) NOT NULL,
        odeme_tarihi DATETIME DEFAULT GETDATE(),
        aciklama NVARCHAR(MAX),
        FOREIGN KEY (veresiye_satis_id) REFERENCES veresiye_satislar(veresiye_satis_id)
    )
END

-- Örnek veresiye müşterileri
IF NOT EXISTS (SELECT * FROM veresiye_musteriler)
BEGIN
    INSERT INTO veresiye_musteriler (ad_soyad, telefon, adres, toplam_borc, son_odeme_tarihi) VALUES
    ('Ahmet Yılmaz', '5551234567', 'Atatürk Mah. No:1', 150.00, DATEADD(DAY, 30, GETDATE())),
    ('Mehmet Demir', '5559876543', 'Cumhuriyet Cad. No:5', 75.50, DATEADD(DAY, 15, GETDATE())),
    ('Ayşe Kaya', '5554567890', 'İstiklal Sok. No:10', 200.00, DATEADD(DAY, 45, GETDATE()))
END

-- Örnek ürünler
IF NOT EXISTS (SELECT * FROM urunler)
BEGIN
    INSERT INTO urunler (urun_ad, barkod_no, alis_fiyat, satis_fiyat, stok_miktari) VALUES
    ('Ekmek', '8690000000001', 2.50, 3.00, 100),
    ('Süt', '8690000000002', 5.00, 6.50, 50),
    ('Yumurta (15li)', '8690000000003', 25.00, 30.00, 30),
    ('Peynir', '8690000000004', 45.00, 55.00, 20),
    ('Zeytin', '8690000000005', 35.00, 45.00, 25),
    ('Makarna', '8690000000006', 8.00, 10.00, 40),
    ('Pirinç', '8690000000007', 15.00, 18.00, 35),
    ('Şeker', '8690000000008', 12.00, 15.00, 30),
    ('Tuz', '8690000000009', 2.00, 3.00, 50),
    ('Çay', '8690000000010', 20.00, 25.00, 40)
END

-- Örnek satışlar
IF NOT EXISTS (SELECT * FROM satislar)
BEGIN
    INSERT INTO satislar (satis_tarih_saat, tutar, odeme_turu) VALUES
    (DATEADD(DAY, -5, GETDATE()), 150.00, 'credit'),
    (DATEADD(DAY, -4, GETDATE()), 75.50, 'credit'),
    (DATEADD(DAY, -3, GETDATE()), 200.00, 'credit'),
    (DATEADD(DAY, -2, GETDATE()), 45.00, 'cash'),
    (DATEADD(DAY, -1, GETDATE()), 30.00, 'card')
END

-- Örnek veresiye satışları
IF NOT EXISTS (SELECT * FROM veresiye_satislar)
BEGIN
    INSERT INTO veresiye_satislar (musteri_id, satis_id, borc_miktari, kalan_borc, son_odeme_tarihi) VALUES
    (1, 1, 150.00, 150.00, DATEADD(DAY, 30, GETDATE())),
    (2, 2, 75.50, 75.50, DATEADD(DAY, 15, GETDATE())),
    (3, 3, 200.00, 200.00, DATEADD(DAY, 45, GETDATE()))
END

-- Örnek satış detayları
IF NOT EXISTS (SELECT * FROM satis_detaylari)
BEGIN
    INSERT INTO satis_detaylari (satis_id, urun_id, satilan_miktar, birim_fiyat) VALUES
    (1, 1, 10, 3.00),  -- 10 ekmek
    (1, 2, 5, 6.50),   -- 5 süt
    (1, 3, 2, 30.00),  -- 2 yumurta
    (2, 4, 1, 55.00),  -- 1 peynir
    (2, 5, 1, 45.00),  -- 1 zeytin
    (3, 6, 5, 10.00),  -- 5 makarna
    (3, 7, 5, 18.00),  -- 5 pirinç
    (4, 8, 3, 15.00),  -- 3 şeker
    (5, 9, 10, 3.00),  -- 10 tuz
    (5, 10, 1, 25.00)  -- 1 çay 