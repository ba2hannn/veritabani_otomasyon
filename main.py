# main.py

import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QTabWidget, QMessageBox
)
from database import DatabaseManager, DB_CONFIG # DatabaseManager ve config
from product_management_widget import ProductManagementWidget # Ürün yönetim widget'ı
from sales_widget import SalesWidget # Satış widget'ı
from reports_widget import ReportsWidget # Raporlar/Satış Geçmişi widget'ı
from credit_widget import CreditWidget # Veresiye işlemleri widget'ı

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Bakkal Otomasyon Sistemi")
        self.setGeometry(100, 100, 900, 700) # Pencere boyutu

        # Veritabanı bağlantısını başlat
        self.db_manager = DatabaseManager(**DB_CONFIG)

        # Uygulama başlatıldığında veritabanına bağlanmayı dene
        if not self.db_manager.connect():
            # Bağlantı başarısız olursa hata mesajı göster ve uygulamayı kapat
            QMessageBox.critical(self, "Veritabanı Hatası", "Veritabanına bağlanılamadı. Lütfen ayarları kontrol edin veya veritabanı sunucusunun çalıştığından emin olun.")
            sys.exit(1) # Uygulamayı hata kodu ile kapat

        # Eğer bağlantı başarılıysa UI'ı kur
        self.init_ui()

    def init_ui(self):
        """Ana pencere arayüzünü kurar (Tab Widget ve sekmeler)"""

        # Farklı ekranlar için bir Tab Widget kullanalım
        self.tab_widget = QTabWidget()
        self.setCentralWidget(self.tab_widget)

        # Ürün Yönetimi Widget'ını oluştur ve Tab Widget'a ekle
        self.product_widget = ProductManagementWidget(self.db_manager)
        self.tab_widget.addTab(self.product_widget, "Ürün Yönetimi")

        # Satış Ekranı Widget'ını oluştur ve Tab Widget'a ekle
        self.sales_widget = SalesWidget(self.db_manager)
        self.tab_widget.addTab(self.sales_widget, "Satış")

        # Satış tamamlandığında ürün listesini yenilemek için sinyal bağlantısı
        self.sales_widget.sale_completed.connect(self.product_widget.load_products)

        # Raporlar ekranı widget'ını oluştur ve Tab Widget'a ekle
        self.reports_widget = ReportsWidget(self.db_manager)
        self.tab_widget.addTab(self.reports_widget, "Raporlar")

        # Veresiye işlemleri widget'ını oluştur ve Tab Widget'a ekle
        self.credit_widget = CreditWidget(self.db_manager)
        self.tab_widget.addTab(self.credit_widget, "Veresiye")

    def closeEvent(self, event):
        """Pencere kapatıldığında veritabanı bağlantısını kapat."""
        print("Uygulama kapatılıyor, veritabanı bağlantısı kesiliyor...")
        self.db_manager.disconnect()
        event.accept() # Kapatma olayına izin ver

# Uygulamayı başlatma bloğu
if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Ana pencereyi oluştur, bağlantı başarılı olursa gösterilir.
    main_window = MainWindow()

    # Eğer bağlantı kurulduysa (ve sys.exit(1) çağrılmadıysa), pencereyi göster.
    if main_window.db_manager._connection and main_window.db_manager._connection.is_connected():
         main_window.show()
         sys.exit(app.exec_())
    else:
         # Bağlantı hatası durumunda zaten hata mesajı gösterilip çıkış yapılmıştır.
         sys.exit(1)