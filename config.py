import os

class Config:
    # Kunci rahasia untuk sesi dan keamanan
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'kunci_super_rahasia_dan_sulit_ditebak'
    
    # Konfigurasi SQLite
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(os.path.abspath(os.path.dirname(__file__)), 'finance.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Path untuk menyimpan grafik Matplotlib (di dalam static)
    GRAPH_FOLDER = os.path.join('app', 'static', 'graphs')