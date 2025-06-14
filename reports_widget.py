# reports_widget.py

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QDateEdit,
    QAbstractItemView, QMessageBox, QDialog, QVBoxLayout as QVB,
    QTextEdit, QComboBox
)
from PyQt5.QtCore import Qt, QDate
from datetime import date, timedelta, datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import numpy as np

# Satış detaylarını göstermek için basit bir dialog
class SaleDetailsDialog(QDialog):
    def __init__(self, sale_id, db_manager, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"{sale_id} Numaralı Satış Detayları")
        self.db_manager = db_manager

        self.layout = QVB()
        self.setLayout(self.layout)

        self.details_table = QTableWidget()
        self.details_table.setColumnCount(4)
        self.details_table.setHorizontalHeaderLabels(["Ürün Adı", "Miktar", "Birim Fiyat", "Alt Toplam"])
        self.details_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.details_table.setEditTriggers(QAbstractItemView.NoEditTriggers) # Düzenlenemez yap
        self.layout.addWidget(self.details_table)

        self.load_details(sale_id)

    def load_details(self, sale_id):
        """Belirtilen satışın detaylarını veritabanından çeker ve tabloya yükler."""
        print(f"Satış detayları yükleniyor: Satış ID={sale_id}")
        details = self.db_manager.get_sale_details(sale_id)

        self.details_table.setRowCount(0) # Tabloyu temizle

        if details:
            self.details_table.setRowCount(len(details))
            for row_index, detail in enumerate(details):
                self.details_table.setItem(row_index, 0, QTableWidgetItem(str(detail.get('urun_ad', ''))))
                self.details_table.setItem(row_index, 1, QTableWidgetItem(str(detail.get('satilan_miktar', ''))))
                self.details_table.setItem(row_index, 2, QTableWidgetItem(f"{detail.get('urun_satis_fiyat', 0.0):.2f}"))
                self.details_table.setItem(row_index, 3, QTableWidgetItem(f"{detail.get('alt_toplam', 0.0):.2f}"))

                # Sayısal kolonları sağa hizala
                self.details_table.item(row_index, 1).setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.details_table.item(row_index, 2).setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.details_table.item(row_index, 3).setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)

            print(f"{len(details)} satış detayı yüklendi.")
        else:
            print(f"{sale_id} numaralı satış için detay bulunamadı veya hata oluştu.")
            # İsteğe bağlı: QMessageBox.warning(self, "Uyarı", "Satış detayları yüklenemedi.")


class ZReportDialog(QDialog):
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Z Raporu")
        self.db_manager = db_manager
        self.setMinimumSize(600, 400)
        self.init_ui()
        self.load_report_data()

    def init_ui(self):
        """Arayüz bileşenlerini oluşturur ve düzenler"""
        layout = QVBoxLayout()
        
        # Rapor içeriği
        self.report_text = QTextEdit()
        self.report_text.setReadOnly(True)
        layout.addWidget(self.report_text)
        
        # Butonlar
        button_layout = QHBoxLayout()
        self.print_button = QPushButton("Yazdır")
        self.close_button = QPushButton("Kapat")
        
        button_layout.addWidget(self.print_button)
        button_layout.addWidget(self.close_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
        # Sinyal bağlantıları
        self.print_button.clicked.connect(self.print_report)
        self.close_button.clicked.connect(self.accept)
        
    def load_report_data(self):
        """Bugünün satış verilerini yükler ve raporu oluşturur"""
        today = date.today()
        sales = self.db_manager.get_filtered_sales(today, today)
        
        if not sales:
            self.report_text.setText("Bugün için satış verisi bulunamadı.")
            return
            
        # Toplam satış ve gelir hesapla
        total_sales = len(sales)
        total_revenue = sum(float(sale.get('toplam_tutar', 0)) for sale in sales)
        
        # Ödeme türlerine göre dağılım
        payment_types = {}
        for sale in sales:
            payment_type = sale.get('odeme_turu', 'Bilinmiyor')
            amount = float(sale.get('toplam_tutar', 0))
            payment_types[payment_type] = payment_types.get(payment_type, 0) + amount
            
        # Satılan ürünlerin detayları
        sold_products = {}
        for sale in sales:
            sale_id = sale.get('satis_id')
            if sale_id:
                details = self.db_manager.get_sale_details(sale_id)
                for detail in details:
                    product_name = detail.get('urun_ad', 'Bilinmeyen Ürün')
                    quantity = detail.get('satilan_miktar', 0)
                    price = float(detail.get('birim_fiyat', 0))
                    
                    if product_name not in sold_products:
                        sold_products[product_name] = {
                            'quantity': 0,
                            'revenue': 0
                        }
                    
                    sold_products[product_name]['quantity'] += quantity
                    sold_products[product_name]['revenue'] += quantity * price
        
        # Rapor metnini oluştur
        report = f"""
Z RAPORU
--------
Tarih: {today.strftime('%d.%m.%Y')}
Saat: {datetime.now().strftime('%H:%M:%S')}

ÖZET
----
Toplam Satış: {total_sales} adet
Toplam Gelir: {total_revenue:.2f} TL

ÖDEME TÜRLERİ
-------------
"""
        # Ödeme türlerini ekle
        for payment_type, amount in payment_types.items():
            report += f"{payment_type}: {amount:.2f} TL\n"
            
        report += "\nSATILAN ÜRÜNLER\n---------------\n"
        # Satılan ürünleri ekle
        for product_name, data in sold_products.items():
            report += f"{product_name}:\n"
            report += f"  Miktar: {data['quantity']} adet\n"
            report += f"  Gelir: {data['revenue']:.2f} TL\n"
            
        self.report_text.setText(report)
        
    def print_report(self):
        """Raporu yazdırma işlemi (şimdilik sadece mesaj göster)"""
        QMessageBox.information(self, "Bilgi", "Yazdırma özelliği henüz eklenmedi.")


class MostSoldProductsDialog(QDialog):
    def __init__(self, db_manager, start_date, end_date, parent=None):
        super().__init__(parent)
        self.setWindowTitle("En Çok Satan Ürünler")
        self.db_manager = db_manager
        self.start_date = start_date
        self.end_date = end_date
        self.setMinimumSize(800, 600)
        self.init_ui()
        self.load_data()

    def init_ui(self):
        """Arayüz bileşenlerini oluşturur ve düzenler"""
        layout = QVBoxLayout()
        
        # Tarih aralığı bilgisi
        date_info = QLabel(f"Tarih Aralığı: {self.start_date.strftime('%d.%m.%Y')} - {self.end_date.strftime('%d.%m.%Y')}")
        date_info.setStyleSheet("font-weight: bold;")
        layout.addWidget(date_info)
        
        # Ürün tablosu
        self.products_table = QTableWidget()
        self.products_table.setColumnCount(3)
        self.products_table.setHorizontalHeaderLabels([
            "Ürün Adı", "Satılan Miktar", "Toplam Gelir"
        ])
        self.products_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.products_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.products_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.products_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        layout.addWidget(self.products_table)
        
        # Kapat butonu
        self.close_button = QPushButton("Kapat")
        self.close_button.clicked.connect(self.accept)
        layout.addWidget(self.close_button)
        
        self.setLayout(layout)
        
    def load_data(self):
        """Seçili tarih aralığındaki en çok satan ürünleri yükler"""
        # Tarih aralığındaki satışları getir
        sales = self.db_manager.get_filtered_sales(self.start_date, self.end_date)
        
        if not sales:
            QMessageBox.information(self, "Bilgi", "Seçili tarih aralığında satış bulunamadı.")
            return
            
        # Ürün bazında satışları topla
        product_sales = {}
        for sale in sales:
            sale_id = sale.get('satis_id')
            if sale_id:
                details = self.db_manager.get_sale_details(sale_id)
                for detail in details:
                    product_name = detail.get('urun_ad', 'Bilinmeyen Ürün')
                    quantity = detail.get('satilan_miktar', 0)
                    price = float(detail.get('birim_fiyat', 0))
                    
                    if product_name not in product_sales:
                        product_sales[product_name] = {
                            'quantity': 0,
                            'revenue': 0
                        }
                    
                    product_sales[product_name]['quantity'] += quantity
                    product_sales[product_name]['revenue'] += quantity * price
        
        # Ürünleri satış miktarına göre sırala
        sorted_products = sorted(
            product_sales.items(),
            key=lambda x: x[1]['quantity'],
            reverse=True
        )
        
        # Tabloyu doldur
        self.products_table.setRowCount(len(sorted_products))
        for row_index, (product_name, data) in enumerate(sorted_products):
            self.products_table.setItem(row_index, 0, QTableWidgetItem(product_name))
            self.products_table.setItem(row_index, 1, QTableWidgetItem(str(data['quantity'])))
            self.products_table.setItem(row_index, 2, QTableWidgetItem(f"{data['revenue']:.2f} TL"))


class SalesChartDialog(QDialog):
    def __init__(self, db_manager, start_date, end_date, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Satış Grafiği")
        self.db_manager = db_manager
        self.start_date = start_date
        self.end_date = end_date
        self.setMinimumSize(800, 600)
        self.init_ui()
        self.load_data()

    def init_ui(self):
        """Arayüz bileşenlerini oluşturur ve düzenler"""
        layout = QVBoxLayout()
        
        # Tarih aralığı bilgisi
        date_info = QLabel(f"Tarih Aralığı: {self.start_date.strftime('%d.%m.%Y')} - {self.end_date.strftime('%d.%m.%Y')}")
        date_info.setStyleSheet("font-weight: bold;")
        layout.addWidget(date_info)
        
        # Grafik türü seçimi
        chart_type_layout = QHBoxLayout()
        chart_type_layout.addWidget(QLabel("Grafik Türü:"))
        self.chart_type_combo = QComboBox()
        self.chart_type_combo.addItems(["Günlük Satışlar", "Ürün Bazlı Satışlar"])
        self.chart_type_combo.currentIndexChanged.connect(self.update_chart)
        chart_type_layout.addWidget(self.chart_type_combo)
        chart_type_layout.addStretch()
        layout.addLayout(chart_type_layout)
        
        # Matplotlib figure ve canvas
        self.figure = Figure(figsize=(8, 6))
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)
        
        # Kapat butonu
        self.close_button = QPushButton("Kapat")
        self.close_button.clicked.connect(self.accept)
        layout.addWidget(self.close_button)
        
        self.setLayout(layout)
        
    def load_data(self):
        """Satış verilerini yükler ve grafiği günceller"""
        # Seçili tarih aralığındaki satışları getir
        self.sales = self.db_manager.get_filtered_sales(self.start_date, self.end_date)
        
        if not self.sales:
            QMessageBox.information(self, "Bilgi", "Seçili tarih aralığında satış bulunamadı.")
            return
            
        # İlk grafiği göster
        self.update_chart()
        
    def update_chart(self):
        """Seçili grafik türüne göre grafiği günceller"""
        self.figure.clear()
        
        if self.chart_type_combo.currentText() == "Günlük Satışlar":
            self.show_daily_sales()
        else:
            self.show_product_sales()
            
        self.canvas.draw()
        
    def show_daily_sales(self):
        """Günlük satış grafiğini gösterir"""
        # Günlük satışları topla
        daily_sales = {}
        for sale in self.sales:
            sale_date = sale.get('satis_tarih_saat').date()
            amount = float(sale.get('toplam_tutar', 0))
            
            if sale_date not in daily_sales:
                daily_sales[sale_date] = 0
            daily_sales[sale_date] += amount
            
        # Tarihleri ve tutarları sırala
        dates = sorted(daily_sales.keys())
        amounts = [daily_sales[date] for date in dates]
        
        # Grafiği çiz
        ax = self.figure.add_subplot(111)
        ax.bar(range(len(dates)), amounts)
        
        # X ekseni etiketlerini ayarla
        ax.set_xticks(range(len(dates)))
        ax.set_xticklabels([date.strftime('%d.%m') for date in dates], rotation=45)
        
        # Grafik başlığı ve etiketleri
        ax.set_title("Günlük Satış Grafiği")
        ax.set_xlabel("Tarih")
        ax.set_ylabel("Satış Tutarı (TL)")
        
        # Grid ekle
        ax.grid(True, linestyle='--', alpha=0.7)
        
        # Grafiği sığdır
        self.figure.tight_layout()
        
    def show_product_sales(self):
        """Ürün bazlı satış grafiğini gösterir"""
        # Ürün bazında satışları topla
        product_sales = {}
        for sale in self.sales:
            sale_id = sale.get('satis_id')
            if sale_id:
                details = self.db_manager.get_sale_details(sale_id)
                for detail in details:
                    product_name = detail.get('urun_ad', 'Bilinmeyen Ürün')
                    quantity = detail.get('satilan_miktar', 0)
                    
                    if product_name not in product_sales:
                        product_sales[product_name] = 0
                    product_sales[product_name] += quantity
        
        # En çok satan 10 ürünü al
        sorted_products = sorted(
            product_sales.items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]
        
        # Grafiği çiz
        ax = self.figure.add_subplot(111)
        products = [item[0] for item in sorted_products]
        quantities = [item[1] for item in sorted_products]
        
        # Yatay çubuk grafik
        y_pos = np.arange(len(products))
        ax.barh(y_pos, quantities)
        
        # Y ekseni etiketlerini ayarla
        ax.set_yticks(y_pos)
        ax.set_yticklabels(products)
        
        # Grafik başlığı ve etiketleri
        ax.set_title("En Çok Satan 10 Ürün")
        ax.set_xlabel("Satılan Miktar")
        ax.set_ylabel("Ürün")
        
        # Grid ekle
        ax.grid(True, linestyle='--', alpha=0.7)
        
        # Grafiği sığdır
        self.figure.tight_layout()


class ReportsWidget(QWidget):
    def __init__(self, db_manager):
        super().__init__()

        self.db_manager = db_manager

        self.init_ui()
        # Widget ilk açıldığında varsayılan olarak bugünün satışlarını listele
        self.set_date_filter('today')


    def init_ui(self):
        """Arayüz bileşenlerini oluşturur ve düzenler"""
        main_layout = QVBoxLayout()

        # --- Tarih Filtreleme Alanı ---
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Başlangıç Tarihi:"))
        self.start_date_edit = QDateEdit(calendarPopup=True)
        self.start_date_edit.setDisplayFormat("yyyy-MM-dd")
        self.start_date_edit.setDate(QDate.currentDate()) # Varsayılan: Bugün
        filter_layout.addWidget(self.start_date_edit)

        filter_layout.addWidget(QLabel("Bitiş Tarihi:"))
        self.end_date_edit = QDateEdit(calendarPopup=True)
        self.end_date_edit.setDisplayFormat("yyyy-MM-dd")
        self.end_date_edit.setDate(QDate.currentDate()) # Varsayılan: Bugün
        filter_layout.addWidget(self.end_date_edit)

        filter_layout.addStretch() # Tarih seçicileri sola yasla

        # Filtre Butonları
        filter_layout.addWidget(QPushButton("Bugün", clicked=lambda: self.set_date_filter('today')))
        filter_layout.addWidget(QPushButton("Bu Hafta", clicked=lambda: self.set_date_filter('this_week')))
        filter_layout.addWidget(QPushButton("Bu Ay", clicked=lambda: self.set_date_filter('this_month')))
        filter_layout.addWidget(QPushButton("Bu Yıl", clicked=lambda: self.set_date_filter('this_year')))
        filter_layout.addWidget(QPushButton("Tümü", clicked=lambda: self.set_date_filter('all')))
        filter_layout.addWidget(QPushButton("Listele", clicked=self.apply_custom_filter)) # Manuel tarih seçimi için

        # Z Raporu butonu
        self.z_report_button = QPushButton("Z Raporu")
        filter_layout.addWidget(self.z_report_button)

        # En Çok Satanlar butonu
        self.most_sold_button = QPushButton("En Çok Satanlar")
        filter_layout.addWidget(self.most_sold_button)

        # Satış Grafiği butonu
        self.sales_chart_button = QPushButton("Satış Grafiği")
        filter_layout.addWidget(self.sales_chart_button)

        main_layout.addLayout(filter_layout)

        # --- Satış Listesi Tablosu ---
        self.sales_table = QTableWidget()
        self.sales_table.setColumnCount(3) # ID, Tarih/Saat, Toplam Tutar
        self.sales_table.setHorizontalHeaderLabels([
            "Satış ID", "Tarih/Saat", "Toplam Tutar"
        ])
        self.sales_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.sales_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.sales_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.sales_table.setEditTriggers(QAbstractItemView.NoEditTriggers) # Tabloyu düzenlenemez yap

        main_layout.addWidget(self.sales_table)

        # --- Genel Toplam Alanı ---
        total_summary_layout = QHBoxLayout()
        self.grand_total_label = QLabel("Gösterilen Toplam Tutar: 0.00 TL")
        self.grand_total_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        total_summary_layout.addWidget(self.grand_total_label)
        total_summary_layout.addStretch() # Yazıyı sola yasla

        main_layout.addLayout(total_summary_layout)


        self.setLayout(main_layout)

        # --- Sinyal Bağlantıları ---
        # Tabloya çift tıklama ile detay gösterme
        self.sales_table.doubleClicked.connect(self.show_sale_details)
        self.z_report_button.clicked.connect(self.show_z_report)
        self.most_sold_button.clicked.connect(self.show_most_sold_products)
        self.sales_chart_button.clicked.connect(self.show_sales_chart)


    def set_date_filter(self, filter_type):
        """Önceden tanımlı filtre tiplerine göre tarih aralığını ayarlar ve satışları yükler."""
        today = date.today()
        start_date = None
        end_date = None

        if filter_type == 'today':
            start_date = today
            end_date = today
        elif filter_type == 'this_week':
            # Pazartesi haftanın ilk günü kabul ediliyor
            start_of_week = today - timedelta(days=today.weekday())
            start_date = start_of_week
            end_date = today # Bu hafta için bugüne kadar olanı alıyoruz, isterseniz haftasonunu da alabilirsiniz
        elif filter_type == 'this_month':
            start_date = today.replace(day=1)
            end_date = today
        elif filter_type == 'this_year':
            start_date = today.replace(month=1, day=1)
            end_date = today
        elif filter_type == 'all':
            start_date = None # NULL göndermek için None
            end_date = None   # NULL göndermek için None

        # QDateEdit widgetlarını güncelle
        if start_date:
             self.start_date_edit.setDate(QDate(start_date.year, start_date.month, start_date.day))
        # "Tümü" filtresinde başlangıç/bitiş tarihleri görünür kalır, temizlenmez
        # İsterseniz "Tümü" seçildiğinde QDateEdit'leri gizleyip/pasifleştirip etiket koyabilirsiniz.
        # Şimdilik sadece değerlerini kullanacağız.

        if end_date:
             self.end_date_edit.setDate(QDate(end_date.year, end_date.month, end_date.day))

        # Ayarlanan filtreye göre satışları yükle
        self.load_sales(start_date, end_date)


    def apply_custom_filter(self):
        """QDateEdit'lerden tarihleri alır ve satışları yükler."""
        start_qdate = self.start_date_edit.date()
        end_qdate = self.end_date_edit.date()

        # QDate objesini datetime.date objesine çevir
        start_date = date(start_qdate.year(), start_qdate.month(), start_qdate.day())
        end_date = date(end_qdate.year(), end_qdate.month(), end_qdate.day())

        # Başlangıç tarihi bitiş tarihinden sonra olamaz
        if start_date > end_date:
            QMessageBox.warning(self, "Uyarı", "Başlangıç tarihi bitiş tarihinden sonra olamaz.")
            return

        self.load_sales(start_date, end_date)


    def load_sales(self, start_date=None, end_date=None):
        """Veritabanından satışları çeker ve tabloya yükler."""
        print(f"Satışlar yükleniyor. Filtre: {start_date} - {end_date}")
        # database.py'deki yeni metodu çağır
        sales = self.db_manager.get_filtered_sales(start_date, end_date)

        self.sales_table.setRowCount(0) # Tabloyu temizle
        grand_total = 0.0

        if sales:
            self.sales_table.setRowCount(len(sales)) # Satır sayısını ayarla
            for row_index, sale in enumerate(sales):
                # SP'den gelen kolon adları: satis_id, satis_tarih_saat, toplam_tutar
                satis_id = sale.get('satis_id', '')
                satis_tarih_saat = sale.get('satis_tarih_saat', '')
                toplam_tutar = sale.get('toplam_tutar', 0.0) # Decimal veya float olarak gelebilir

                self.sales_table.setItem(row_index, 0, QTableWidgetItem(str(satis_id)))
                # Tarih/Saat formatını düzenleyebiliriz
                tarih_saat_str = satis_tarih_saat.strftime("%Y-%m-%d %H:%M") if hasattr(satis_tarih_saat, 'strftime') else str(satis_tarih_saat)
                self.sales_table.setItem(row_index, 1, QTableWidgetItem(tarih_saat_str))
                self.sales_table.setItem(row_index, 2, QTableWidgetItem(f"{float(toplam_tutar):.2f} TL")) # Float'a çevir ve formatla

                # Toplam tutarı sağa hizala
                self.sales_table.item(row_index, 2).setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)

                grand_total += float(toplam_tutar) # Genel toplamı hesapla

            print(f"{len(sales)} satış listelendi.")
        else:
            print("Belirtilen filtreye uygun satış bulunamadı veya veri çekme hatası.")
            # İsteğe bağlı: QMessageBox.information(self, "Bilgi", "Belirtilen filtreye uygun satış bulunamadı.")

        # Genel toplam etiketini güncelle
        self.grand_total_label.setText(f"Gösterilen Toplam Tutar: {grand_total:.2f} TL")


    def show_sale_details(self):
        """Tabloda seçilen satışın detaylarını gösterir."""
        selected_items = self.sales_table.selectedItems()
        if selected_items:
            # Seçilen satırın ilk öğesi (Satış ID) üzerinden ID'yi al
            row = selected_items[0].row()
            satis_id_item = self.sales_table.item(row, 0)

            if satis_id_item:
                try:
                    satis_id = int(satis_id_item.text())
                    # Satış detayları dialogunu oluştur ve göster
                    details_dialog = SaleDetailsDialog(satis_id, self.db_manager, self)
                    details_dialog.exec_() # Modalı göster (arka pencereye tıklanamaz)

                except ValueError:
                    print(f"Hata: Seçili satış ID '{satis_id_item.text()}' geçerli bir sayı değil.")
                    QMessageBox.warning(self, "Hata", "Geçerli bir satış seçilemedi.")
            else:
                 QMessageBox.warning(self, "Hata", "Geçerli bir satış seçilemedi.")
        else:
            QMessageBox.warning(self, "Uyarı", "Lütfen detaylarını görmek istediğiniz bir satış seçin.")


    def show_z_report(self):
        """Z Raporu dialogunu gösterir."""
        dialog = ZReportDialog(self.db_manager, self)
        dialog.exec_()


    def show_most_sold_products(self):
        """En çok satan ürünler dialogunu gösterir."""
        # Tarih aralığını al
        start_qdate = self.start_date_edit.date()
        end_qdate = self.end_date_edit.date()
        
        start_date = date(start_qdate.year(), start_qdate.month(), start_qdate.day())
        end_date = date(end_qdate.year(), end_qdate.month(), end_qdate.day())
        
        dialog = MostSoldProductsDialog(self.db_manager, start_date, end_date, self)
        dialog.exec_()


    def show_sales_chart(self):
        """Satış grafiği dialogunu gösterir."""
        # Tarih aralığını al
        start_qdate = self.start_date_edit.date()
        end_qdate = self.end_date_edit.date()
        
        start_date = date(start_qdate.year(), start_qdate.month(), start_qdate.day())
        end_date = date(end_qdate.year(), end_qdate.month(), end_qdate.day())
        
        dialog = SalesChartDialog(self.db_manager, start_date, end_date, self)
        dialog.exec_()


# Bu widget main.py tarafından bir sekme olarak kullanılacak.