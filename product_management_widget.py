# product_management_widget.py

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox
)
from PyQt5.QtGui import QDoubleValidator, QIntValidator, QColor # Sayısal doğrulayıcılar
from PyQt5.QtCore import Qt # Hizalama için

class ProductManagementWidget(QWidget):
    def __init__(self, db_manager):
        super().__init__()

        self.db_manager = db_manager # DatabaseManager örneğini al
        self.selected_product_id = None # Güncelleme/silme için seçili ürün ID'si
        self.all_products = [] # Tüm ürünlerin listesi (filtreleme için)
        self.low_stock_threshold = 5 # Düşük stok eşiği

        self.init_ui()
        self.load_products() # Widget oluşturulduğunda ürünleri yükle

    def init_ui(self):
        """Arayüz bileşenlerini oluşturur ve düzenler"""
        layout = QVBoxLayout()

        # Ürün Bilgileri Giriş Alanları ve Butonlar
        form_button_layout = QVBoxLayout()

        # Form Alanları
        form_layout = QFormLayout()
        self.urun_ad_input = QLineEdit()
        self.barkod_no_input = QLineEdit()
        self.alis_fiyat_input = QLineEdit()
        self.satis_fiyat_input = QLineEdit()
        self.stok_miktari_input = QLineEdit()

        # Sayısal girişler için doğrulayıcı ekle (Sadece pozitif sayılara izin verelim)
        self.alis_fiyat_input.setValidator(QDoubleValidator(0.0, 99999.99, 2)) # Decimal(10, 2) uyumlu
        self.satis_fiyat_input.setValidator(QDoubleValidator(0.0, 99999.99, 2)) # Decimal(10, 2) uyumlu
        self.stok_miktari_input.setValidator(QIntValidator(0, 999999999)) # INT uyumlu

        form_layout.addRow(QLabel("Ürün Adı:"), self.urun_ad_input)
        form_layout.addRow(QLabel("Barkod No:"), self.barkod_no_input)
        form_layout.addRow(QLabel("Alış Fiyatı:"), self.alis_fiyat_input)
        form_layout.addRow(QLabel("Satış Fiyatı:"), self.satis_fiyat_input)
        form_layout.addRow(QLabel("Stok Miktarı:"), self.stok_miktari_input)

        form_button_layout.addLayout(form_layout)

        # Butonlar
        button_layout = QHBoxLayout()
        self.add_button = QPushButton("Yeni Ürün Ekle")
        self.update_button = QPushButton("Seçili Ürünü Güncelle")
        self.delete_button = QPushButton("Seçili Ürünü Sil")
        self.refresh_button = QPushButton("Listeyi Yenile")

        button_layout.addWidget(self.add_button)
        button_layout.addWidget(self.update_button)
        button_layout.addWidget(self.delete_button)
        button_layout.addStretch() # Butonları sola yasla
        button_layout.addWidget(self.refresh_button)

        form_button_layout.addLayout(button_layout)

        layout.addLayout(form_button_layout)

        # Arama kutusu
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("Ürün Ara:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Ürün adı veya barkod ile arama yapın...")
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)

        # Ürün Listesi Tablosu
        self.product_table = QTableWidget()
        self.product_table.setColumnCount(6)
        self.product_table.setHorizontalHeaderLabels([
            "ID", "Ürün Adı", "Barkod No", "Alış Fiyatı", "Satış Fiyatı", "Stok Miktarı"
        ])
        self.product_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.product_table.setSelectionBehavior(QTableWidget.SelectRows) 
        self.product_table.setSelectionMode(QTableWidget.SingleSelection)

        layout.addWidget(self.product_table)

        self.setLayout(layout)

        # --- Sinyal Bağlantıları ---
        self.refresh_button.clicked.connect(self.load_products)
        self.product_table.itemSelectionChanged.connect(self.populate_form)
        self.search_input.textChanged.connect(self.filter_products)
        
        # Yeni eklenen buton sinyalleri
        self.add_button.clicked.connect(self.add_product)
        self.update_button.clicked.connect(self.update_product)
        self.delete_button.clicked.connect(self.delete_product)

    def filter_products(self):
        """Arama kutusundaki metne göre ürünleri filtreler"""
        search_text = self.search_input.text().lower().strip()
        
        # Tüm ürünleri göster
        if not search_text:
            self.display_products(self.all_products)
            return
            
        # Filtreleme yap
        filtered_products = []
        for product in self.all_products:
            # Ürün adı veya barkod numarasında arama yap
            if (search_text in product.get('urun_ad', '').lower() or 
                search_text in str(product.get('barkod_no', '')).lower()):
                filtered_products.append(product)
                
        # Filtrelenmiş ürünleri göster
        self.display_products(filtered_products)

    def display_products(self, products):
        """Verilen ürün listesini tabloda gösterir"""
        self.product_table.setRowCount(0)  # Tabloyu temizle
        
        if products:
            self.product_table.setRowCount(len(products))
            for row_index, product in enumerate(products):
                # Ürün bilgilerini tabloya ekle
                self.product_table.setItem(row_index, 0, QTableWidgetItem(str(product.get('urun_id', ''))))
                self.product_table.setItem(row_index, 1, QTableWidgetItem(str(product.get('urun_ad', ''))))
                self.product_table.setItem(row_index, 2, QTableWidgetItem(str(product.get('barkod_no', ''))))
                self.product_table.setItem(row_index, 3, QTableWidgetItem(str(product.get('alis_fiyat', ''))))
                self.product_table.setItem(row_index, 4, QTableWidgetItem(str(product.get('satis_fiyat', ''))))
                
                # Stok miktarı hücresi
                stok_miktari = product.get('stok_miktari', 0)
                stok_item = QTableWidgetItem(str(stok_miktari))
                
                # Düşük stok kontrolü
                if stok_miktari <= self.low_stock_threshold:
                    stok_item.setBackground(QColor(255, 200, 200))  # Açık kırmızı arka plan
                    stok_item.setToolTip(f"Düşük Stok! ({stok_miktari} adet kaldı)")
                
                self.product_table.setItem(row_index, 5, stok_item)
                
                # ID sütununu düzenlenemez yap
                item = self.product_table.item(row_index, 0)
                if item:
                    item.setFlags(item.flags() & ~Qt.ItemIsEditable)

    def load_products(self):
        """Veritabanından tüm ürünleri çeker ve tabloya yükler"""
        print("Ürünler yükleniyor...")
        self.all_products = self.db_manager.get_all_products() # DatabaseManager metodunu çağır
        
        # Arama kutusu boşsa tüm ürünleri göster, değilse filtreleme yap
        if not self.search_input.text().strip():
            self.display_products(self.all_products)
        else:
            self.filter_products()

    def populate_form(self):
        """Tabloda seçilen satırdaki bilgileri input alanlarına doldurur ve selected_product_id'yi ayarlar"""
        selected_items = self.product_table.selectedItems()
        if selected_items:
            # Seçilen satırın ilk öğesi (ID hücresi) üzerinden satır indeksini al
            row = selected_items[0].row()
            
            # Seçilen satırdaki hücrelerden bilgileri al (getItem() ile öğeyi alıp text() ile içeriği alırız)
            urun_id_item = self.product_table.item(row, 0)
            urun_ad_item = self.product_table.item(row, 1)
            barkod_no_item = self.product_table.item(row, 2)
            alis_fiyat_item = self.product_table.item(row, 3)
            satis_fiyat_item = self.product_table.item(row, 4)
            stok_miktari_item = self.product_table.item(row, 5)

            # Öğelerin None olmadığından emin olalım (nadiren olabilir)
            if urun_id_item and urun_ad_item and alis_fiyat_item and satis_fiyat_item and stok_miktari_item:
                urun_id = urun_id_item.text()
                urun_ad = urun_ad_item.text()
                barkod_no = barkod_no_item.text() if barkod_no_item else "" # Barkod boş olabilir
                alis_fiyat = alis_fiyat_item.text()
                satis_fiyat = satis_fiyat_item.text()
                stok_miktari = stok_miktari_item.text()

                # Input alanlarını doldur
                self.urun_ad_input.setText(urun_ad)
                self.barkod_no_input.setText(barkod_no)
                self.alis_fiyat_input.setText(alis_fiyat)
                self.satis_fiyat_input.setText(satis_fiyat)
                self.stok_miktari_input.setText(stok_miktari)
                
                # Seçili ürünün ID'sini sakla (güncelleme/silme için lazım olacak)
                try:
                    self.selected_product_id = int(urun_id) # ID string geliyor, int'e çevir
                except ValueError:
                    self.selected_product_id = None # Çevrilemezse (hata) None yap

            else: # Eğer öğelerden biri bile yoksa veya seçim kaldırıldıysa temizle
                 self.clear_form()

        else:
            # Hiçbir satır seçili değilse form alanlarını ve ID'yi temizle
            self.clear_form()

    def clear_form(self):
         """Input alanlarını ve seçili ürün ID'sini temizler"""
         self.urun_ad_input.clear()
         self.barkod_no_input.clear()
         self.alis_fiyat_input.clear()
         self.satis_fiyat_input.clear()
         self.stok_miktari_input.clear()
         self.selected_product_id = None


    def add_product(self):
        """Yeni ürün bilgilerini alıp veritabanına ekler"""
        urun_ad = self.urun_ad_input.text().strip() # Boşlukları temizle
        barkod_no = self.barkod_no_input.text().strip()
        alis_fiyat_str = self.alis_fiyat_input.text().strip()
        satis_fiyat_str = self.satis_fiyat_input.text().strip()
        stok_miktari_str = self.stok_miktari_input.text().strip()

        # Temel Doğrulama: Gerekli alanlar boş mu?
        if not urun_ad or not alis_fiyat_str or not satis_fiyat_str or not stok_miktari_str:
            QMessageBox.warning(self, "Uyarı", "Ürün Adı, Alış Fiyatı, Satış Fiyatı ve Stok Miktarı boş bırakılamaz.")
            return

        # Sayısal alanları float/int'e çevirirken hata yakalama
        try:
            alis_fiyat = float(alis_fiyat_str.replace(',', '.')) # Küsürat için , yerine . kullanmayı destekle
            satis_fiyat = float(satis_fiyat_str.replace(',', '.'))
            stok_miktari = int(stok_miktari_str)

            if alis_fiyat < 0 or satis_fiyat < 0 or stok_miktari < 0:
                 QMessageBox.warning(self, "Uyarı", "Fiyatlar ve Stok miktarı negatif olamaz.")
                 return

            # Düşük stok uyarısı
            if stok_miktari <= self.low_stock_threshold:
                reply = QMessageBox.question(self, 'Düşük Stok Uyarısı',
                    f"Girdiğiniz stok miktarı ({stok_miktari}) düşük stok eşiğinin ({self.low_stock_threshold}) altında. "
                    "Devam etmek istiyor musunuz?",
                    QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
                
                if reply == QMessageBox.No:
                    return

        except ValueError:
            QMessageBox.warning(self, "Uyarı", "Alış Fiyatı, Satış Fiyatı ve Stok Miktarı geçerli sayısal değerler olmalıdır.")
            return

        # Veritabanına ekleme işlemini başlat
        print("Yeni ürün ekleniyor...")
        success = self.db_manager.add_product(urun_ad, barkod_no if barkod_no else None, # Barkod boşsa None gönder
                                               alis_fiyat, satis_fiyat, stok_miktari)

        if success:
            QMessageBox.information(self, "Başarılı", "Yeni ürün başarıyla eklendi.")
            self.clear_form()      # Formu temizle
            self.load_products()   # Tabloyu yenile
        else:
            # execute_procedure metodu zaten konsola hata mesajını basıyor.
            # Burada kullanıcıya genel bir hata mesajı gösterebiliriz.
            QMessageBox.critical(self, "Hata", "Ürün eklenirken bir hata oluştu. Konsolu kontrol edin.")


    def update_product(self):
        """Seçili ürünün bilgilerini alıp veritabanında günceller"""
        # Güncellenecek bir ürün seçili mi?
        if self.selected_product_id is None:
            QMessageBox.warning(self, "Uyarı", "Lütfen güncellemek için tablodan bir ürün seçin.")
            return

        urun_ad = self.urun_ad_input.text().strip()
        barkod_no = self.barkod_no_input.text().strip()
        alis_fiyat_str = self.alis_fiyat_input.text().strip()
        satis_fiyat_str = self.satis_fiyat_input.text().strip()
        stok_miktari_str = self.stok_miktari_input.text().strip()

        # Temel Doğrulama
        if not urun_ad or not alis_fiyat_str or not satis_fiyat_str or not stok_miktari_str:
            QMessageBox.warning(self, "Uyarı", "Ürün Adı, Alış Fiyatı, Satış Fiyatı ve Stok Miktarı boş bırakılamaz.")
            return

        # Sayısal alanları float/int'e çevirirken hata yakalama
        try:
            alis_fiyat = float(alis_fiyat_str.replace(',', '.'))
            satis_fiyat = float(satis_fiyat_str.replace(',', '.'))
            stok_miktari = int(stok_miktari_str)
            
            if alis_fiyat < 0 or satis_fiyat < 0 or stok_miktari < 0:
                 QMessageBox.warning(self, "Uyarı", "Fiyatlar ve Stok miktarı negatif olamaz.")
                 return

            # Düşük stok uyarısı
            if stok_miktari <= self.low_stock_threshold:
                reply = QMessageBox.question(self, 'Düşük Stok Uyarısı',
                    f"Girdiğiniz stok miktarı ({stok_miktari}) düşük stok eşiğinin ({self.low_stock_threshold}) altında. "
                    "Devam etmek istiyor musunuz?",
                    QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
                
                if reply == QMessageBox.No:
                    return

        except ValueError:
            QMessageBox.warning(self, "Uyarı", "Alış Fiyatı, Satış Fiyatı ve Stok Miktarı geçerli sayısal değerler olmalıdır.")
            return

        # Veritabanında güncelleme işlemini başlat
        print(f"Ürün güncelleniyor (ID: {self.selected_product_id})...")
        success = self.db_manager.update_product(self.selected_product_id, urun_ad, 
                                                  barkod_no if barkod_no else None, # Barkod boşsa None gönder
                                                  alis_fiyat, satis_fiyat, stok_miktari)

        if success:
            QMessageBox.information(self, "Başarılı", "Ürün başarıyla güncellendi.")
            self.clear_form()      # Formu temizle ve seçili ID'yi sıfırla
            self.load_products()   # Tabloyu yenile
        else:
            QMessageBox.critical(self, "Hata", "Ürün güncellenirken bir hata oluştu. Konsolu kontrol edin.")


    def delete_product(self):
        """Seçili ürünü veritabanından siler"""
        # Silinecek bir ürün seçili mi?
        if self.selected_product_id is None:
            QMessageBox.warning(self, "Uyarı", "Lütfen silmek için tablodan bir ürün seçin.")
            return

        # Silme işlemi için onay al
        reply = QMessageBox.question(self, 'Onay', 
                                       f"'{self.urun_ad_input.text()}' ürününü silmek istediğinize emin misiniz?", 
                                       QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            # Veritabanından silme işlemini başlat
            print(f"Ürün siliniyor (ID: {self.selected_product_id})...")
            success = self.db_manager.delete_product(self.selected_product_id)

            if success:
                QMessageBox.information(self, "Başarılı", "Ürün başarıyla silindi.")
                self.clear_form()      # Formu temizle ve seçili ID'yi sıfırla
                self.load_products()   # Tabloyu yenile
            else:
                # ON DELETE RESTRICT kısıtlaması nedeniyle silme işlemi başarısız olabilir.
                # execute_procedure hata mesajını konsola yazdıracaktır.
                # Burada kullanıcıya daha bilgilendirici bir mesaj gösterebiliriz.
                QMessageBox.critical(self, "Hata", 
                                     "Ürün silinirken bir hata oluştu. "
                                     "Ürün hala satışlarda kullanılıyor olabilir. Konsolu kontrol edin.")
        else:
            print("Silme işlemi iptal edildi.")