# app.py
from flask import Flask, render_template, request
from scrapper import fetch_case_data
from database import setup_database, log_request

app = Flask(__name__)

@app.route('/')
def index():
    """Renders the main search page."""
    return render_template('index.html')

@app.route('/search', methods=['POST'])
def search():
    """Handles the form submission, calls the scraper, logs the request, and displays results."""
    case_type = request.form.get('case_type')
    case_number = request.form.get('case_number')
    case_year = request.form.get('case_year')

    # Call the scraper function
    result = fetch_case_data(case_type, case_number, case_year)
    
    # Log the request and response
    if 'error' in result:
        log_request(case_type, case_number, case_year, result.get("html"), f"ERROR: {result['error']}")
        return render_template('index.html', error=result['error'])
    else:
        log_request(case_type, case_number, case_year, result.get("html"), "SUCCESS")
        return render_template('index.html', data=result['data'])

if __name__ == '__main__':
    # Setup the database on first run
    setup_database()
    app.run(debug=True)