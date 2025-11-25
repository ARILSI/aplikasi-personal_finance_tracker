import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

# Inisialisasi SQLAlchemy
db = SQLAlchemy()

def create_app(config_class):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)

    # Pastikan folder untuk menyimpan grafik Matplotlib ada
    os.makedirs(app.config['GRAPH_FOLDER'], exist_ok=True)

    # Registrasi Blueprint
    from app.main import bp as main_bp
    app.register_blueprint(main_bp)

    return app

# Impor model setelah db diinisialisasi untuk menghindari circular import
# Ini perlu di sini agar `db` sudah ada saat `models` diimpor.
from app import models