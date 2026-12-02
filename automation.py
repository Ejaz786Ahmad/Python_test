"""Selenium RPA automation script for OrangeHRM."""

import csv
import logging
import os
from typing import Any, Dict, List

from selenium import webdriver
from selenium.common.exceptions import (
    ElementClickInterceptedException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

ORANGEHRM_URL = "https://opensource-demo.orangehrmlive.com"
DEFAULT_TIMEOUT = 20


class AutomationError(Exception):
    """Base exception for OrangeHRM automation failures."""


def _configure_logger(log_path: str) -> logging.Logger:
    """Configure file and console logging for automation steps."""
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    logger = logging.getLogger("orangehrm_rpa")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    return logger


def _create_driver(headless: bool = False) -> webdriver.Chrome:
    """Initialize and return a configured Chrome WebDriver instance."""
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    return webdriver.Chrome(options=options)


def _wait_for_loaders_to_clear(wait: WebDriverWait) -> None:
    """Wait until OrangeHRM loading spinners disappear."""
    wait.until(
        EC.invisibility_of_element_located((By.CSS_SELECTOR, ".oxd-form-loader"))
    )
    wait.until(
        EC.invisibility_of_element_located((By.CSS_SELECTOR, ".oxd-loading-spinner"))
    )


def _clear_and_type(element: Any, value: str, wait: WebDriverWait | None = None) -> None:
    """Clear a reactive input field reliably and type the given value."""
    try:
        element.click()
    except ElementClickInterceptedException:
        if wait is not None:
            _wait_for_loaders_to_clear(wait)
        element.click()
    element.send_keys(Keys.CONTROL + "a")
    element.send_keys(Keys.BACKSPACE)
    element.send_keys(value)


def _open_orangehrm(driver: webdriver.Chrome, wait: WebDriverWait, logger: logging.Logger) -> None:
    """Step 1: Open OrangeHRM website and wait for login form."""
    logger.info("Step 1: Opening OrangeHRM website: %s", ORANGEHRM_URL)
    try:
        driver.get(ORANGEHRM_URL)
        wait.until(EC.visibility_of_element_located((By.NAME, "username")))
        wait.until(EC.visibility_of_element_located((By.NAME, "password")))
        logger.info("OrangeHRM login page loaded successfully.")
    except TimeoutException as exc:
        raise AutomationError("Page loading failure: OrangeHRM login page did not load in time.") from exc


def _login(
    driver: webdriver.Chrome,
    wait: WebDriverWait,
    username: str,
    password: str,
    logger: logging.Logger,
) -> None:
    """Step 2: Login using dashboard-provided credentials and verify success."""
    logger.info("Step 2: Attempting login for username '%s' (password masked).", username)
    try:
        username_input = wait.until(EC.element_to_be_clickable((By.NAME, "username")))
        password_input = wait.until(EC.element_to_be_clickable((By.NAME, "password")))
        submit_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']")))

        _clear_and_type(username_input, username)
        _clear_and_type(password_input, password)
        submit_btn.click()

        wait.until(
            lambda d: "/dashboard" in d.current_url.lower()
            or len(d.find_elements(By.CSS_SELECTOR, ".oxd-alert-content-text")) > 0
        )

        alerts = driver.find_elements(By.CSS_SELECTOR, ".oxd-alert-content-text")
        if alerts:
            error_text = alerts[0].text.strip() or "Invalid credentials"
            raise AutomationError(f"Login failure: {error_text}")

        wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".oxd-topbar-header-breadcrumb")))
        logger.info("Login verified successfully.")
    except AutomationError:
        raise
    except TimeoutException as exc:
        raise AutomationError("Login failure: Timed out waiting for dashboard after login.") from exc


def _navigate_to_pim(driver: webdriver.Chrome, wait: WebDriverWait, logger: logging.Logger) -> None:
    """Step 3: Navigate to the PIM module."""
    logger.info("Step 3: Navigating to PIM section.")
    try:
        pim_link = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//span[normalize-space()='PIM']/ancestor::a"))
        )
        pim_link.click()
        wait.until(EC.url_contains("/pim/"))
        _wait_for_loaders_to_clear(wait)
        logger.info("Navigated to PIM section successfully.")
    except TimeoutException as exc:
        raise AutomationError("PIM navigation failure: Could not open PIM section.") from exc


def _add_employee(
    driver: webdriver.Chrome,
    wait: WebDriverWait,
    first_name: str,
    last_name: str,
    employee_id: str,
    logger: logging.Logger,
) -> None:
    """Step 4: Open Add Employee form, enter details, and save."""
    logger.info(
        "Step 4: Adding new employee (First Name: '%s', Last Name: '%s', Employee ID: '%s').",
        first_name,
        last_name,
        employee_id,
    )
    try:
        add_emp_tab = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//a[normalize-space()='Add Employee']"))
        )
        add_emp_tab.click()
        wait.until(EC.url_contains("/pim/addEmployee"))
        _wait_for_loaders_to_clear(wait)

        first_name_input = wait.until(EC.element_to_be_clickable((By.NAME, "firstName")))
        last_name_input = wait.until(EC.element_to_be_clickable((By.NAME, "lastName")))
        emp_id_input = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//label[normalize-space()='Employee Id']/ancestor::div[contains(@class,'oxd-input-group')]//input")
            )
        )
        _wait_for_loaders_to_clear(wait)

        _clear_and_type(first_name_input, first_name, wait)
        _clear_and_type(last_name_input, last_name, wait)
        _clear_and_type(emp_id_input, employee_id, wait)

        save_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']")))
        save_btn.click()

        wait.until(
            lambda d: "/pim/viewPersonalDetails" in d.current_url
            or len(d.find_elements(By.CSS_SELECTOR, ".oxd-input-field-error-message")) > 0
        )

        field_errors = driver.find_elements(By.CSS_SELECTOR, ".oxd-input-field-error-message")
        if field_errors:
            err_msgs = "; ".join(el.text.strip() for el in field_errors if el.text.strip())
            raise AutomationError(f"Employee creation failure: {err_msgs or 'Validation error on Add Employee form.'}")

        _wait_for_loaders_to_clear(wait)
        logger.info("Add Employee form submitted.")
    except AutomationError:
        raise
    except TimeoutException as exc:
        raise AutomationError("Employee creation failure: Timed out while saving employee.") from exc


def _verify_employee_creation(
    driver: webdriver.Chrome,
    wait: WebDriverWait,
    first_name: str,
    last_name: str,
    employee_id: str,
    logger: logging.Logger,
) -> Dict[str, str]:
    """Step 5: Verify that the employee was actually created on OrangeHRM."""
    logger.info("Step 5: Verifying employee creation on Personal Details page.")
    try:
        wait.until(EC.url_contains("/pim/viewPersonalDetails"))
        _wait_for_loaders_to_clear(wait)

        fn_input = wait.until(EC.visibility_of_element_located((By.NAME, "firstName")))
        ln_input = wait.until(EC.visibility_of_element_located((By.NAME, "lastName")))
        emp_id_input = wait.until(
            EC.visibility_of_element_located(
                (By.XPATH, "//label[normalize-space()='Employee Id']/ancestor::div[contains(@class,'oxd-input-group')]//input")
            )
        )

        wait.until(lambda d: fn_input.get_attribute("value").strip() != "")

        actual_first = fn_input.get_attribute("value").strip()
        actual_last = ln_input.get_attribute("value").strip()
        actual_id = emp_id_input.get_attribute("value").strip()

        if actual_first != first_name or actual_last != last_name or actual_id != employee_id:
            raise AutomationError(
                f"Employee verification mismatch: expected ({first_name}, {last_name}, {employee_id}), "
                f"found ({actual_first}, {actual_last}, {actual_id})."
            )

        logger.info(
            "Employee creation verified: First Name='%s', Last Name='%s', Employee ID='%s'.",
            actual_first,
            actual_last,
            actual_id,
        )
        return {
            "first_name": actual_first,
            "last_name": actual_last,
            "employee_id": actual_id,
        }
    except AutomationError:
        raise
    except TimeoutException as exc:
        raise AutomationError("Employee creation verification failure: Personal Details page did not load.") from exc


def _extract_employee_list_to_csv(
    driver: webdriver.Chrome,
    wait: WebDriverWait,
    csv_path: str,
    logger: logging.Logger,
) -> int:
    """Step 6: Navigate to Employee List, extract table data, and save to CSV."""
    logger.info("Step 6: Navigating to Employee List and extracting employee data.")
    try:
        emp_list_tab = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//a[normalize-space()='Employee List']"))
        )
        emp_list_tab.click()
        wait.until(EC.url_contains("/pim/viewEmployeeList"))
        _wait_for_loaders_to_clear(wait)

        wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".oxd-table-body")))
        rows = wait.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".oxd-table-body .oxd-table-card"))
        )

        header_cells = driver.find_elements(By.CSS_SELECTOR, ".oxd-table-header .oxd-table-header-cell")
        headers = [cell.text.strip() for cell in header_cells[1:-1]] if len(header_cells) > 2 else [
            "Id",
            "First (& Middle) Name",
            "Last Name",
            "Job Title",
            "Employment Status",
            "Sub Unit",
            "Supervisor",
        ]

        extracted_rows: List[List[str]] = []
        for row in rows:
            cells = row.find_elements(By.CSS_SELECTOR, ".oxd-table-cell")
            # Skip leading checkbox cell and trailing Actions cell
            data_cells = cells[1:-1] if len(cells) > 2 else cells
            values = [cell.text.strip() for cell in data_cells]
            if any(values):
                extracted_rows.append(values)

        if not extracted_rows:
            raise AutomationError("Employee data extraction failure: No employee records found in table.")

        os.makedirs(os.path.dirname(csv_path), exist_ok=True)
        with open(csv_path, mode="w", newline="", encoding="utf-8-sig") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(headers)
            writer.writerows(extracted_rows)

        logger.info("CSV generated at '%s' with %d employee records.", csv_path, len(extracted_rows))
        return len(extracted_rows)
    except AutomationError:
        raise
    except (TimeoutException, OSError) as exc:
        raise AutomationError(f"Employee data extraction/CSV failure: {exc}") from exc


def _logout(driver: webdriver.Chrome, wait: WebDriverWait, logger: logging.Logger) -> None:
    """Step 7: Logout from OrangeHRM application."""
    logger.info("Step 7: Logging out of OrangeHRM.")
    try:
        user_dropdown = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".oxd-userdropdown-tab"))
        )
        user_dropdown.click()

        logout_link = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//a[normalize-space()='Logout']"))
        )
        logout_link.click()

        wait.until(EC.visibility_of_element_located((By.NAME, "username")))
        logger.info("Logged out successfully.")
    except TimeoutException as exc:
        raise AutomationError("Logout failure: Could not complete logout.") from exc


def run_orangehrm_automation(
    username: str,
    password: str,
    first_name: str,
    last_name: str,
    employee_id: str,
    csv_path: str,
    log_path: str,
    headless: bool = False,
) -> Dict[str, Any]:
    """Execute the full OrangeHRM automation workflow and return execution details."""
    logger = _configure_logger(log_path)
    driver = None

    logger.info("Initializing Chrome browser for OrangeHRM automation.")
    try:
        driver = _create_driver(headless=headless)
        wait = WebDriverWait(driver, DEFAULT_TIMEOUT)

        _open_orangehrm(driver, wait, logger)
        _login(driver, wait, username, password, logger)
        _navigate_to_pim(driver, wait, logger)
        _add_employee(driver, wait, first_name, last_name, employee_id, logger)
        verified = _verify_employee_creation(driver, wait, first_name, last_name, employee_id, logger)
        extracted_count = _extract_employee_list_to_csv(driver, wait, csv_path, logger)
        _logout(driver, wait, logger)

        logger.info("Automation workflow completed successfully.")
        return {
            "success": True,
            "status": "Success",
            "message": "Employee created, verified, employee list exported to CSV, and logged out successfully.",
            "first_name": verified["first_name"],
            "last_name": verified["last_name"],
            "employee_id": verified["employee_id"],
            "csv_path": os.path.relpath(csv_path),
            "extracted_count": extracted_count,
        }
    except (AutomationError, WebDriverException) as exc:
        logger.error("Automation failed: %s", exc)
        return {
            "success": False,
            "status": "Failure",
            "message": str(exc),
            "first_name": first_name,
            "last_name": last_name,
            "employee_id": employee_id,
            "csv_path": None,
            "extracted_count": 0,
        }
    except Exception as exc:
        logger.exception("Unexpected error during automation.")
        return {
            "success": False,
            "status": "Failure",
            "message": f"Unexpected error: {exc}",
            "first_name": first_name,
            "last_name": last_name,
            "employee_id": employee_id,
            "csv_path": None,
            "extracted_count": 0,
        }
    finally:
        if driver is not None:
            try:
                driver.quit()
                logger.info("Browser closed and resources released.")
            except Exception:
                logger.warning("Failed to close browser cleanly.")
