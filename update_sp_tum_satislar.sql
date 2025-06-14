USE veritabani_projedb;

DELIMITER $$ 

DROP PROCEDURE IF EXISTS SP_TumSatislarıGetir $$

CREATE PROCEDURE SP_TumSatislarıGetir ()
BEGIN
    SELECT
        s.satis_id,
        s.satis_tarih_saat,
        FUNC_ToplamSatisTutari(s.satis_id) AS toplam_tutar
    FROM Satislar s
    ORDER BY s.satis_tarih_saat DESC;
END $$ 

DELIMITER ; 