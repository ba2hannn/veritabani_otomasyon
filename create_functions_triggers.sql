USE veritabani_projedb;

DELIMITER //

CREATE FUNCTION FUNC_ToplamSatisTutari (p_satis_id INT)
RETURNS DECIMAL(10, 2)
READS SQL DATA
BEGIN
    DECLARE total DECIMAL(10, 2);

    SELECT SUM(alt_toplam)
    INTO total
    FROM SatisDetaylari
    WHERE satis_id = p_satis_id;

    RETURN IFNULL(total, 0);
END //

CREATE TRIGGER trigger_after_satis_detay_insert
AFTER INSERT ON SatisDetaylari
FOR EACH ROW
BEGIN
    UPDATE Urunler
    SET stok_miktari = stok_miktari - NEW.satilan_miktar
    WHERE urun_id = NEW.urun_id;
END //

CREATE TRIGGER trigger_after_satis_detay_delete
AFTER DELETE ON SatisDetaylari
FOR EACH ROW
BEGIN
    UPDATE Urunler
    SET stok_miktari = stok_miktari + OLD.satilan_miktar
    WHERE urun_id = OLD.urun_id;
END //

DELIMITER ;
