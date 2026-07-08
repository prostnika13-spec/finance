# cli.py
import click
import csv
from datetime import date
from models import FinanceManager
from storage import load_data, save_data

manager = FinanceManager(load_data())

@click.group()
def cli():
    '''Персональный финансовый менеджер'''
    pass

# ---------- ADD ----------
@cli.command()
@click.option('--type', 'trans_type', type=click.Choice(['income', 'expense'], case_sensitive=False), prompt='Тип (income/expense)')
@click.option('--amount', prompt='Сумма', type=float)
@click.option('--category', prompt='Категория')
@click.option('--description', default='', help='Описание')
@click.option('--date', 'date_str', default=None, help='Дата (ГГГГ-ММ-ДД)')
def add(trans_type, amount, category, description, date_str):
    '''Добавить доход или расход'''
    ok, msg = manager.add_transaction(amount, category, description, trans_type, date_str)
    if ok:
        save_data(manager.transactions)
        click.echo(f" {trans_type.capitalize()} добавлен: {amount} ({category})")
    else:
        click.echo(f" Ошибка: {msg}")

# ---------- BALANCE ----------
@cli.command()
def balance():
    '''Показать текущий баланс'''
    bal = manager.get_balance()
    click.echo(f" Текущий баланс: {bal:.2f}")

# ---------- LIST ----------
@cli.command()
@click.option('--category', default=None, help='Фильтр по категории')
@click.option('--start', default=None, help='Начальная дата (ГГГГ-ММ-ДД)')
@click.option('--end', default=None, help='Конечная дата (ГГГГ-ММ-ДД)')
def list(category, start, end):
    '''Показать список транзакций'''
    trans = manager.get_transactions(category, start, end)
    if not trans:
        click.echo("Нет транзакций.")
        return
    # Выводим с ID
    for t in trans:
        sign = '+' if t['type'] == 'income' else '-'
        click.echo(f"{t['id']:3}  {t['date']}  {sign}{t['amount']:8.2f}  {t['category']:15}  {t['description']}")

# ---------- REPORT ----------
@cli.command()
@click.option('--year', default=None, type=int, help='Год (по умолчанию текущий)')
@click.option('--month', default=None, type=int, help='Месяц (1-12, по умолчанию текущий)')
def report(year, month):
    '''Отчёт по доходам и расходам за месяц'''
    if year is None or month is None:
        today = date.today()
        year = year or today.year
        month = month or today.month
    summary = manager.get_summary_by_month(year, month)
    click.echo(f"\n Отчёт за {year}-{month:02d}")
    click.echo("Доходы:")
    total_inc = 0
    for cat, amt in summary['income'].items():
        click.echo(f"  {cat}: {amt:.2f}")
        total_inc += amt
    click.echo(f"  Всего доходов: {total_inc:.2f}")
    click.echo("Расходы:")
    total_exp = 0
    for cat, amt in summary['expense'].items():
        click.echo(f"  {cat}: {amt:.2f}")
        total_exp += amt
    click.echo(f"  Всего расходов: {total_exp:.2f}")
    click.echo(f"  Экономия: {total_inc - total_exp:.2f}")

# ---------- DELETE ----------
@cli.command()
@click.argument('transaction_id', type=int)
def delete(transaction_id):
    '''Удалить транзакцию по ID'''
    if manager.delete_transaction(transaction_id):
        save_data(manager.transactions)
        click.echo(f" Транзакция {transaction_id} удалена.")
    else:
        click.echo(f" Транзакция с ID {transaction_id} не найдена.")

# ---------- EDIT ----------
@cli.command()
@click.argument('transaction_id', type=int)
@click.option('--date', 'date_str', help='Новая дата (ГГГГ-ММ-ДД)')
@click.option('--type', 'trans_type', type=click.Choice(['income', 'expense'], case_sensitive=False), help='Новый тип')
@click.option('--amount', type=float, help='Новая сумма')
@click.option('--category', help='Новая категория')
@click.option('--description', help='Новое описание')
def edit(transaction_id, date_str, trans_type, amount, category, description):
    '''Редактировать транзакцию по ID'''
    kwargs = {}
    if date_str is not None:    kwargs['date'] = date_str
    if trans_type is not None:  kwargs['type'] = trans_type
    if amount is not None:      kwargs['amount'] = amount
    if category is not None:    kwargs['category'] = category
    if description is not None: kwargs['description'] = description

    if not kwargs:
        click.echo(" Не указано ни одного поля для изменения.")
        return

    ok, msg = manager.edit_transaction(transaction_id, **kwargs)
    if ok:
        save_data(manager.transactions)
        click.echo(f" Транзакция {transaction_id} обновлена.")
    else:
        click.echo(f" Ошибка: {msg}")

# ---------- EXPORT ----------
@cli.command()
@click.option('--file', 'filename', default='export.csv', help='Имя выходного файла')
@click.option('--category', default=None, help='Фильтр по категории')
@click.option('--start', default=None, help='Начальная дата')
@click.option('--end', default=None, help='Конечная дата')
def export(filename, category, start, end):
    '''Экспортировать транзакции в CSV'''
    trans = manager.get_transactions(category, start, end)
    if not trans:
        click.echo("Нет данных для экспорта.")
        return
    with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=['id', 'date', 'type', 'amount', 'category', 'description'])
        writer.writeheader()
        writer.writerows(trans)
    click.echo(f" Экспортировано {len(trans)} записей в {filename}")

# ---------- CHART ----------
@cli.command()
@click.option('--year', default=None, type=int, help='Год (по умолчанию текущий)')
@click.option('--month', default=None, type=int, help='Месяц (1-12, по умолчанию текущий)')
def chart(year, month):
    '''Показать круговую диаграмму расходов за месяц'''
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        click.echo(" Для графиков установите matplotlib: pip install matplotlib")
        return
    if year is None or month is None:
        today = date.today()
        year = year or today.year
        month = month or today.month
    summary = manager.get_summary_by_month(year, month)
    expenses = summary['expense']
    if not expenses:
        click.echo("Нет расходов за этот месяц.")
        return
    # Построим круговую диаграмму
    labels = list(expenses.keys())
    sizes = list(expenses.values())
    plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
    plt.title(f'Расходы за {year}-{month:02d}')
    plt.axis('equal')
    plt.show()

if __name__ == '__main__':
    cli()