from flask import Flask, request, render_template
import csv
import os
from collections import defaultdict
from datetime import datetime

app = Flask(__name__)
FILENAME = "expenses.csv"

# Create file if it doesn't exist
def create_file():
    if not os.path.exists(FILENAME):
        with open(FILENAME, 'w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(["Date", "Category", "Amount", "Description"])

create_file()

@app.route('/')
def index():
    expenses = []
    total = 0
    monthly_summary = defaultdict(float)
    yearly_summary = defaultdict(float)

    with open(FILENAME, 'r') as file:
        reader = csv.reader(file)
        next(reader)
        for row in reader:
            try:
                amount = float(row[2])
                # Strict date parsing
                date_obj = datetime.strptime(row[0], '%Y-%m-%d')
                year = date_obj.year
                if year < 2000 or year > 2099:
                    continue  # Skip invalid year
                total += amount
                expenses.append(row)

                # Monthly and Yearly summary
                month_key = date_obj.strftime('%B %Y')
                year_key = date_obj.strftime('%Y')
                monthly_summary[month_key] += amount
                yearly_summary[year_key] += amount
            except:
                continue

    return render_template(
        'index.html',
        expenses=expenses,
        total=total,
        monthly_summary=dict(monthly_summary),
        yearly_summary=dict(yearly_summary)
    )

@app.route('/add', methods=['POST'])
def add():
    try:
        date_input = request.form['date']
        # Strict date validation
        date_obj = datetime.strptime(date_input, '%Y-%m-%d')
        if not (2000 <= date_obj.year <= 2099):
            return "❌ Invalid year. Year must be 2000–2099 and exactly 4 digits.", 400

        data = [
            date_input,
            request.form['category'],
            request.form['amount'],
            request.form['description']
        ]
        with open(FILENAME, 'a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(data)
        return index()

    except ValueError:
        return "❌ Invalid date format. Use YYYY-MM-DD.", 400
if __name__ == '__main__':
    app.run(debug=True)
