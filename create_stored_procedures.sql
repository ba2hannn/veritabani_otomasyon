USE veritabani;

DELIMITER //

CREATE PROCEDURE SP_UrunEkle (
    IN p_urun_ad VARCHAR(255),
    IN p_barkod_no VARCHAR(50),
    IN p_alis_fiyat DECIMAL(10, 2),
    IN p_satis_fiyat DECIMAL(10, 2),
    IN p_stok_miktari INT
)
BEGIN
    INSERT INTO Urunler (urun_ad, barkod_no, alis_fiyat, satis_fiyat, stok_miktari)
    VALUES (p_urun_ad, p_barkod_no, p_alis_fiyat, p_satis_fiyat, p_stok_miktari);
END //

CREATE PROCEDURE SP_UrunGuncelle (
    IN p_urun_id INT,
    IN p_urun_ad VARCHAR(255),
    IN p_barkod_no VARCHAR(50),
    IN p_alis_fiyat DECIMAL(10, 2),
    IN p_satis_fiyat DECIMAL(10, 2),
    IN p_stok_miktari INT
)
BEGIN
    UPDATE Urunler
    SET
        urun_ad = p_urun_ad,
        barkod_no = p_barkod_no,
        alis_fiyat = p_alis_fiyat,
        satis_fiyat = p_satis_fiyat,
        stok_miktari = p_stok_miktari
    WHERE urun_id = p_urun_id;
END //

CREATE PROCEDURE SP_UrunSil (
    IN p_urun_id INT
)
BEGIN
    DELETE FROM Urunler WHERE urun_id = p_urun_id;
END //

CREATE PROCEDURE SP_TumUrunleriGetir ()
BEGIN
    SELECT * FROM Urunler;
END //

CREATE PROCEDURE SP_UrunGetirByID (
    IN p_urun_id INT
)
BEGIN
    SELECT * FROM Urunler WHERE urun_id = p_urun_id;
END //

CREATE PROCEDURE SP_UrunGetirByBarkod (
    IN p_barkod_no VARCHAR(50)
)
BEGIN
    SELECT * FROM Urunler WHERE barkod_no = p_barkod_no;
END //

USE veritabani_projedb;

DELIMITER //

DROP PROCEDURE IF EXISTS SP_SatisBaslat;

CREATE PROCEDURE SP_SatisBaslat (
    OUT p_satis_id INT
)
BEGIN
    INSERT INTO Satislar (satis_tarih_saat) VALUES (NOW());
    SET p_satis_id = LAST_INSERT_ID();
    SELECT LAST_INSERT_ID();
END //

DELIMITER ;

DELIMITER //

CREATE PROCEDURE SP_SatisDetayEkle (
    IN p_satis_id INT,
    IN p_urun_id INT,
    IN p_satilan_miktar INT
)
BEGIN
    DECLARE current_satis_fiyat DECIMAL(10, 2);

    SELECT satis_fiyat INTO current_satis_fiyat
    FROM Urunler WHERE urun_id = p_urun_id;

    INSERT INTO SatisDetaylari (satis_id, urun_id, satilan_miktar, urun_satis_fiyat, alt_toplam)
    VALUES (p_satis_id, p_urun_id, p_satilan_miktar, current_satis_fiyat, p_satilan_miktar * current_satis_fiyat);
END //

CREATE PROCEDURE SP_SatisDetaylariniGetir (
    IN p_satis_id INT
)
BEGIN
    SELECT
        sd.satis_detay_id,
        sd.urun_id,
        u.urun_ad,
        sd.satilan_miktar,
        sd.urun_satis_fiyat,
        sd.alt_toplam
    FROM SatisDetaylari sd
    JOIN Urunler u ON sd.urun_id = u.urun_id
    WHERE sd.satis_id = p_satis_id;
END //

DROP PROCEDURE IF EXISTS SP_TumSatislarıGetir;

CREATE PROCEDURE SP_SatislarıGetirFiltreli (
    IN p_start_date DATE,
    IN p_end_date DATE
)
BEGIN
    SELECT
        s.satis_id,
        s.satis_tarih_saat,
        SUM(sd.alt_toplam) AS toplam_tutar
    FROM Satislar s
    JOIN SatisDetaylari sd ON s.satis_id = sd.satis_id
    WHERE
        (p_start_date IS NULL OR DATE(s.satis_tarih_saat) >= p_start_date)
        AND
        (p_end_date IS NULL OR DATE(s.satis_tarih_saat) <= p_end_date)
    GROUP BY s.satis_id, s.satis_tarih_saat
    ORDER BY s.satis_tarih_saat DESC;
END //

DELIMITER ;
