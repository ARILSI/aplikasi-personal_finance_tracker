from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, SelectField, SubmitField
from wtforms.validators import DataRequired, NumberRange

class TransactionForm(FlaskForm):
    # Pilihan Tipe Transaksi (Pemasukan/Pengeluaran)
    type = SelectField('Tipe Transaksi', choices=[('Pemasukan', 'Pemasukan'), ('Pengeluaran', 'Pengeluaran')], validators=[DataRequired()])
    
    # Jumlah
    amount = FloatField('Jumlah (Rp)', validators=[DataRequired(), NumberRange(min=0.01)])
    
    # Deskripsi
    description = StringField('Deskripsi')
    
    # Kategori (Contoh, bisa lebih dinamis nanti)
    category = SelectField('Kategori', choices=[
        ('Gaji', 'Gaji'), ('Investasi', 'Investasi'), ('Lainnya', 'Lainnya'), # Pemasukan
        ('Makanan', 'Makanan'), ('Transportasi', 'Transportasi'), ('Tagihan', 'Tagihan'), ('Belanja', 'Belanja') # Pengeluaran
    ], validators=[DataRequired()])
    
    # Dompet (akan diisi secara dinamis di routes)
    wallet = SelectField('Dompet', coerce=int, validators=[DataRequired()])
    
    submit = SubmitField('Simpan Transaksi')

class WalletForm(FlaskForm):
    name = StringField('Nama Dompet', validators=[DataRequired()])
    initial_balance = FloatField('Saldo Awal (Rp)', default=0.0)
    submit = SubmitField('Tambah Dompet')

class BudgetForm(FlaskForm):
    category = StringField('Kategori Pengeluaran', validators=[DataRequired()])
    limit_amount = FloatField('Batas Maksimal (Rp)', validators=[DataRequired(), NumberRange(min=0.01)])
    submit = SubmitField('Atur Budget')