from flask import Flask, render_template, request, jsonify
from date_class import Date
from database import Database
from datetime import datetime
import copy

app = Flask(__name__)

# Ініціалізація бази даних
db = Database()

# Глобальна змінна для зберігання поточної дати
current_date = Date(datetime.now().year, datetime.now().month, datetime.now().day)


@app.route('/')
def index():
    """Головна сторінка"""
    return render_template('index.html')


@app.route('/api/get_date', methods=['GET'])
def get_date():
    """Отримання поточної дати"""
    return jsonify(current_date.to_dict())


@app.route('/api/set_date', methods=['POST'])
def set_date():
    """Встановлення нової дати"""
    global current_date
    data = request.json
    try:
        new_date = Date(
            int(data['year']),
            int(data['month']),
            int(data['day'])
        )
        # Зберігаємо в БД
        db.save_operation('set_date', None, new_date)
        current_date = new_date
        return jsonify({'success': True, 'date': current_date.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/increase_year', methods=['POST'])
def increase_year():
    """Збільшення року на 1"""
    try:
        date_before = Date(current_date.year, current_date.month, current_date.day)
        current_date.increase_year()
        db.save_operation('increase_year', date_before, current_date)
        return jsonify({'success': True, 'date': current_date.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/decrease_year', methods=['POST'])
def decrease_year():
    """Зменшення року на 1"""
    try:
        date_before = Date(current_date.year, current_date.month, current_date.day)
        current_date.decrease_year()
        db.save_operation('decrease_year', date_before, current_date)
        return jsonify({'success': True, 'date': current_date.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/increase_month', methods=['POST'])
def increase_month():
    """Збільшення місяця на 1"""
    try:
        date_before = Date(current_date.year, current_date.month, current_date.day)
        current_date.increase_month()
        db.save_operation('increase_month', date_before, current_date)
        return jsonify({'success': True, 'date': current_date.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/decrease_month', methods=['POST'])
def decrease_month():
    """Зменшення місяця на 1"""
    try:
        date_before = Date(current_date.year, current_date.month, current_date.day)
        current_date.decrease_month()
        db.save_operation('decrease_month', date_before, current_date)
        return jsonify({'success': True, 'date': current_date.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/increase_day', methods=['POST'])
def increase_day():
    """Збільшення дня на 1"""
    try:
        date_before = Date(current_date.year, current_date.month, current_date.day)
        current_date.increase_day()
        db.save_operation('increase_day', date_before, current_date)
        return jsonify({'success': True, 'date': current_date.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/decrease_day', methods=['POST'])
def decrease_day():
    """Зменшення дня на 1"""
    try:
        date_before = Date(current_date.year, current_date.month, current_date.day)
        current_date.decrease_day()
        db.save_operation('decrease_day', date_before, current_date)
        return jsonify({'success': True, 'date': current_date.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/change_date', methods=['POST'])
def change_date():
    """Зміна дати на n днів"""
    data = request.json
    try:
        n_days = int(data['n_days'])
        date_before = Date(current_date.year, current_date.month, current_date.day)
        current_date.change_date(n_days)
        db.save_operation('change_date', date_before, current_date, parameter=n_days)
        return jsonify({'success': True, 'date': current_date.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/get_operations', methods=['GET'])
def get_operations():
    """Отримання всіх операцій з БД"""
    try:
        limit = request.args.get('limit', 100, type=int)
        operations = db.get_all_operations(limit)
        return jsonify({'success': True, 'operations': operations})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/filter_operations', methods=['POST'])
def filter_operations():
    """Фільтрація операцій за критеріями"""
    data = request.json
    try:
        operation_type = data.get('operation_type', 'all')
        date_from = data.get('date_from')
        date_to = data.get('date_to')
        limit = data.get('limit', 100)

        operations = db.filter_operations(operation_type, date_from, date_to, limit)
        return jsonify({'success': True, 'operations': operations})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/get_statistics', methods=['GET'])
def get_statistics():
    """Отримання статистики операцій"""
    try:
        stats = db.get_statistics()
        return jsonify({'success': True, 'statistics': stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


if __name__ == '__main__':
    print("Сервер запущено!")
    print("Відкрийте браузер за адресою: http://127.0.0.1:5000")
    app.run(debug=True, host='127.0.0.1', port=5000)
