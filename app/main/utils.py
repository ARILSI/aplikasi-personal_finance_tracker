import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from datetime import datetime
import os
import io
import base64

from flask import current_app

def create_monthly_trend_graph(transactions):
    """Membuat grafik tren bulanan Pemasukan vs Pengeluaran."""
    
    # Agregasi data
    monthly_data = {}
    for t in transactions:
        month_year = t.date.strftime('%Y-%m')
        if month_year not in monthly_data:
            monthly_data[month_year] = {'Pemasukan': 0, 'Pengeluaran': 0}
        
        monthly_data[month_year][t.type] += t.amount

    # Siapkan data untuk plot
    months = sorted(monthly_data.keys())
    income = [monthly_data[m]['Pemasukan'] for m in months]
    expense = [monthly_data[m]['Pengeluaran'] for m in months]

    # Plotting
    plt.figure(figsize=(10, 6))
    x = range(len(months))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 6))
    rects1 = ax.bar([i - width/2 for i in x], income, width, label='Pemasukan', color='green')
    rects2 = ax.bar([i + width/2 for i in x], expense, width, label='Pengeluaran', color='red')

    # Label, Judul, dan Legend
    ax.set_ylabel('Jumlah (Rp)')
    ax.set_title('Tren Pemasukan dan Pengeluaran Bulanan')
    ax.set_xticks(x)
    ax.set_xticklabels([datetime.strptime(m, '%Y-%m').strftime('%b %Y') for m in months], rotation=45, ha="right")
    ax.legend()
    plt.tight_layout()

    # Simpan ke memori dan ubah ke format base64
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    plt.close(fig) # Tutup figure agar tidak memakan memori
    
    data = base64.b64encode(buf.getbuffer()).decode("ascii")
    return f"data:image/png;base64,{data}"
    
def create_category_pie_chart(transactions):
    """Membuat pie chart Pengeluaran per Kategori."""
    
    expense_txns = [t for t in transactions if t.type == 'Pengeluaran']
    
    category_data = {}
    for t in expense_txns:
        category_data[t.category] = category_data.get(t.category, 0) + t.amount

    if not category_data:
        return None # Tidak ada data pengeluaran

    # Plotting
    categories = category_data.keys()
    amounts = category_data.values()

    fig, ax = plt.subplots(figsize=(8, 8))
    ax.pie(amounts, labels=categories, autopct='%1.1f%%', startangle=90)
    ax.axis('equal') # Memastikan pie chart berbentuk lingkaran
    ax.set_title('Persentase Pengeluaran per Kategori')
    
    # Simpan ke memori dan ubah ke format base64
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    plt.close(fig)
    
    data = base64.b64encode(buf.getbuffer()).decode("ascii")
    return f"data:image/png;base64,{data}"