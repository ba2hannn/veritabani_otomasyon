-- veritabanı_projedb veritabanını seçin
USE veritabani_projedb;

-- Mevcut verileri temizlemek isterseniz aşağıdaki satırların yorumunu kaldırın.
-- DİKKAT: Bu, tüm Ürün, Satış ve Satış Detayı verilerini SİLECEKTİR!
-- SET FOREIGN_KEY_CHECKS = 0; -- Foreign key kontrolünü geçici olarak kapat (silme sırası önemliyse)
-- DELETE FROM SatisDetaylari;
-- DELETE FROM Satislar;
-- DELETE FROM Urunler;
-- SET FOREIGN_KEY_CHECKS = 1; -- Foreign key kontrolünü tekrar aç

-- Urunler tablosuna örnek veriler ekleme
-- urun_id otomatik olarak artacaktır, biz eklemiyoruz.
INSERT INTO Urunler (urun_ad, barkod_no, alis_fiyat, satis_fiyat, stok_miktari) VALUES
('Süt (1L)', '869000000001', 15.50, 20.00, 100),
('Tam Buğday Ekmek', '869000000002', 8.00, 12.50, 50),
('Gazlı İçecek (330ml)', '869000000003', 12.00, 18.00, 150),
('Çikolata (80gr)', '869000000004', 7.50, 11.00, 200),
('Paket Makarna (500gr)', '869000000005', 9.00, 14.00, 75),
('Pirinç (1kg)', '869000000006', 25.00, 35.00, 40),
('Sıvı Yağ (1L)', '869000000007', 40.00, 55.00, 30),
('Tuvalet Kağıdı (8li)', '869000000008', 30.00, 45.00, 25),
('Pil', '869000000009', 5.00, 8.50, 80),
('Şampuan', '869000000010', 22.00, 32.00, 35);

-- Satislar tablosuna örnek veriler ekleme
-- satis_id otomatik olarak artacaktır, biz eklemiyoruz.
-- Tarih ve saatler elle girilebilir veya NOW() kullanılabilir.
INSERT INTO Satislar (satis_tarih_saat) VALUES
('2023-10-26 10:05:00'),
('2023-10-26 14:20:00'),
('2023-10-26 18:55:00'),
('2023-10-27 09:30:00'),
('2023-10-27 11:10:00');

-- SatisDetaylari tablosuna örnek veriler ekleme
-- satis_detay_id otomatik artacaktır.
-- satis_id ve urun_id, yukarıda eklenen Satislar ve Urunler'in ID'leri olmalıdır.
-- (AUTO_INCREMENT genellikle 1'den başlar, bu nedenle ilk 5 satış ve ilk 10 ürün için ID'leri 1-5 ve 1-10 varsayıyoruz)
-- urun_satis_fiyat, satış anındaki fiyatı temsil eder (burada Ürünler tablosuna eklediğimiz satış fiyatlarını kullanıyoruz)
-- alt_toplam = satilan_miktar * urun_satis_fiyat

-- Satış 1 (satis_id = 1) detayları
INSERT INTO SatisDetaylari (satis_id, urun_id, satilan_miktar, urun_satis_fiyat, alt_toplam) VALUES
(1, 1, 2, 20.00, 2 * 20.00),    -- Süt (1L)
(1, 2, 1, 12.50, 1 * 12.50);    -- Tam Buğday Ekmek

-- Satış 2 (satis_id = 2) detayları
INSERT INTO SatisDetaylari (satis_id, urun_id, satilan_miktar, urun_satis_fiyat, alt_toplam) VALUES
(2, 3, 3, 18.00, 3 * 18.00),    -- Gazlı İçecek (330ml)
(2, 4, 2, 11.00, 2 * 11.00),    -- Çikolata (80gr)
(2, 1, 1, 20.00, 1 * 20.00);    -- Süt (1L)

-- Satış 3 (satis_id = 3) detayları
INSERT INTO SatisDetaylari (satis_id, urun_id, satilan_miktar, urun_satis_fiyat, alt_toplam) VALUES
(3, 5, 1, 14.00, 1 * 14.00),    -- Paket Makarna (500gr)
(3, 6, 1, 35.00, 1 * 35.00);    -- Pirinç (1kg)

-- Satış 4 (satis_id = 4) detayları
INSERT INTO SatisDetaylari (satis_id, urun_id, satilan_miktar, urun_satis_fiyat, alt_toplam) VALUES
(4, 7, 1, 55.00, 1 * 55.00),    -- Sıvı Yağ (1L)
(4, 8, 2, 45.00, 2 * 45.00),    -- Tuvalet Kağıdı (8li)
(4, 9, 5, 8.50, 5 * 8.50),     -- Pil
(4, 10, 1, 32.00, 1 * 32.00);   -- Şampuan

-- Satış 5 (satis_id = 5) detayları
INSERT INTO SatisDetaylari (satis_id, urun_id, satilan_miktar, urun_satis_fiyat, alt_toplam) VALUES
(5, 2, 3, 12.50, 3 * 12.50),    -- Tam Buğday Ekmek
(5, 3, 1, 18.00, 1 * 18.00);    -- Gazlı İçecek (330ml)


-- Veri ekleme tamamlandı