# database.py - GÜNCEL HALİ (OUT Parametresi Fetching Düzeltmesi - Attempt 6)

import mysql.connector
from mysql.connector import Error

class DatabaseManager:
    def __init__(self, host, database, user, password):
        # Kullanıcı adı ve şifreyi doğru şekilde self'e atama
        self.host = host
        self.database = database
        self.user = user      # <-- Düzeltme: user değerini self.user'a ata
        self.password = password # <-- Düzeltme: password değerini self.password'a ata
        self._connection = None

    def connect(self):
        """Veritabanına bağlanır. Zaten bağlıysa mevcut bağlantıyı döndürür."""
        try:
            # Mevcut bağlantı yoksa VEYA bağlantı kesilmişse yeniden bağlan
            if not self._connection or not self._connection.is_connected():
                 print(f"Veritabanına bağlanılıyor: {self.database}@{self.host}...")
                 # Bağlantıyı kurarken __init__'de self'e atadığımız değerleri kullan
                 self._connection = mysql.connector.connect(
                    host=self.host,
                    database=self.database,
                    user=self.user,       # <-- Burada self.user kullanılıyor
                    password=self.password  # <-- Burada self.password kullanılıyor
                 )
                 if self._connection.is_connected():
                    print("Veritabanı bağlantısı başarılı!")
                 else:
                    print("Veritabanı bağlantısı kurulamadı.")
            # Bağlantı varsa veya yeni bağlandıysa döndür
            return self._connection
        except Error as e:
            print(f"Bağlantı hatası: {e}")
            self._connection = None # Hata durumunda bağlantıyı sıfırla
            return None # Hata durumunda None döndür

    def disconnect(self):
        """Veritabanı bağlantısını kapatır."""
        if self._connection and self._connection.is_connected():
            self._connection.close()
            print("Veritabanı bağlantısı kapatıldı.")
        self._connection = None

    def execute_procedure(self, proc_name, args=None):
        """
        Saklı yordamları çalıştırır (Genellikle INSERT/UPDATE/DELETE veya SELECT sonucu döndürmeyenler için).
        args: Saklı yordam parametreleri listesi veya tuple. Parametre yoksa None veya ().
        Dönüş: Başarılıysa True, hata oluşursa False.
        """
        conn = self.connect()
        if not conn:
            return False
        cursor = conn.cursor()
        try:
            cursor.callproc(proc_name, args if args is not None else ())

            # Consume any results returned by the SP
            for result in cursor.stored_results():
                 result.fetchall()

            conn.commit()
            print(f"Saklı yordam '{proc_name}' başarıyla çalıştırıldı.")
            return True
        except Error as e:
            conn.rollback()
            print(f"Saklı yordam '{proc_name}' çalıştırma hatası: {e}")
            return False
        finally:
            if cursor:
                cursor.close()

    def get_filtered_sales(self, start_date=None, end_date=None):
        """
        SP_SatislarıGetirFiltreli saklı yordamını çağırır ve satışları tarih aralığına göre döndürür.
        Args:
            start_date (datetime.date veya None): Filtre başlangıç tarihi. None ise başlangıç filtresi uygulanmaz.
            end_date (datetime.date veya None): Filtre bitiş tarihi. None ise bitiş filtresi uygulanmaz.
        Dönüş: Satışların listesi (dictionary olarak) veya hata durumunda None.
        """
        # fetch_procedure dictionary=True kullandığı için sonuçlar dictionary listesi olacaktır.
        # SQL DATE tipi Python'da datetime.date objelerine karşılık gelir.
        args = (start_date, end_date) # SP'ye gönderilecek parametreler
        print(f"get_filtered_sales çağrıldı: start_date={start_date}, end_date={end_date}") # Debug print
        # fetch_procedure [] veya None dönebilir, bu dönüşü reports_widget'ta yöneteceğiz.
        return self.fetch_procedure("SP_SatislarıGetirFiltreli", args=args)

    def fetch_procedure(self, proc_name, args=None):
        """
        Saklı yordamları çalıştırır ve SELECT sonuçlarını dictionary listesi olarak döndürür.
        args: Saklı yordam parametreleri listesi veya tuple. Parametre yoksa None veya ().
        Dönüş: Dictionary listesi veya hata durumunda None.
        """
        conn = self.connect()
        if not conn:
            return None
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.callproc(proc_name, args if args is not None else ())

            results = []
            for result in cursor.stored_results():
                 fetched_data = result.fetchall()
                 if fetched_data:
                     results.append(fetched_data)

            if results:
                 return results[0]
            else:
                 return []

        except Error as e:
            print(f"Saklı yordam '{proc_name}' çalıştırma ve veri çekme hatası: {e}")
            return None
        finally:
            if cursor:
                cursor.close()


    # --- Uygulamaya Özel Saklı Yordam Çağırma Metodları ---

    # Ürün Yönetimi İçin Metodlar
    def get_all_products(self):
        """SP_TumUrunleriGetir saklı yordamını çağırır ve tüm ürünleri döndürür."""
        return self.fetch_procedure("SP_TumUrunleriGetir")

    def add_product(self, urun_ad, barkod_no, alis_fiyat, satis_fiyat, stok_miktari):
         """SP_UrunEkle saklı yordamını çağırır."""
         args = (urun_ad, barkod_no, alis_fiyat, satis_fiyat, stok_miktari)
         return self.execute_procedure("SP_UrunEkle", args)

    def update_product(self, urun_id, urun_ad, barkod_no, alis_fiyat, satis_fiyat, stok_miktari):
         """SP_UrunGuncelle saklı yordamını çağırır."""
         args = (urun_id, urun_ad, barkod_no, alis_fiyat, satis_fiyat, stok_miktari)
         return self.execute_procedure("SP_UrunGuncelle", args)

    def delete_product(self, urun_id):
         """SP_UrunSil saklı yordamını çağırır."""
         args = (urun_id,)
         return self.execute_procedure("SP_UrunSil", args)

    # Satış İşlemleri İçin Metodlar
    def get_product_by_barkod(self, barkod_no):
        """SP_UrunGetirByBarkod saklı yordamını çağırır ve ürünü döndürür."""
        result_list = self.fetch_procedure("SP_UrunGetirByBarkod", args=(barkod_no,))
        if result_list and isinstance(result_list, list) and len(result_list) > 0:
            return result_list[0]
        else:
            return None

    def start_new_sale(self):
        """
        SP_SatisBaslat saklı yordamını çağırır ve yeni oluşturulan satışın ID'sini döndürür.
        Bu SP artık ID'yi bir SELECT sonucu olarak döndürmektedir.
        Dönüş: Yeni satışın ID'si (INT) veya hata durumunda None.
        """
        conn = self.connect()
        if not conn:
            return None
        # dictionary=True kullanabiliriz, çünkü SELECT sonucu bir sonuç kümesidir.
        # Veya sadece default cursor kullanıp ilk sütunu çekebiliriz. Default daha basit.
        cursor = conn.cursor()

        new_sale_id = None
        proc_name = "SP_SatisBaslat"
        # SP tanımında OUT param hala var, bu yüzden callproc'a placeholder vermeliyiz.
        proc_args = [None]

        print(f"start_new_sale Debug: SP_SatisBaslat çağrılıyor (SELECT ile ID dönecek bekleniyor), args: {proc_args}")

        try:
            # Saklı yordamı çağır. SP artık son olarak SELECT LAST_INSERT_ID() yapacak.
            cursor.callproc(proc_name, proc_args)
            print(f"start_new_sale Debug: callproc tamamlandı.")

            # --- DÜZELTME ATTEMPT 6: Fetch ID directly from the SELECT result set ---
            # SP'nin sonundaki SELECT ifadesi, stored_results iterator'ündeki ilk (ve muhtemelen tek) sonuç kümesi olmalıdır.
            print("start_new_sale Debug: stored_results kontrol ediliyor (SELECT sonucu bekleniyor)...")
            results_generator = cursor.stored_results()

            # Try to get the first result set (which should contain the ID)
            first_result_set = next(results_generator, None)

            if first_result_set:
                 # Fetch the single row and single column from the result set
                 id_row = first_result_set.fetchone()
                 print(f"start_new_sale Debug: İlk sonuç kümesinden fetchone() sonucu (ID bekleniyor): {id_row}")

                 if id_row and len(id_row) > 0 and id_row[0] is not None:
                      # The ID should be in the first column of the fetched row
                      try:
                          new_sale_id = int(id_row[0])
                          print(f"start_new_sale Debug: Satış ID başarıyla çekildi (SELECT sonucu). Yeni Satış ID: {new_sale_id}")
                      except (ValueError, TypeError):
                           print(f"start_new_sale Debug: SELECT sonucundan çekilen değer int'e dönüştürülemedi: {id_row[0]}")
                           new_sale_id = None # Reset if conversion fails
                 else:
                      print("start_new_sale Debug: SELECT sonucu boş veya geçersiz.")

                 # Consume any other result sets that might exist (unlikely for this SP)
                 for result in results_generator:
                      result.fetchall()
                 print("start_new_sale Debug: Kalan sonuç kümeleri tüketildi.")

            else:
                 print("start_new_sale Debug: callproc sonrası beklenen SELECT sonucu (sonuç kümesi) dönmedi.")


            # SP_SatisBaslat bir INSERT işlemi yapar, bu yüzden commit gereklidir.
            # Commit, ID çekildikten sonra yapılır.
            if new_sale_id is not None:
                conn.commit()
                print("start_new_sale Debug: İşlem commit edildi.")
                print(f"SP_SatisBaslat başarıyla çalıştı, yeni satış ID: {new_sale_id}")
                return new_sale_id # Başarılı ID döndür (integer)
            else:
                conn.rollback() # ID alınamadıysa insert işlemini geri al
                print("start_new_sale Debug: İşlem rollback edildi (Satış ID alınamadı).")
                print("SP_SatisBaslat çalıştı ancak yeni satış ID alınamadı (SELECT sonucu bekleniyordu), işlem geri alındı.")
                return None

        except Error as e:
            # callproc sırasında bir hata olursa
            conn.rollback()
            print("start_new_sale Debug: İşlem rollback edildi (callproc hatası).")
            print(f"start_new_sale Hata: SP_SatisBaslat çalıştırma hatası: {e}")
            return None
        finally:
            if cursor:
                cursor.close()

    # DÜZELTME: SP_SatisDetayEkle SQL scriptine göre 3 parametre alıyor.
    def add_sale_detail(self, satis_id, urun_id, satilan_miktar):
        """SP_SatisDetayEkle saklı yordamını çağırır."""
        args = (satis_id, urun_id, satilan_miktar)
        print(f"add_sale_detail çağrıldı: args={args}")
        return self.execute_procedure("SP_SatisDetayEkle", args)

    # Raporlama İçin Metodlar
    def get_all_sales(self):
        """SP_TumSatislarıGetir saklı yordamını çağırır ve tüm satışları döndürür."""
        return self.fetch_procedure("SP_TumSatislarıGetir")

    def get_sale_details(self, satis_id):
        """SP_SatisDetaylariGetir saklı yordamını çağırır ve belirli bir satışın detaylarını döndürür."""
        args = (satis_id,)
        return self.fetch_procedure("SP_SatisDetaylariniGetir", args)

    def get_product_by_name(self, product_name):
        """Ürün adına göre ürün bilgilerini getirir."""
        try:
            cursor = self._connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM urunler WHERE urun_ad LIKE %s", (f"%{product_name}%",))
            product = cursor.fetchone()
            cursor.close()
            return product
        except Exception as e:
            print(f"Ürün adı ile arama hatası: {e}")
            return None

    def get_products_by_name(self, product_name):
        """Ürün adına göre ürün bilgilerini getirir (birden fazla sonuç dönebilir)."""
        try:
            cursor = self._connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM urunler WHERE urun_ad LIKE %s", (f"%{product_name}%",))
            products = cursor.fetchall()
            cursor.close()
            return products
        except Exception as e:
            print(f"Ürün adı ile arama hatası: {e}")
            return []

    def get_product_by_id(self, product_id):
        """Ürün ID'sine göre ürün bilgilerini getirir."""
        try:
            cursor = self._connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM urunler WHERE urun_id = %s", (product_id,))
            product = cursor.fetchone()
            cursor.close()
            return product
        except Exception as e:
            print(f"Ürün ID ile arama hatası: {e}")
            return None

    def get_all_customers(self):
        """Tüm müşterileri getirir."""
        try:
            cursor = self._connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT * FROM veresiye_musteriler 
                ORDER BY ad_soyad
            """)
            customers = cursor.fetchall()
            cursor.close()
            return customers
        except Exception as e:
            print(f"Müşteri listesi alınırken hata: {e}")
            return []

    def get_all_credit_sales(self, customer_id=None):
        """Tüm veresiye satışları getirir."""
        try:
            cursor = self._connection.cursor(dictionary=True)
            if customer_id:
                cursor.execute("""
                    SELECT vs.*, vm.ad_soyad as musteri_adi 
                    FROM veresiye_satislar vs
                    JOIN veresiye_musteriler vm ON vs.musteri_id = vm.musteri_id
                    WHERE vs.musteri_id = %s
                    ORDER BY vs.created_at DESC
                """, (customer_id,))
            else:
                cursor.execute("""
                    SELECT vs.*, vm.ad_soyad as musteri_adi 
                    FROM veresiye_satislar vs
                    JOIN veresiye_musteriler vm ON vs.musteri_id = vm.musteri_id
                    ORDER BY vs.created_at DESC
                """)
            sales = cursor.fetchall()
            cursor.close()
            return sales
        except Exception as e:
            print(f"Veresiye satış listesi alınırken hata: {e}")
            return []

    def add_customer(self, customer_data):
        """Yeni müşteri ekler."""
        try:
            cursor = self._connection.cursor()
            cursor.execute("""
                INSERT INTO veresiye_musteriler 
                (ad_soyad, telefon, adres, son_odeme_tarihi)
                VALUES (%s, %s, %s, %s)
            """, (
                customer_data['ad_soyad'],
                customer_data['telefon'],
                customer_data['adres'],
                customer_data['son_odeme_tarihi']
            ))
            self._connection.commit()
            cursor.close()
            return True
        except Exception as e:
            print(f"Müşteri eklenirken hata: {e}")
            return False

    def delete_customer(self, customer_id, debt_paid=False):
        """
        Müşteriyi siler.
        Args:
            customer_id: Silinecek müşterinin ID'si
            debt_paid: Borç alındı mı? True ise satış geçmişine eklenir
        """
        try:
            cursor = self._connection.cursor()
            
            # Önce müşterinin borcu var mı kontrol et
            cursor.execute("""
                SELECT toplam_borc 
                FROM veresiye_musteriler 
                WHERE musteri_id = %s
            """, (customer_id,))
            
            result = cursor.fetchone()
            if not result:
                print(f"Müşteri bulunamadı: {customer_id}")
                return False
                
            total_debt = float(result[0])
            
            # Borç varsa ve alındıysa, satış geçmişine ekle
            if total_debt > 0 and debt_paid:
                # Borç ödemesini satış olarak kaydet
                cursor.execute("""
                    INSERT INTO satislar 
                    (satis_tarih_saat)
                    VALUES (NOW())
                """)
            
            # Müşterinin veresiye satışlarını sil
            cursor.execute("""
                DELETE FROM veresiye_satislar 
                WHERE musteri_id = %s
            """, (customer_id,))
            
            # Müşteriyi sil
            cursor.execute("""
                DELETE FROM veresiye_musteriler 
                WHERE musteri_id = %s
            """, (customer_id,))
            
            self._connection.commit()
            cursor.close()
            return True
        except Exception as e:
            print(f"Müşteri silinirken hata: {e}")
            return False

    def add_payment(self, payment_data):
        """Veresiye satışına ödeme ekler."""
        try:
            cursor = self._connection.cursor()
            
            # Ödeme ekle
            cursor.execute("""
                INSERT INTO veresiye_odemeler 
                (veresiye_satis_id, odeme_miktari, aciklama)
                VALUES (%s, %s, %s)
            """, (
                payment_data['veresiye_satis_id'],
                payment_data['odeme_miktari'],
                payment_data['aciklama']
            ))
            
            # Veresiye satışını güncelle
            cursor.execute("""
                UPDATE veresiye_satislar 
                SET odenen_miktar = odenen_miktar + %s,
                    kalan_borc = borc_miktari - (odenen_miktar + %s),
                    odendi = (borc_miktari - (odenen_miktar + %s)) <= 0
                WHERE veresiye_satis_id = %s
            """, (
                payment_data['odeme_miktari'],
                payment_data['odeme_miktari'],
                payment_data['odeme_miktari'],
                payment_data['veresiye_satis_id']
            ))
            
            # Müşterinin toplam borcunu güncelle
            cursor.execute("""
                UPDATE veresiye_musteriler vm
                JOIN veresiye_satislar vs ON vm.musteri_id = vs.musteri_id
                SET vm.toplam_borc = (
                    SELECT SUM(kalan_borc)
                    FROM veresiye_satislar
                    WHERE musteri_id = vm.musteri_id
                )
                WHERE vs.veresiye_satis_id = %s
            """, (payment_data['veresiye_satis_id'],))
            
            self._connection.commit()
            cursor.close()
            return True
        except Exception as e:
            print(f"Ödeme eklenirken hata: {e}")
            return False

    def add_credit_sale(self, sale_data):
        """Yeni veresiye satış ekler."""
        try:
            cursor = self._connection.cursor()
            
            # Tarih formatını düzelt - eğer string ise direkt kullan, datetime ise formatla
            if isinstance(sale_data['satis_tarih_saat'], str):
                formatted_date = sale_data['satis_tarih_saat']
            else:
                formatted_date = sale_data['satis_tarih_saat'].strftime('%Y-%m-%d %H:%M:%S')
            
            # Önce normal satışı ekle
            cursor.execute("""
                INSERT INTO satislar 
                (satis_tarih_saat)
                VALUES (%s)
            """, (formatted_date,))
            
            satis_id = cursor.lastrowid
            
            # Veresiye satışı ekle
            cursor.execute("""
                INSERT INTO veresiye_satislar 
                (musteri_id, satis_id, borc_miktari, kalan_borc, son_odeme_tarihi)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                sale_data['musteri_id'],
                satis_id,
                sale_data['toplam_tutar'],  # borc_miktari olarak kullan
                sale_data['toplam_tutar'],  # kalan_borc olarak kullan
                sale_data['son_odeme_tarihi']
            ))
            
            # Müşterinin toplam borcunu güncelle
            cursor.execute("""
                UPDATE veresiye_musteriler
                SET toplam_borc = toplam_borc + %s
                WHERE musteri_id = %s
            """, (sale_data['toplam_tutar'], sale_data['musteri_id']))
            
            self._connection.commit()
            cursor.close()
            return True
        except Exception as e:
            print(f"Veresiye satış eklenirken hata: {e}")
            return False

# Veritabanı ayarları
DB_CONFIG = {
    'host': 'localhost',
    'database': 'veritabani_projedb', # <-- Veritabanı adınız
    'user': 'root', # <-- MySQL kullanıcı adınız
    'password': 'Bb5414114104!' # <-- Şifreniz buraya
}