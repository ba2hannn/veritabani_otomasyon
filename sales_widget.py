# sales_widget.py - GÜNCEL HALİ (Argüman Sayısı Düzeltildi)

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QAbstractItemView, QDialog, QRadioButton, QButtonGroup,
    QComboBox, QDateEdit
)
from PyQt5.QtCore import Qt, pyqtSignal, QDate
from PyQt5.QtGui import QDoubleValidator, QIntValidator, QColor
from datetime import datetime
# DatabaseManager import edildiği için database.py'deki DB_CONFIG'e gerek yok burada

class PaymentDialog(QDialog):
    def __init__(self, total_amount, db_manager, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Ödeme")
        self.total_amount = float(total_amount)  # Decimal'i float'a çevir
        self.db_manager = db_manager
        self.payment_type = None
        self.selected_customer = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        # Toplam tutar gösterimi
        total_label = QLabel(f"Toplam Tutar: {self.total_amount:.2f} TL")
        total_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(total_label)
        
        # Ödeme türü seçimi
        payment_group = QButtonGroup(self)
        self.cash_radio = QRadioButton("Nakit")
        self.card_radio = QRadioButton("Kredi Kartı")
        self.credit_radio = QRadioButton("Veresiye")
        payment_group.addButton(self.cash_radio)
        payment_group.addButton(self.card_radio)
        payment_group.addButton(self.credit_radio)
        
        payment_layout = QHBoxLayout()
        payment_layout.addWidget(self.cash_radio)
        payment_layout.addWidget(self.card_radio)
        payment_layout.addWidget(self.credit_radio)
        layout.addLayout(payment_layout)
        
        # Nakit ödeme için alınan tutar girişi
        self.cash_input_layout = QHBoxLayout()
        self.cash_input_layout.addWidget(QLabel("Alınan Tutar:"))
        self.cash_input = QLineEdit()
        self.cash_input.setValidator(QDoubleValidator(0.0, 999999.99, 2))
        self.cash_input_layout.addWidget(self.cash_input)
        self.cash_input_layout.addWidget(QLabel("TL"))
        layout.addLayout(self.cash_input_layout)
        
        # Para üstü gösterimi
        self.change_label = QLabel("Para Üstü: 0.00 TL")
        self.change_label.setStyleSheet("font-size: 14px;")
        layout.addWidget(self.change_label)
        
        # Veresiye müşteri seçimi
        self.customer_layout = QHBoxLayout()
        self.customer_layout.addWidget(QLabel("Müşteri:"))
        self.customer_combo = QComboBox()
        self.customer_combo.setEnabled(False)
        self.customer_layout.addWidget(self.customer_combo)
        self.add_customer_button = QPushButton("+")
        self.add_customer_button.setEnabled(False)
        self.customer_layout.addWidget(self.add_customer_button)
        layout.addLayout(self.customer_layout)
        
        # Son ödeme tarihi
        self.payment_date_layout = QHBoxLayout()
        self.payment_date_layout.addWidget(QLabel("Son Ödeme Tarihi:"))
        self.payment_date = QDateEdit()
        self.payment_date.setDate(QDate.currentDate().addDays(30))
        self.payment_date.setCalendarPopup(True)
        self.payment_date.setEnabled(False)
        self.payment_date_layout.addWidget(self.payment_date)
        layout.addLayout(self.payment_date_layout)
        
        # Butonlar
        button_layout = QHBoxLayout()
        self.confirm_button = QPushButton("Onayla")
        self.cancel_button = QPushButton("İptal")
        button_layout.addWidget(self.confirm_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
        # Sinyal bağlantıları
        self.cash_radio.toggled.connect(self.on_payment_type_changed)
        self.card_radio.toggled.connect(self.on_payment_type_changed)
        self.credit_radio.toggled.connect(self.on_payment_type_changed)
        self.cash_input.textChanged.connect(self.calculate_change)
        self.confirm_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)
        self.add_customer_button.clicked.connect(self.add_customer)
        
        # Müşteri listesini yükle
        self.load_customers()
        
        # Varsayılan olarak nakit seçili
        self.cash_radio.setChecked(True)
        
    def load_customers(self):
        """Müşteri listesini yükler"""
        customers = self.db_manager.get_all_customers()
        self.customer_combo.clear()
        for customer in customers:
            self.customer_combo.addItem(f"{customer['ad_soyad']} - {customer['telefon']}", customer['musteri_id'])
        
    def add_customer(self):
        """Yeni müşteri ekler"""
        dialog = AddCustomerDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            customer_data = {
                'ad_soyad': dialog.name_input.text(),
                'telefon': dialog.phone_input.text(),
                'adres': dialog.address_input.text(),
                'son_odeme_tarihi': dialog.payment_date.date().toString("yyyy-MM-dd")
            }
            
            if self.db_manager.add_customer(customer_data):
                self.load_customers()
                QMessageBox.information(self, "Başarılı", "Müşteri başarıyla eklendi.")
            else:
                QMessageBox.warning(self, "Hata", "Müşteri eklenirken bir hata oluştu.")
        
    def on_payment_type_changed(self):
        is_cash = self.cash_radio.isChecked()
        is_credit = self.credit_radio.isChecked()
        
        self.cash_input.setEnabled(is_cash)
        self.customer_combo.setEnabled(is_credit)
        self.add_customer_button.setEnabled(is_credit)
        self.payment_date.setEnabled(is_credit)
        
        if is_cash:
            self.cash_input.setText("")
            self.change_label.setText("Para Üstü: 0.00 TL")
            self.confirm_button.setEnabled(False)
        elif self.card_radio.isChecked():
            self.cash_input.setText(f"{self.total_amount:.2f}")
            self.change_label.setText("Para Üstü: 0.00 TL")
            self.confirm_button.setEnabled(True)
        else:  # Veresiye
            self.cash_input.setText(f"{self.total_amount:.2f}")
            self.change_label.setText("Para Üstü: 0.00 TL")
            self.confirm_button.setEnabled(self.customer_combo.currentIndex() >= 0)
            
    def calculate_change(self):
        if not self.cash_radio.isChecked():
            return
            
        try:
            received = float(self.cash_input.text() or 0)
            change = received - self.total_amount
            self.change_label.setText(f"Para Üstü: {change:.2f} TL")
            
            # Para üstü negatifse veya yetersizse butonu devre dışı bırak
            self.confirm_button.setEnabled(change >= 0)
        except ValueError:
            self.change_label.setText("Para Üstü: 0.00 TL")
            self.confirm_button.setEnabled(False)
            
    def get_payment_info(self):
        payment_type = 'cash' if self.cash_radio.isChecked() else 'card' if self.card_radio.isChecked() else 'credit'
        received_amount = float(self.cash_input.text() or 0) if self.cash_radio.isChecked() else self.total_amount
        
        payment_info = {
            'type': payment_type,
            'received_amount': received_amount,
            'change': float(self.cash_input.text() or 0) - self.total_amount if self.cash_radio.isChecked() else 0
        }
        
        if payment_type == 'credit':
            payment_info.update({
                'customer_id': self.customer_combo.currentData(),
                'payment_date': self.payment_date.date().toString("yyyy-MM-dd")
            })
        
        return payment_info

class SalesWidget(QWidget):
    # Satış tamamlandığında Ürün Yönetimi sekmesindeki stoğu güncellemek için sinyal
    sale_completed = pyqtSignal()

    def __init__(self, db_manager):
        super().__init__()

        self.db_manager = db_manager
        self.current_basket = [] # Sepetimiz: [{'product': {...}, 'quantity': x, 'subtotal': y}, ...]
        self.found_product_data = None # Barkod okutulduğunda bulunan ürünün geçici bilgisi (Dictionary veya None)

        self.init_ui()
        self.update_basket_display() # Başlangıçta boş sepeti göster
        self.calculate_total() # Başlangıçta toplamı 0.00 göster


    def init_ui(self):
        """Arayüz bileşenlerini oluşturur ve düzenler"""
        main_layout = QVBoxLayout()

        # --- Ürün Arama ve Miktar Giriş Alanı ---
        search_layout = QHBoxLayout()
        self.barkod_input = QLineEdit()
        self.barkod_input.setPlaceholderText("Barkod veya Ürün Adı Girin")
        self.quantity_input = QLineEdit("1")
        self.quantity_input.setValidator(QIntValidator(1, 999999))

        self.search_button = QPushButton("Ürünü Bul")
        self.add_to_basket_button = QPushButton("Sepete Ekle")

        search_layout.addWidget(QLabel("Barkod/Ürün:"))
        search_layout.addWidget(self.barkod_input)
        search_layout.addWidget(self.search_button)
        search_layout.addWidget(QLabel("Miktar:"))
        search_layout.addWidget(self.quantity_input)
        search_layout.addWidget(self.add_to_basket_button)

        main_layout.addLayout(search_layout)

        # Arama sonuçları için liste görünümü
        self.search_results_table = QTableWidget()
        self.search_results_table.setColumnCount(4)
        self.search_results_table.setHorizontalHeaderLabels(["ID", "Ürün Adı", "Fiyat", "Stok"])
        self.search_results_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.search_results_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.search_results_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.search_results_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.search_results_table.setColumnHidden(0, True)  # ID kolonunu gizle
        self.search_results_table.itemSelectionChanged.connect(self.on_search_result_selected)
        main_layout.addWidget(self.search_results_table)

        # Bulunan ürün bilgisini göstermek için etiket
        self.found_product_label = QLabel("Seçilen Ürün: Yok")
        main_layout.addWidget(self.found_product_label)


        # --- Sepet Tablosu ---
        self.basket_table = QTableWidget()
        self.basket_table.setColumnCount(5)
        # Tablo başlıkları, kullanıcının gördüğü, SP parametreleriyle birebir aynı olmak zorunda değil.
        self.basket_table.setHorizontalHeaderLabels(["ID", "Ürün Adı", "Miktar", "Birim Fiyat", "Alt Toplam"])
        self.basket_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.basket_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.basket_table.setSelectionMode(QAbstractItemView.SingleSelection)
        # ID kolonunu gizle
        self.basket_table.setColumnHidden(0, True)

        main_layout.addWidget(self.basket_table)

        # --- Toplam Tutar ve Satış Butonları ---
        total_layout = QHBoxLayout()
        self.total_label = QLabel("Toplam Tutar: 0.00 TL")
        self.total_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        
        # Sepetten ürün silme butonu
        self.remove_item_button = QPushButton("Seçili Ürünü Sil")
        self.remove_item_button.setEnabled(False)  # Başlangıçta devre dışı
        
        self.clear_basket_button = QPushButton("Sepeti Temizle")
        self.complete_sale_button = QPushButton("Satışı Tamamla")

        total_layout.addWidget(self.total_label)
        total_layout.addStretch()
        total_layout.addWidget(self.remove_item_button)
        total_layout.addWidget(self.clear_basket_button)
        total_layout.addWidget(self.complete_sale_button)

        main_layout.addLayout(total_layout)

        self.setLayout(main_layout)

        # --- Sinyal Bağlantıları ---
        self.search_button.clicked.connect(self.search_product)
        self.barkod_input.returnPressed.connect(self.search_product)
        self.add_to_basket_button.clicked.connect(self.add_to_basket)
        self.complete_sale_button.clicked.connect(self.complete_sale)
        self.clear_basket_button.clicked.connect(self.clear_basket)
        self.remove_item_button.clicked.connect(self.remove_from_basket)
        self.basket_table.itemSelectionChanged.connect(self.update_remove_button_state)


    def search_product(self):
        """Barkod veya ürün adıyla ürünleri veritabanında arar."""
        search_text = self.barkod_input.text().strip()
        if not search_text:
            self.found_product_label.setText("Seçilen Ürün: Lütfen barkod veya ürün adı girin.")
            self.found_product_data = None
            self.search_results_table.setRowCount(0)
            return

        print(f"Ürün aranıyor: {search_text}")
        
        # Önce barkod ile ara
        product = self.db_manager.get_product_by_barkod(search_text)
        if product:
            # Barkod ile tam eşleşme bulunduysa direkt göster
            self.found_product_data = product
            self.show_product_info(product)
            self.search_results_table.setRowCount(0)
        else:
            # Barkod ile bulunamazsa ürün adı ile ara
            products = self.db_manager.get_products_by_name(search_text)
            if products:
                self.display_search_results(products)
            else:
                self.found_product_label.setText(f"Ürün bulunamadı: '{search_text}'")
                self.found_product_label.setStyleSheet("color: red;")
                self.found_product_data = None
                self.search_results_table.setRowCount(0)

    def display_search_results(self, products):
        """Arama sonuçlarını tabloda gösterir."""
        self.search_results_table.setRowCount(len(products))
        for row_index, product in enumerate(products):
            self.search_results_table.setItem(row_index, 0, QTableWidgetItem(str(product.get('urun_id', ''))))
            self.search_results_table.setItem(row_index, 1, QTableWidgetItem(str(product.get('urun_ad', ''))))
            self.search_results_table.setItem(row_index, 2, QTableWidgetItem(f"{product.get('satis_fiyat', 0.0):.2f} TL"))
            
            # Stok miktarı hücresi
            stok_miktari = product.get('stok_miktari', 0)
            stok_item = QTableWidgetItem(str(stok_miktari))
            if stok_miktari <= 5:
                stok_item.setBackground(QColor(255, 200, 200))
                stok_item.setToolTip(f"Düşük Stok! ({stok_miktari} adet kaldı)")
            self.search_results_table.setItem(row_index, 3, stok_item)

    def on_search_result_selected(self):
        """Arama sonuçlarından bir ürün seçildiğinde çağrılır."""
        selected_items = self.search_results_table.selectedItems()
        if selected_items:
            row = selected_items[0].row()
            product_id = int(self.search_results_table.item(row, 0).text())
            product = self.db_manager.get_product_by_id(product_id)
            if product:
                self.found_product_data = product
                self.show_product_info(product)

    def show_product_info(self, product):
        """Seçilen ürünün bilgilerini gösterir."""
        stok_miktari = product.get('stok_miktari', 0)
        
        # Stok durumuna göre renk ve uyarı mesajı belirle
        if stok_miktari <= 5:
            color = "orange"
            warning = " (Düşük Stok!)"
        else:
            color = "black"
            warning = ""
        
        # Bulunan ürün bilgisini etikette göster
        self.found_product_label.setText(
            f"Seçilen Ürün: {product.get('urun_ad')} "
            f"- Fiyat: {product.get('satis_fiyat', 0.0):.2f} TL "
            f"- Stok: {stok_miktari} Adet{warning}"
        )
        self.found_product_label.setStyleSheet(f"color: {color};")
        
        # Düşük stok uyarısı göster
        if stok_miktari <= 5:
            QMessageBox.warning(self, "Düşük Stok Uyarısı", 
                              f"{product.get('urun_ad')} ürününün stoğu azalıyor! "
                              f"Kalan stok: {stok_miktari} adet")


    def add_to_basket(self):
        """Bulunan ürünü sepete ekler veya miktarını günceller."""
        if not self.found_product_data:
            QMessageBox.warning(self, "Uyarı", "Lütfen önce bir ürün bulun.")
            return

        quantity_str = self.quantity_input.text().strip()
        if not quantity_str:
             QMessageBox.warning(self, "Uyarı", "Lütfen miktar girin.")
             return

        try:
             quantity = int(quantity_str)
             if quantity <= 0:
                  raise ValueError
        except ValueError:
             QMessageBox.warning(self, "Uyarı", "Miktar geçerli bir tam sayı olmalıdır (En az 1).")
             return

        # Stok kontrolü
        # Sepete eklerken veya miktarı artırırken stok kontrolü yaparız.
        # Satış tamamlandığında (DB'ye kaydederken) stoklar DÜŞECEK.
        available_stock = self.found_product_data.get('stok_miktari', 0)

        urun_id = self.found_product_data.get('urun_id')
        urun_satis_fiyat_at_add_time = self.found_product_data.get('satis_fiyat', 0.0)

        found_in_basket_index = -1
        for i, item in enumerate(self.current_basket):
            if item['product'].get('urun_id') == urun_id:
                found_in_basket_index = i
                break

        if found_in_basket_index != -1:
            # Ürün sepette mevcut, miktarı güncelle
            item = self.current_basket[found_in_basket_index]
            new_quantity = item['quantity'] + quantity
            # Güncellenmiş miktar stoktan fazla mı?
            if new_quantity > available_stock:
                 QMessageBox.warning(self, "Uyarı", f"Bu üründen sepette zaten {item['quantity']} adet var. Toplam miktar ({new_quantity}) stoktan ({available_stock}) fazla olamaz.")
                 return

            item['quantity'] = new_quantity
            # Alt toplamı, sepete EKLENME anındaki fiyatı üzerinden tekrar hesapla
            item['subtotal'] = item['quantity'] * item['product'].get('satis_fiyat', 0.0) # Fiyatı sepetteki kopyadan al
            print(f"Sepetteki '{item['product'].get('urun_ad')}' miktarı {new_quantity} olarak güncellendi.")

        else:
            # İlk eklemede de stok kontrolü yapıyoruz
            if quantity > available_stock:
                 QMessageBox.warning(self, "Uyarı", f"Yetersiz stok! Mevcut stok: {available_stock} Adet")
                 return

            # Ürün sepette yok, yeni öğe olarak ekle
            subtotal = quantity * urun_satis_fiyat_at_add_time
            self.current_basket.append({
                'product': self.found_product_data.copy(), # Ürün bilgilerinin bir kopyasını sakla (fiyat değişse bile sepetteki sabit kalsın)
                'quantity': quantity,
                'subtotal': subtotal
            })
            print(f"'{self.found_product_data.get('urun_ad')}' sepete eklendi. Miktar: {quantity}")

        # Sepet görüntüsünü ve toplamı güncelle
        self.update_basket_display()
        self.calculate_total()

        # Giriş alanlarını ve bulunan ürün bilgisini temizle
        self.barkod_input.clear()
        self.quantity_input.setText("1")
        self.found_product_label.setText("Seçilen Ürün: Yok")
        self.found_product_label.setStyleSheet("color: black;")
        self.found_product_data = None


    def update_basket_display(self):
        """Mevcut sepet listesine göre tabloyu günceller."""
        self.basket_table.setRowCount(0) # Tabloyu temizle

        if self.current_basket:
            self.basket_table.setRowCount(len(self.current_basket))
            for row_index, item in enumerate(self.current_basket):
                product = item['product'] # Sepette sakladığımız ürün dictionary'si
                quantity = item['quantity']
                subtotal = item['subtotal']

                self.basket_table.setItem(row_index, 0, QTableWidgetItem(str(product.get('urun_id', '')))) # ID (Gizli)
                self.basket_table.setItem(row_index, 1, QTableWidgetItem(str(product.get('urun_ad', '')))) # Ürün Adı
                self.basket_table.setItem(row_index, 2, QTableWidgetItem(str(quantity)))                  # Miktar
                # Sepetteki ürün bilgisinden satış fiyatını al (ekleme anındaki fiyat)
                self.basket_table.setItem(row_index, 3, QTableWidgetItem(f"{product.get('satis_fiyat', 0.0):.2f}")) # Birim Fiyat
                self.basket_table.setItem(row_index, 4, QTableWidgetItem(f"{subtotal:.2f}"))             # Alt Toplam

                # Miktar, Birim Fiyat ve Alt Toplamı sağa hizala
                self.basket_table.item(row_index, 2).setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.basket_table.item(row_index, 3).setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.basket_table.item(row_index, 4).setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)


    def calculate_total(self):
        """Sepetin toplam tutarını hesaplar ve etiketi günceller."""
        total = sum(item['subtotal'] for item in self.current_basket)
        self.total_label.setText(f"Toplam Tutar: {total:.2f} TL")


    def clear_basket(self):
        """Sepeti ve tabloyu temizler."""
        if self.current_basket: # Sepet boş değilse onayla
             reply = QMessageBox.question(self, 'Onay',
                                       "Sepeti temizlemek istediğinize emin misiniz?",
                                       QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
             if reply == QMessageBox.No:
                  return

        self.current_basket = []
        self.update_basket_display()
        self.calculate_total()
        self.barkod_input.clear()
        self.quantity_input.setText("1")
        self.found_product_label.setText("Seçilen Ürün: Yok")
        self.found_product_label.setStyleSheet("color: black;")
        self.found_product_data = None
        print("Sepet temizlendi.")


    def complete_sale(self):
        """Sepetteki ürünleri veritabanına satış olarak kaydeder."""
        if not self.current_basket:
            QMessageBox.warning(self, "Uyarı", "Sepet boş. Satış yapılamaz.")
            return

        # Toplam tutarı hesapla
        total = sum(item['subtotal'] for item in self.current_basket)
        
        # Ödeme dialogunu göster
        payment_dialog = PaymentDialog(total, self.db_manager, self)
        if payment_dialog.exec_() != QDialog.Accepted:
            print("Satış işlemi iptal edildi.")
            return
        
        # Ödeme bilgilerini al
        payment_info = payment_dialog.get_payment_info()
        
        # Yeni satış başlat ve satış ID'sini al
        print("Satış tamamlanıyor...")
        satis_id = self.db_manager.start_new_sale()

        if satis_id is None:
            QMessageBox.critical(self, "Hata", "Satış başlatılırken bir hata oluştu veya Satış ID alınamadı. İşlem geri alındı. Konsolu kontrol edin.")
            return

        # Her sepet öğesini satış detayları olarak kaydet
        all_details_added_successfully = True
        failed_items = []

        for item in self.current_basket:
            product_data = item['product']
            urun_id = product_data.get('urun_id')
            quantity = item['quantity']
            
            success = self.db_manager.add_sale_detail(satis_id, urun_id, quantity)
            
            if not success:
                all_details_added_successfully = False
                failed_items.append(product_data.get('urun_ad', f"ID:{urun_id}"))
                print(f"Hata: Satış detayı eklenemedi (Ürün ID: {urun_id}, Satış ID: {satis_id}).")

        if all_details_added_successfully:
            # Veresiye satışı ise veresiye tablosuna ekle
            if payment_info['type'] == 'credit':
                credit_sale_data = {
                    'satis_tarih_saat': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'toplam_tutar': total,
                    'musteri_id': payment_info['customer_id'],
                    'son_odeme_tarihi': payment_info['payment_date']
                }
                
                if not self.db_manager.add_credit_sale(credit_sale_data):
                    QMessageBox.warning(self, "Uyarı", "Satış tamamlandı ancak veresiye kaydı eklenemedi.")
            
            # Ödeme türüne göre başarı mesajı
            payment_type_text = "Nakit" if payment_info['type'] == 'cash' else "Kredi Kartı" if payment_info['type'] == 'card' else "Veresiye"
            success_message = f"Satış başarıyla tamamlandı.\nÖdeme Türü: {payment_type_text}"
            if payment_info['type'] == 'cash':
                success_message += f"\nAlınan: {payment_info['received_amount']:.2f} TL"
                success_message += f"\nPara Üstü: {payment_info['change']:.2f} TL"
            elif payment_info['type'] == 'card':
                success_message += f"\nKredi Kartı: {payment_info['received_amount']:.2f} TL"
            else:  # Veresiye
                success_message += f"\nVeresiye: {payment_info['received_amount']:.2f} TL"
                success_message += f"\nSon Ödeme: {payment_info['payment_date']}"
            
            QMessageBox.information(self, "Başarılı", success_message)
            self.clear_basket()
            self.sale_completed.emit()
        else:
            error_message = "Satış tamamlandı ancak bazı ürün detayları eklenemedi:\n"
            error_message += ", ".join(failed_items)
            error_message += "\nLütfen konsolu ve veritabanını kontrol edin."
            QMessageBox.warning(self, "Hata/Uyarı", error_message)
            self.clear_basket()
            self.sale_completed.emit()


    def update_remove_button_state(self):
        """Sepet tablosunda seçili satır varsa silme butonunu aktif eder."""
        self.remove_item_button.setEnabled(len(self.basket_table.selectedItems()) > 0)

    def remove_from_basket(self):
        """Sepetten seçili ürünü kaldırır."""
        selected_rows = self.basket_table.selectedItems()
        if not selected_rows:
            return
        
        # Seçili satırın indeksini al
        row = selected_rows[0].row()
        
        # Onay al
        product_name = self.basket_table.item(row, 1).text()
        reply = QMessageBox.question(self, 'Onay',
                                   f"'{product_name}' ürününü sepetten çıkarmak istediğinize emin misiniz?",
                                   QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        
        if reply == QMessageBox.No:
            return
        
        # Ürünü sepetten kaldır
        self.current_basket.pop(row)
        
        # Tabloyu ve toplamı güncelle
        self.update_basket_display()
        self.calculate_total()
        
        # Eğer sepet boşsa silme butonunu devre dışı bırak
        if not self.current_basket:
            self.remove_item_button.setEnabled(False)