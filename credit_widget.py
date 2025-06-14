from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QAbstractItemView, QDialog, QDateEdit, QSpinBox,
    QDoubleSpinBox, QTabWidget, QComboBox
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QColor
from decimal import Decimal

class AddCustomerDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Yeni Müşteri Ekle")
        self.init_ui()

    def init_ui(self):
        layout = QFormLayout()
        
        self.name_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.address_input = QLineEdit()
        self.payment_date = QDateEdit()
        self.payment_date.setDate(QDate.currentDate().addDays(30))
        self.payment_date.setCalendarPopup(True)
        
        layout.addRow("Ad Soyad:", self.name_input)
        layout.addRow("Telefon:", self.phone_input)
        layout.addRow("Adres:", self.address_input)
        layout.addRow("Son Ödeme Tarihi:", self.payment_date)
        
        buttons = QHBoxLayout()
        self.save_button = QPushButton("Kaydet")
        self.cancel_button = QPushButton("İptal")
        
        buttons.addWidget(self.save_button)
        buttons.addWidget(self.cancel_button)
        layout.addRow(buttons)
        
        self.setLayout(layout)
        
        self.save_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)

class AddPaymentDialog(QDialog):
    def __init__(self, total_debt, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Ödeme Ekle")
        self.total_debt = total_debt
        self.init_ui()

    def init_ui(self):
        layout = QFormLayout()
        
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setMaximum(self.total_debt)
        self.amount_input.setValue(self.total_debt)
        self.amount_input.setDecimals(2)
        self.amount_input.setSingleStep(10.0)
        
        self.description_input = QLineEdit()
        
        layout.addRow("Ödeme Miktarı:", self.amount_input)
        layout.addRow("Açıklama:", self.description_input)
        
        buttons = QHBoxLayout()
        self.save_button = QPushButton("Kaydet")
        self.cancel_button = QPushButton("İptal")
        
        buttons.addWidget(self.save_button)
        buttons.addWidget(self.cancel_button)
        layout.addRow(buttons)
        
        self.setLayout(layout)
        
        self.save_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)

class CreditWidget(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.init_ui()
        self.load_customers()
        self.load_credit_sales()

    def init_ui(self):
        layout = QVBoxLayout()
        
        # Tab widget oluştur
        self.tab_widget = QTabWidget()
        
        # Müşteriler sekmesi
        customers_tab = QWidget()
        customers_layout = QVBoxLayout()
        
        # Müşteri işlem butonları
        buttons_layout = QHBoxLayout()
        
        add_customer_button = QPushButton("Yeni Müşteri Ekle")
        add_customer_button.clicked.connect(self.add_customer)
        buttons_layout.addWidget(add_customer_button)
        
        self.delete_customer_button = QPushButton("Müşteri Sil")
        self.delete_customer_button.clicked.connect(self.delete_customer)
        self.delete_customer_button.setEnabled(False)  # Başlangıçta devre dışı
        buttons_layout.addWidget(self.delete_customer_button)
        
        buttons_layout.addStretch()
        customers_layout.addLayout(buttons_layout)
        
        # Müşteri tablosu
        self.customers_table = QTableWidget()
        self.customers_table.setColumnCount(6)
        self.customers_table.setHorizontalHeaderLabels([
            "ID", "Ad Soyad", "Telefon", "Adres", "Toplam Borç", "Son Ödeme"
        ])
        self.customers_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.customers_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.customers_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.customers_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.customers_table.setColumnHidden(0, True)  # ID kolonunu gizle
        self.customers_table.itemSelectionChanged.connect(self.on_customer_selected)
        customers_layout.addWidget(self.customers_table)
        
        customers_tab.setLayout(customers_layout)
        
        # Veresiye Satışlar sekmesi
        sales_tab = QWidget()
        sales_layout = QVBoxLayout()
        
        # Filtre seçenekleri
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Durum Filtresi:"))
        
        self.status_filter = QComboBox()
        self.status_filter.addItems(["Tümü", "Ödenmedi", "Ödendi"])
        self.status_filter.currentTextChanged.connect(self.on_status_filter_changed)
        filter_layout.addWidget(self.status_filter)
        filter_layout.addStretch()
        
        sales_layout.addLayout(filter_layout)
        
        # Veresiye satışlar tablosu
        self.sales_table = QTableWidget()
        self.sales_table.setColumnCount(7)
        self.sales_table.setHorizontalHeaderLabels([
            "ID", "Müşteri", "Tarih", "Tutar", "Ödenen", "Kalan", "Durum"
        ])
        self.sales_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.sales_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.sales_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.sales_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.sales_table.setColumnHidden(0, True)  # ID kolonunu gizle
        self.sales_table.itemSelectionChanged.connect(self.on_sale_selected)
        sales_layout.addWidget(self.sales_table)
        
        # Ödeme ekleme butonu
        self.add_payment_button = QPushButton("Ödeme Ekle")
        self.add_payment_button.clicked.connect(self.add_payment)
        self.add_payment_button.setEnabled(False)
        sales_layout.addWidget(self.add_payment_button)
        
        sales_tab.setLayout(sales_layout)
        
        # Sekmeleri ekle
        self.tab_widget.addTab(customers_tab, "Müşteriler")
        self.tab_widget.addTab(sales_tab, "Veresiye Satışlar")
        
        layout.addWidget(self.tab_widget)
        self.setLayout(layout)

    def load_customers(self):
        """Müşteri listesini yükler"""
        customers = self.db_manager.get_all_customers()
        self.customers_table.setRowCount(len(customers))
        
        for row, customer in enumerate(customers):
            self.customers_table.setItem(row, 0, QTableWidgetItem(str(customer['musteri_id'])))
            self.customers_table.setItem(row, 1, QTableWidgetItem(customer['ad_soyad']))
            self.customers_table.setItem(row, 2, QTableWidgetItem(customer['telefon']))
            self.customers_table.setItem(row, 3, QTableWidgetItem(customer['adres']))
            self.customers_table.setItem(row, 4, QTableWidgetItem(f"{customer['toplam_borc']:.2f} TL"))
            self.customers_table.setItem(row, 5, QTableWidgetItem(str(customer['son_odeme_tarihi'])))

    def load_credit_sales(self, customer_id=None):
        """Veresiye satışları yükler"""
        sales = self.db_manager.get_all_credit_sales(customer_id)
        
        # Durum filtresini uygula
        status_filter = self.status_filter.currentText()
        if status_filter != "Tümü":
            is_paid = status_filter == "Ödendi"
            sales = [sale for sale in sales if sale['odendi'] == is_paid]
        
        self.sales_table.setRowCount(len(sales))
        
        for row, sale in enumerate(sales):
            self.sales_table.setItem(row, 0, QTableWidgetItem(str(sale['veresiye_satis_id'])))
            self.sales_table.setItem(row, 1, QTableWidgetItem(sale['musteri_adi']))
            self.sales_table.setItem(row, 2, QTableWidgetItem(str(sale['created_at'])))
            self.sales_table.setItem(row, 3, QTableWidgetItem(f"{sale['borc_miktari']:.2f} TL"))
            self.sales_table.setItem(row, 4, QTableWidgetItem(f"{sale['odenen_miktar']:.2f} TL"))
            self.sales_table.setItem(row, 5, QTableWidgetItem(f"{sale['kalan_borc']:.2f} TL"))
            
            status_item = QTableWidgetItem("Ödendi" if sale['odendi'] else "Ödenmedi")
            status_item.setBackground(QColor(200, 255, 200) if sale['odendi'] else QColor(255, 200, 200))
            self.sales_table.setItem(row, 6, status_item)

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

    def on_customer_selected(self):
        """Müşteri seçildiğinde çağrılır"""
        selected_items = self.customers_table.selectedItems()
        if selected_items:
            row = selected_items[0].row()
            customer_id = int(self.customers_table.item(row, 0).text())
            # Müşteriye ait satışları filtrele
            self.load_credit_sales(customer_id)
            # Silme butonunu aktifleştir
            self.delete_customer_button.setEnabled(True)
        else:
            self.delete_customer_button.setEnabled(False)

    def on_sale_selected(self):
        """Satış seçildiğinde çağrılır"""
        selected_items = self.sales_table.selectedItems()
        if selected_items:
            row = selected_items[0].row()
            sale_id = int(self.sales_table.item(row, 0).text())
            kalan_borc = float(self.sales_table.item(row, 5).text().replace(" TL", ""))
            self.add_payment_button.setEnabled(kalan_borc > 0)
        else:
            self.add_payment_button.setEnabled(False)

    def add_payment(self):
        """Seçili satışa ödeme ekler"""
        selected_items = self.sales_table.selectedItems()
        if not selected_items:
            return
            
        row = selected_items[0].row()
        sale_id = int(self.sales_table.item(row, 0).text())
        kalan_borc = float(self.sales_table.item(row, 5).text().replace(" TL", ""))
        
        dialog = AddPaymentDialog(kalan_borc, self)
        if dialog.exec_() == QDialog.Accepted:
            payment_data = {
                'veresiye_satis_id': sale_id,
                'odeme_miktari': dialog.amount_input.value(),
                'aciklama': dialog.description_input.text()
            }
            
            if self.db_manager.add_payment(payment_data):
                self.load_credit_sales()
                QMessageBox.information(self, "Başarılı", "Ödeme başarıyla eklendi.")
            else:
                QMessageBox.warning(self, "Hata", "Ödeme eklenirken bir hata oluştu.")

    def on_status_filter_changed(self, status):
        """Durum filtresi değiştiğinde çağrılır"""
        self.load_credit_sales()

    def delete_customer(self):
        """Seçili müşteriyi siler"""
        selected_items = self.customers_table.selectedItems()
        if not selected_items:
            return
            
        row = selected_items[0].row()
        customer_id = int(self.customers_table.item(row, 0).text())
        customer_name = self.customers_table.item(row, 1).text()
        total_debt = float(self.customers_table.item(row, 4).text().replace(" TL", ""))
        
        # Borç varsa özel işlem yap
        if total_debt > 0:
            # İlk uyarı: Borç alındı mı?
            reply = QMessageBox.question(self, 'Borç Durumu', 
                f"{customer_name} müşterisinin {total_debt:.2f} TL borcu bulunmaktadır.\n\n"
                "Bu borç alındı mı?",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            
            if reply == QMessageBox.No:
                # Son uyarı: Kayıt tamamen silinecek
                final_reply = QMessageBox.warning(self, 'Son Uyarı',
                    "Bu işlem müşteri kaydını ve tüm borç geçmişini tamamen silecektir.\n"
                    "Bu işlem geri alınamaz!\n\n"
                    "Devam etmek istiyor musunuz?",
                    QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
                
                if final_reply == QMessageBox.No:
                    return
            
            # Müşteriyi sil (borç alındıysa veya son uyarıdan sonra devam edildiyse)
            if self.db_manager.delete_customer(customer_id, reply == QMessageBox.Yes):
                self.load_customers()
                self.load_credit_sales()  # Satış listesini yenile
                QMessageBox.information(self, "Başarılı", "Müşteri başarıyla silindi.")
            else:
                QMessageBox.warning(self, "Hata", "Müşteri silinirken bir hata oluştu.")
            return
        
        # Borç yoksa normal silme işlemi
        reply = QMessageBox.question(self, 'Onay', 
            f"{customer_name} müşterisini silmek istediğinize emin misiniz?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            
        if reply == QMessageBox.Yes:
            if self.db_manager.delete_customer(customer_id, False):
                self.load_customers()
                self.load_credit_sales()  # Satış listesini yenile
                QMessageBox.information(self, "Başarılı", "Müşteri başarıyla silindi.")
            else:
                QMessageBox.warning(self, "Hata", "Müşteri silinirken bir hata oluştu.") 