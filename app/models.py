from app import db
from datetime import datetime

class Wallet(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    initial_balance = db.Column(db.Float, default=0.0)
    
    # Relasi satu-ke-banyak dengan Transaksi
    transactions = db.relationship('Transaction', backref='wallet', lazy='dynamic')
    
    def __repr__(self):
        return f'<Wallet {self.name}>'

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(10), nullable=False)  # 'Pemasukan' atau 'Pengeluaran'
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(256))
    category = db.Column(db.String(64), nullable=False)
    date = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    
    # Kunci asing ke tabel Wallet
    wallet_id = db.Column(db.Integer, db.ForeignKey('wallet.id'), nullable=False)

    def __repr__(self):
        return f'<Transaction {self.type}: {self.amount}>'

class Budget(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(64), unique=True, nullable=False)
    limit_amount = db.Column(db.Float, nullable=False)
    
    def __repr__(self):
        return f'<Budget {self.category}: {self.limit_amount}>'