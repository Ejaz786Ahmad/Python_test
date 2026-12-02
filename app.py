"""Flask backend for the OrangeHRM RPA Automation Dashboard."""

import os
from flask import Flask, render_template, request, send_file

from automation import run_orangehrm_automation

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_OUTPUT_PATH = os.path.join(BASE_DIR, "data", "employees.csv")
LOG_FILE_PATH = os.path.join(BASE_DIR, "logs", "automation.log")


@app.route("/", methods=["GET"])
def index():
    """Render the dashboard homepage."""
    return render_template("index.html", result=None, form_data=None)


@app.route("/run", methods=["POST"])
def run_automation():
    """Receive dashboard inputs, trigger Selenium automation, and render results."""
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    first_name = request.form.get("first_name", "").strip()
    last_name = request.form.get("last_name", "").strip()
    employee_id = request.form.get("employee_id", "").strip()

    form_data = {
        "username": username,
        "first_name": first_name,
        "last_name": last_name,
        "employee_id": employee_id,
    }

    if not all([username, password, first_name, last_name, employee_id]):
        result = {
            "success": False,
            "status": "Failure",
            "message": "All fields (Username, Password, First Name, Last Name, Employee ID) are required.",
            "first_name": first_name or "-",
            "last_name": last_name or "-",
            "employee_id": employee_id or "-",
            "csv_path": None,
            "extracted_count": 0,
        }
        return render_template("index.html", result=result, form_data=form_data), 400

    result = run_orangehrm_automation(
        username=username,
        password=password,
        first_name=first_name,
        last_name=last_name,
        employee_id=employee_id,
        csv_path=CSV_OUTPUT_PATH,
        log_path=LOG_FILE_PATH,
    )

    return render_template("index.html", result=result, form_data=form_data)


@app.route("/download-csv", methods=["GET"])
def download_csv():
    """Download the generated employees.csv file if it exists."""
    if not os.path.isfile(CSV_OUTPUT_PATH):
        result = {
            "success": False,
            "status": "Failure",
            "message": "CSV file not found. Please run the automation first to generate it.",
            "first_name": "-",
            "last_name": "-",
            "employee_id": "-",
            "csv_path": None,
            "extracted_count": 0,
        }
        return render_template("index.html", result=result, form_data=None), 404

    return send_file(
        CSV_OUTPUT_PATH,
        mimetype="text/csv",
        as_attachment=True,
        download_name="employees.csv",
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
