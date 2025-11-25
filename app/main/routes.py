from flask import render_template, flash, redirect, url_for, request
from app.main import bp
from app import db
from app.models import Transaction, Wallet, Budget
from app.main.forms import TransactionForm, WalletForm, BudgetForm
from app.main.utils import create_monthly_trend_graph, create_category_pie_chart
from sqlalchemy import func, extract
from datetime import datetime, date

@bp.route('/', methods=['GET', 'POST'])
@bp.route('/index', methods=['GET', 'POST'])
def index():
    # --- Data Dashboard ---
    current_month = datetime.now().month
    current_year = datetime.now().year
    
    # 1. Total Saldo Multi-Wallet
    wallets = Wallet.query.all()
    total_balance = 0
    wallet_balances = {}
    for w in wallets:
        income_sum = db.session.query(func.sum(Transaction.amount)).filter_by(wallet=w, type='Pemasukan').scalar() or 0
        expense_sum = db.session.query(func.sum(Transaction.amount)).filter_by(wallet=w, type='Pengeluaran').scalar() or 0
        current_balance = w.initial_balance + income_sum - expense_sum
        wallet_balances[w.name] = current_balance
        total_balance += current_balance

    # 2. Pemasukan & Pengeluaran Bulan Ini
    monthly_income = db.session.query(func.sum(Transaction.amount)).filter(
        Transaction.type == 'Pemasukan',
        extract('month', Transaction.date) == current_month,
        extract('year', Transaction.date) == current_year
    ).scalar() or 0
    
    monthly_expense = db.session.query(func.sum(Transaction.amount)).filter(
        Transaction.type == 'Pengeluaran',
        extract('month', Transaction.date) == current_month,
        extract('year', Transaction.date) == current_year
    ).scalar() or 0

    # 3. Grafik Visualisasi
    # Ambil semua transaksi
    all_transactions = Transaction.query.order_by(Transaction.date.asc()).all()
    monthly_trend_graph = create_monthly_trend_graph(all_transactions)
    category_pie_chart = create_category_pie_chart(all_transactions)

    # 4. Transaksi Terbaru
    latest_transactions = Transaction.query.order_by(Transaction.date.desc()).limit(10).all()

    # 5. Budget Alert
    budgets = Budget.query.all()
    budget_alerts = []
    for budget in budgets:
        current_expense = db.session.query(func.sum(Transaction.amount)).filter(
            Transaction.type == 'Pengeluaran',
            Transaction.category == budget.category,
            extract('month', Transaction.date) == current_month,
            extract('year', Transaction.date) == current_year
        ).scalar() or 0
        
        percentage = (current_expense / budget.limit_amount) * 100 if budget.limit_amount > 0 else 0
        
        if percentage >= 80: # Alert jika pengeluaran >= 80% dari batas
            alert_status = 'warning' if percentage < 100 else 'danger'
            budget_alerts.append({
                'category': budget.category,
                'spent': current_expense,
                'limit': budget.limit_amount,
                'percentage': round(percentage, 2),
                'status': alert_status,
                'message': f"Pengeluaran kategori '{budget.category}' sudah mencapai {round(percentage, 2)}% dari batas Rp {budget.limit_amount:,.2f} bulan ini!"
            })

    # --- Formulir Transaksi (Cek apakah bukan form dompet/budget yang disubmit) ---
    form = TransactionForm()
    # Isi pilihan Dompet secara dinamis
    form.wallet.choices = [(w.id, w.name) for w in wallets]

    # Kita cek apakah yang disubmit adalah form.submit (yaitu submit Transaksi)
    # Ini memperbaiki ambiguitas validasi form
    if form.validate_on_submit() and 'submit' in request.form and not ('wallet_submit' in request.form or 'budget_submit' in request.form):
        new_transaction = Transaction(
            type=form.type.data,
            amount=form.amount.data,
            description=form.description.data,
            category=form.category.data,
            wallet_id=form.wallet.data,
            date=datetime.now() # Gunakan waktu saat ini
        )
        db.session.add(new_transaction)
        db.session.commit()
        flash(f'{form.type.data} sebesar Rp {form.amount.data:,.2f} berhasil dicatat!', 'success')
        return redirect(url_for('main.index'))

    # --- Formulir Dompet ---
    wallet_form = WalletForm()
    if wallet_form.validate_on_submit() and 'wallet_submit' in request.form:
        new_wallet = Wallet(name=wallet_form.name.data, initial_balance=wallet_form.initial_balance.data)
        db.session.add(new_wallet)
        db.session.commit()
        flash(f'Dompet "{new_wallet.name}" berhasil ditambahkan!', 'success')
        return redirect(url_for('main.index'))

    # --- Formulir Budget ---
    budget_form = BudgetForm()
    if budget_form.validate_on_submit() and 'budget_submit' in request.form:
        # Cek apakah budget untuk kategori ini sudah ada
        budget = Budget.query.filter_by(category=budget_form.category.data).first()
        if budget:
            budget.limit_amount = budget_form.limit_amount.data
            flash(f'Budget untuk {budget.category} berhasil diperbarui!', 'info')
        else:
            new_budget = Budget(category=budget_form.category.data, limit_amount=budget_form.limit_amount.data)
            db.session.add(new_budget)
            flash(f'Budget untuk {new_budget.category} sebesar Rp {new_budget.limit_amount:,.2f} berhasil diatur!', 'success')
            
        db.session.commit()
        return redirect(url_for('main.index'))

    return render_template('index.html', 
                           title='Personal Finance Tracker', 
                           form=form,
                           wallet_form=wallet_form,
                           budget_form=budget_form,
                           total_balance=total_balance,
                           monthly_income=monthly_income,
                           monthly_expense=monthly_expense,
                           monthly_trend_graph=monthly_trend_graph,
                           category_pie_chart=category_pie_chart,
                           latest_transactions=latest_transactions,
                           wallet_balances=wallet_balances,
                           budget_alerts=budget_alerts)

# --- FUNGSI BARU UNTUK MENGHAPUS TRANSAKSI ---
@bp.route('/delete_transaction/<int:transaction_id>', methods=['POST'])
def delete_transaction(transaction_id):
    # Mengambil transaksi berdasarkan ID
    transaction = Transaction.query.get_or_404(transaction_id)
    
    if transaction is None:
        flash('Transaksi tidak ditemukan.', 'danger')
        return redirect(url_for('main.index'))

    # Menghapus transaksi dari database
    db.session.delete(transaction)
    db.session.commit()
    
    # Saldo akan otomatis diperbarui saat fungsi index() dipanggil lagi.
    flash('Transaksi berhasil dihapus!', 'success')
    return redirect(url_for('main.index'))