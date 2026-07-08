# models.py
from datetime import date

class FinanceManager:
    def __init__(self, transactions=None):
        self.transactions = transactions if transactions is not None else []
        # Убедимся, что у каждой транзакции есть id
        self._ensure_ids()

    def _ensure_ids(self):
        """Добавляет id, если его нет (для старых данных)."""
        max_id = 0
        for t in self.transactions:
            if 'id' not in t:
                t['id'] = max_id + 1
                max_id = t['id']
            else:
                if t['id'] > max_id:
                    max_id = t['id']
        # Если список пуст, следующий id будет 1
        self._next_id = max_id + 1

    def _generate_id(self):
        """Генерирует новый уникальный id."""
        new_id = self._next_id
        self._next_id += 1
        return new_id

    def add_transaction(self, amount, category, description='', trans_type='expense', date_str=None):
        """Добавить транзакцию с автоматическим id."""
        if date_str is None:
            date_str = date.today().isoformat()
        # простая валидация даты
        try:
            date.fromisoformat(date_str)
        except ValueError:
            return False, "Неверный формат даты (нужно ГГГГ-ММ-ДД)"
        if amount <= 0:
            return False, "Сумма должна быть положительной"
        t = {
            'id': self._generate_id(),
            'date': date_str,
            'type': trans_type,
            'amount': float(amount),
            'category': category,
            'description': description
        }
        self.transactions.append(t)
        return True, "OK"

    def delete_transaction(self, trans_id):
        """Удаляет транзакцию по id. Возвращает True, если удалено."""
        for i, t in enumerate(self.transactions):
            if t['id'] == trans_id:
                del self.transactions[i]
                return True
        return False

    def edit_transaction(self, trans_id, **kwargs):
        """Редактирует поля транзакции. Возвращает True, если найдено."""
        for t in self.transactions:
            if t['id'] == trans_id:
                # Разрешаем менять: date, type, amount, category, description
                for key, value in kwargs.items():
                    if key in ('date', 'type', 'amount', 'category', 'description'):
                        if key == 'amount':
                            value = float(value)
                            if value <= 0:
                                return False, "Сумма должна быть положительной"
                        if key == 'date':
                            try:
                                date.fromisoformat(value)
                            except ValueError:
                                return False, "Неверный формат даты"
                        t[key] = value
                return True, "OK"
        return False, "Транзакция не найдена"

    def get_balance(self):
        total_income = sum(t['amount'] for t in self.transactions if t['type'] == 'income')
        total_expense = sum(t['amount'] for t in self.transactions if t['type'] == 'expense')
        return total_income - total_expense

    def get_transactions(self, category=None, start_date=None, end_date=None):
        result = self.transactions
        if category:
            result = [t for t in result if t['category'].lower() == category.lower()]
        if start_date:
            result = [t for t in result if t['date'] >= start_date]
        if end_date:
            result = [t for t in result if t['date'] <= end_date]
        return result

    def get_summary_by_month(self, year=None, month=None):
        if year is None or month is None:
            today = date.today()
            year = today.year
            month = today.month
        start = f"{year}-{month:02d}-01"
        if month == 12:
            end = f"{year}-12-31"
        else:
            end = f"{year}-{month+1:02d}-01"
        month_trans = self.get_transactions(start_date=start, end_date=end)
        summary = {'income': {}, 'expense': {}}
        for t in month_trans:
            cat = t['category']
            if t['type'] == 'income':
                summary['income'][cat] = summary['income'].get(cat, 0) + t['amount']
            else:
                summary['expense'][cat] = summary['expense'].get(cat, 0) + t['amount']
        return summary