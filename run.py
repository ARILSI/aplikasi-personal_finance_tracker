from app import create_app
from config import Config

# Inisialisasi aplikasi
app = create_app(Config)

if __name__ == '__main__':
    # Pastikan struktur database ada sebelum menjalankan
    with app.app_context():
        from app import db
        db.create_all() 
    
    app.run(debug=True)