# Project Report: RPA Practical Assignment – Dashboard-Driven Automation (OrangeHRM)

## 1. Project Title
**RPA Practical Assignment – Dashboard-Driven Automation (OrangeHRM)**

## 2. Project Introduction
This project implements a dashboard-driven Robotic Process Automation (RPA) solution using Python, Flask, and Selenium WebDriver. Instead of running a standalone automation script with hardcoded values, the user interacts with a clean web-based dashboard to supply OrangeHRM login credentials and new employee details. Submitting the dashboard form triggers the backend to execute the end-to-end browser automation workflow on the OrangeHRM demo application (`https://opensource-demo.orangehrmlive.com`), extract employee records into a CSV file, and return the verified employee information and execution status to the dashboard.

## 3. Project Objective
- Build a simple frontend dashboard where the user enters OrangeHRM login credentials and employee details (First Name, Last Name, Employee ID).
- Trigger and control the complete OrangeHRM login, employee creation, verification, employee list extraction, and logout workflow directly from the dashboard.
- Display the verified inserted employee details and actual automation execution status (Success or Failure) back on the dashboard.

## 4. Assignment Requirements
Per the assignment specification (`Python Assignment_Dashboard_Automation_OrangeHRM (1).pdf`), the project fulfills the following core requirements:
- **Frontend Dashboard**: Built with HTML and CSS, containing inputs for Login Credentials (`Username`, `Password`), Employee Details (`First Name`, `Last Name`, `Employee ID`), a Submit button, and a result display panel.
- **No Hardcoded Credentials**: Credentials are entered through the dashboard and passed dynamically to the automation script.
- **Automated Tasks**:
  1. Open `https://opensource-demo.orangehrmlive.com`.
  2. Login using dashboard-provided credentials.
  3. Navigate to the PIM section.
  4. Add a new employee using dashboard-provided details.
  5. Verify employee creation success on the application.
  6. Extract employee list data and save it to a CSV file.
  7. Logout from the application.
- **Technical Standards**: Python with Selenium, Flask backend, explicit waits, exception handling, and step-by-step logging without exposing passwords.
- **Deliverables**: Complete source code (packaged as ZIP), dashboard UI files, automation script, before/after dashboard screenshots, and extracted CSV file.

## 5. Project Scope
**In Scope:**
- Dashboard UI for credential and employee input, automation trigger, and result display.
- Flask backend routing and validation.
- Selenium automation for OrangeHRM login, PIM navigation, Add Employee, verification, Employee List CSV export, and logout.
- Explicit waits, exception handling, and step-by-step logging.

**Out of Scope (Excluded per Assignment Rules):**
- User registration or separate authentication systems.
- Database integration.
- Employee update or delete operations.
- Additional HRMS modules (Attendance, Payroll, Leave, etc.).
- Analytics charts, graphs, or role-based access control.

## 6. Technology Stack
- **Programming Language**: Python 3.14.6
- **Web Backend**: Flask 3.1.3
- **Browser Automation**: Selenium 4.54.0 (with Google Chrome & Selenium Manager)
- **Frontend**: HTML5, CSS3 (plus minimal vanilla JavaScript for submit-button loading state)
- **Data Storage**: CSV (`csv` standard library module)
- **Logging**: Python `logging` module

## 7. Software Requirements
- Python 3.10+ (tested on Python 3.14.6)
- Google Chrome browser
- Internet connection (to reach `https://opensource-demo.orangehrmlive.com`)
- Python packages listed in `requirements.txt`:
  - `flask>=3.0.0`
  - `selenium>=4.20.0`

## 8. Project Folder Structure
```text
PYTHON_TEST/
├── app.py                      # Flask web server and request handler
├── automation.py               # Selenium RPA workflow implementation
├── requirements.txt            # Python package dependencies
├── PROJECT_REPORT.md           # Project documentation and test report
├── orangehrm_rpa_project.zip   # Packaged project deliverables
├── templates/
│   └── index.html              # Dashboard HTML template
├── static/
│   └── style.css               # Dashboard stylesheet
├── data/
│   └── employees.csv           # Extracted OrangeHRM employee list
├── logs/
│   └── automation.log          # Step-by-step automation execution log
└── screenshots/
    ├── dashboard_before.png    # Dashboard screenshot before execution
    └── dashboard_after.png     # Dashboard screenshot after execution
```

## 9. Project Architecture
The application follows a straightforward client-server RPA architecture:
1. **Browser (Frontend)**: Renders `templates/index.html` styled by `static/style.css`. Submits form inputs via HTTP `POST /run`.
2. **Flask Backend (`app.py`)**: Validates form fields, invokes `run_orangehrm_automation(...)` in `automation.py`, and renders `index.html` with the returned status and verified employee details.
3. **Selenium Automation Engine (`automation.py`)**: Launches Chrome, executes the 7-step OrangeHRM workflow using explicit waits, writes extracted employee records to `data/employees.csv`, logs each step to `logs/automation.log`, and returns a structured result dictionary.

## 10. Frontend Dashboard Implementation
- **`templates/index.html`**: Provides two main cards side by side:
  - *Automation Configuration*: A form (`method="POST"`, `action="/run"`) grouped into **Login Credentials** (`username`, `password`) and **Employee Details** (`first_name`, `last_name`, `employee_id`), followed by the **Submit & Run Automation** button. A small inline script disables the button during execution to prevent duplicate submissions.
  - *Automation Result*: Displays a status banner (`Success` or `Failure`), an execution message, a table showing the verified `First Name`, `Last Name`, `Employee ID`, and extracted CSV path/record count, and a **Download CSV** button (`#download-csv-btn`) shown only when automation succeeds and the CSV file is generated.
- **`static/style.css`**: Implements a responsive two-column grid layout, clean form styling, focus states, distinct green/red status banners for Success and Failure states, and `.btn-download` styling for the Download CSV button.

## 11. Backend Implementation
- **`app.py`**:
  - `GET /`: Renders `index.html` in its initial empty-result state.
  - `POST /run`: Extracts `username`, `password`, `first_name`, `last_name`, and `employee_id` from `request.form`. If any field is missing, returns HTTP 400 with a failure banner. Otherwise, calls `run_orangehrm_automation(...)` and passes the returned dictionary to `index.html`.
  - `GET /download-csv`: Checks whether `data/employees.csv` exists on disk. If present, serves the existing file directly using Flask's `send_file(CSV_OUTPUT_PATH, mimetype="text/csv", as_attachment=True, download_name="employees.csv")` without regenerating or modifying it. If missing, renders the dashboard with a failure message and returns HTTP `404`.
  - Binds to `127.0.0.1:5000`.

## 12. Python Selenium Automation Implementation
- **`automation.py`**:
  - Uses `WebDriverWait` (`DEFAULT_TIMEOUT = 20` seconds) and `expected_conditions` for all page transitions and element interactions.
  - Uses `_wait_for_loaders_to_clear()` to wait for `.oxd-form-loader` and `.oxd-loading-spinner` overlays to disappear before interacting with reactive OrangeHRM inputs.
  - Uses `_clear_and_type()` with `Ctrl+A` + `Backspace` (and `ElementClickInterceptedException` retry after loader wait) so pre-filled reactive fields such as `Employee Id` are reliably replaced.

## 13. Complete Automation Workflow
The `run_orangehrm_automation()` function executes these steps in strict order:
1. **Open OrangeHRM**: Navigates to `https://opensource-demo.orangehrmlive.com` and waits for `username` and `password` fields.
2. **Login**: Enters dashboard credentials, clicks Submit, and verifies `/dashboard` URL and breadcrumb visibility (or detects `.oxd-alert-content-text` on invalid login).
3. **Navigate to PIM**: Clicks the PIM sidebar link and waits for `/pim/` URL and loaders to clear.
4. **Add New Employee**: Opens the `Add Employee` tab, enters `firstName`, `lastName`, and `Employee Id`, clicks Save, and checks for validation errors.
5. **Verify Employee Creation**: Confirms redirection to `/pim/viewPersonalDetails` and verifies that the loaded `firstName`, `lastName`, and `Employee Id` values match the submitted inputs.
6. **Extract Employee List Data**: Navigates to `Employee List`, waits for `.oxd-table-body .oxd-table-card` rows, extracts table headers and row values, and writes them to `data/employees.csv`.
7. **Logout**: Opens the user dropdown (`.oxd-userdropdown-tab`), clicks `Logout`, and waits for the login screen (`username` input) to reappear.

## 14. Employee Creation and Verification
In `_add_employee()`, OrangeHRM auto-generates an Employee ID by default. `_clear_and_type()` clears the existing value via `Ctrl+A` and `Backspace` before entering the user's `employee_id`. After clicking Save, `_verify_employee_creation()` waits for `/pim/viewPersonalDetails`, waits for the form fields to populate, and asserts that the actual `firstName`, `lastName`, and `Employee Id` values on the page match the dashboard inputs before reporting success.

## 15. Employee List Data Extraction
In `_extract_employee_list_to_csv()`, the script navigates to `Employee List`, waits for `.oxd-table-body` and `.oxd-table-card` elements to render, reads column headers from `.oxd-table-header .oxd-table-header-cell` (excluding the leading checkbox and trailing actions columns), and extracts each employee row's cell values.

## 16. CSV File Generation
Extracted employee records are written to `data/employees.csv` using Python's `csv.writer` with `newline=""` and `encoding="utf-8-sig"` (UTF-8 with BOM so special characters display properly in Microsoft Excel). During actual execution, 50 employee records plus 1 header row (51 lines total) were written to [employees.csv](data/employees.csv).

## 17. Exception Handling
- Custom `AutomationError` is raised with descriptive messages for:
  - Page loading timeout (`Page loading failure`)
  - Invalid credentials or dashboard timeout (`Login failure`)
  - PIM navigation failure (`PIM navigation failure`)
  - Validation errors or save timeout (`Employee creation failure`)
  - Personal Details mismatch or timeout (`Employee creation verification failure`)
  - Empty table or file write error (`Employee data extraction/CSV failure`)
  - Logout timeout (`Logout failure`)
- `WebDriverException` and unexpected `Exception` are caught in `run_orangehrm_automation()` and returned as `{"success": False, "status": "Failure", "message": ...}`.
- A `finally:` block ensures `driver.quit()` is always called to close Chrome and release resources.

## 18. Logging Implementation
- `_configure_logger()` writes timestamped logs (`%(asctime)s [%(levelname)s] %(message)s`) to `logs/automation.log` and stdout.
- Every step (browser init, website open, login, PIM navigation, employee creation, verification, CSV extraction, logout, completion/failure, and browser cleanup) is logged.
- Passwords are **never** written to logs (login logs record `Attempting login for username '<user>' (password masked).`).

## 19. Installation and Setup Instructions
1. Ensure Python 3.10+ and Google Chrome are installed.
2. Open a terminal in the project directory (`PYTHON_TEST`).
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

## 20. Instructions to Run the Project
1. Start the Flask application:
   ```powershell
   python app.py
   ```
2. Open a web browser and navigate to:
   ```text
   http://127.0.0.1:5000
   ```

## 21. Instructions to Use the Dashboard
1. Under **Login Credentials**, enter the OrangeHRM demo username (`Admin`) and password (`admin123`).
2. Under **Employee Details**, enter `First Name`, `Last Name`, and `Employee ID`.
3. Click **Submit & Run Automation**.
4. Wait for the Selenium automation to complete (the button shows *Running Automation... Please Wait*).
5. Review the **Automation Result** panel for the `Success` or `Failure` status, verified employee details, and generated CSV path (`data/employees.csv`).

## 22. Test Cases and Actual Test Results

| Test ID | Test Case | Input / Action | Actual Observed Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| TC-01 | Dashboard Load | `GET http://127.0.0.1:5000/` | Dashboard rendered with all 5 input fields, Submit button, empty result state, and Download CSV button hidden. | Pass |
| TC-02 | End-to-End Automation (Valid Credentials) | Username: `Admin`, Password: `admin123`, First Name: `Rohan`, Last Name: `Verma`, Employee ID: `97123` | Logged in, navigated to PIM, created & verified `Rohan Verma` (`97123`), extracted 50 records to `data\employees.csv`, logged out. Dashboard displayed `Status: Success` and the **Download CSV** button. | Pass |
| TC-03 | Download CSV Endpoint (File Exists) | `GET http://127.0.0.1:5000/download-csv` | Returned HTTP `200`, `Content-Disposition: attachment; filename=employees.csv`, `1723` bytes matching `data/employees.csv` with `utf-8-sig` BOM (`\xef\xbb\xbf`). | Pass |
| TC-04 | Download CSV Endpoint (Missing File) | `GET http://127.0.0.1:5000/download-csv` with `data/employees.csv` temporarily absent | Returned HTTP `404` and displayed `"CSV file not found. Please run the automation first to generate it."` | Pass |
| TC-05 | Invalid Credentials Exception Handling | Username: `InvalidUser`, Password: `WrongPass123`, First Name: `Test`, Last Name: `User`, Employee ID: `99998` | OrangeHRM returned `Invalid credentials` alert; automation caught `AutomationError`, closed browser, and dashboard displayed `Status: Failure` with Download CSV button hidden. | Pass |
| TC-06 | Logging & Credential Masking | Inspected `logs/automation.log` | All steps logged with timestamps; password never appeared in logs. | Pass |

## 23. Dashboard Screenshots Before and After Execution

### Before Execution
![Dashboard Before Execution](screenshots/dashboard_before.png)

### After Execution
![Dashboard After Execution](screenshots/dashboard_after.png)

## 24. Assignment Requirements Completion Checklist
- [x] Frontend dashboard built with HTML and CSS
- [x] Login credentials input fields (`Username`, `Password`)
- [x] Employee details input fields (`First Name`, `Last Name`, `Employee ID`)
- [x] Submit button triggers complete automation from dashboard
- [x] Inserted employee details and Success/Failure status displayed on dashboard
- [x] Credentials not hardcoded in backend or automation script
- [x] Step 1: Open OrangeHRM (`https://opensource-demo.orangehrmlive.com`)
- [x] Step 2: Login and verify success
- [x] Step 3: Navigate to PIM
- [x] Step 4: Add New Employee
- [x] Step 5: Verify employee creation on OrangeHRM
- [x] Step 6: Extract employee list data and save to CSV (`data/employees.csv`)
- [x] Step 7: Logout from OrangeHRM
- [x] Proper Selenium explicit waits and exception handling
- [x] Step-by-step logging without exposing passwords (`logs/automation.log`)
- [x] Before and after dashboard screenshots captured
- [x] Source code packaged into ZIP (`orangehrm_rpa_project.zip`)
- [x] Detailed `PROJECT_REPORT.md` created

---

## Additional Usability Enhancement – Download CSV Button

**Note: This feature was not explicitly required in the original assignment PDF. It has been added solely to improve user convenience and accessibility.**

The original assignment required generating a CSV or Excel file containing the extracted employee data.

A **Download CSV** button has been added to the Automation Result section, allowing users to download the generated CSV file directly from the dashboard without executing terminal commands or manually navigating to the project directory.

### Benefits

- Eliminates the need to use terminal commands to access the CSV file.
- Allows users to download extracted employee data directly from the dashboard.
- Makes the application more user-friendly.
- Simplifies access to automation results.
- Does not modify the original automation workflow or mandatory assignment requirements.

**All original assignment requirements remain unchanged. This button is an additional usability enhancement, not a mandatory assignment requirement.**

---

## 25. Project Deliverables
1. Complete project source code (`app.py`, `automation.py`, `requirements.txt`)
2. Dashboard UI files (`templates/index.html`, `static/style.css`)
3. Selenium automation script (`automation.py`)
4. Before and after screenshots (`screenshots/dashboard_before.png`, `screenshots/dashboard_after.png`)
5. Extracted employee data CSV (`data/employees.csv`)
6. Packaged ZIP archive (`orangehrm_rpa_project.zip`)
7. Detailed project report (`PROJECT_REPORT.md`)

## 26. Final Conclusion
The dashboard-driven OrangeHRM RPA automation project was implemented, executed, and verified end-to-end against `https://opensource-demo.orangehrmlive.com`. All mandatory functional, technical, logging, exception-handling, and deliverable requirements from the assignment specification were completed and tested with real execution outputs.
