# scraper.py
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time

def solve_captcha(text: str):
    """Solves simple math CAPTCHAs like '5 + 3 ='."""
    try:
        # Clean up the string, remove '=' if present
        text = text.replace('=', '').strip()
        parts = text.split()
        num1 = int(parts[0])
        operator = parts[1]
        num2 = int(parts[2])

        if operator == '+':
            return num1 + num2
        elif operator == '-':
            return num1 - num2
        elif operator == '*':
            return num1 * num2
    except (ValueError, IndexError):
        # Return None if parsing fails for any reason
        return None
    return None

def fetch_case_data(case_type: str, case_number: str, case_year: str):
    """
    Uses Selenium to navigate the eCourts website, fill the form,
    solve the CAPTCHA, and scrape the case data.
    """
    options = webdriver.ChromeOptions()
    # To run without a visible browser window, uncomment the next line
    # options.add_argument('--headless')
    options.add_argument('--disable-gpu')
    options.add_argument('--no-sandbox')
    options.add_argument("window-size=1200,800")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    
    try:
        driver.get("https://services.ecourts.gov.in/ecourtindia_v6/")
        wait = WebDriverWait(driver, 20)

        # Go to the 'Case Number' search page
        wait.until(EC.element_to_be_clickable((By.ID, 'cino_case_status'))).click()

        # Fill the form details
        # Note: These selectors might change. You may need to inspect the page to find the current ones.
        wait.until(EC.visibility_of_element_located((By.ID, 'sess_dist_code')))
        Select(driver.find_element(By.ID, 'sess_dist_code')).select_by_visible_text('Delhi')
        time.sleep(1) # Wait for the next dropdown to populate
        Select(driver.find_element(By.ID, 'sess_court_code')).select_by_visible_text('High Court of Delhi')
        
        Select(driver.find_element(By.ID, 'case_type_code')).select_by_visible_text(case_type)
        driver.find_element(By.ID, 'search_case_no').send_keys(case_number)
        driver.find_element(By.ID, 'rgyear').send_keys(case_year)
        
        # Solve and enter CAPTCHA
        captcha_text = driver.find_element(By.CSS_SELECTOR, '.captcha_image_span').text
        captcha_solution = solve_captcha(captcha_text)
        
        if captcha_solution is None:
            return {"error": "Could not parse or solve the CAPTCHA.", "html": driver.page_source}
            
        driver.find_element(By.ID, 'captcha').send_keys(captcha_solution)
        driver.find_element(By.ID, 'search_button').click()

        # Wait for results or error message
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '#case_details_table, .error_msg')))
        
        page_html = driver.page_source
        soup = BeautifulSoup(page_html, 'html.parser')
        
        # Check for "invalid case" error messages
        error_div = soup.find('div', class_='error_msg')
        if error_div and "Invalid" in error_div.text:
            return {"error": "Invalid case details provided.", "html": page_html}

        # --- Parse the data ---
        # Note: These selectors are examples and must be verified by inspecting the results page HTML.
        case_details_table = soup.find('table', id='case_details_table')
        if not case_details_table:
             return {"error": "Could not find the case details table.", "html": page_html}
        
        # Example of extracting data
        parties_element = case_details_table.find('label', id='petitioner_advocate_id') # Example selector
        parties = parties_element.text.strip() if parties_element else "Not Found"

        filing_date_element = case_details_table.find('td', text='Filing Date').find_next_sibling('td') # Example
        filing_date = filing_date_element.text.strip() if filing_date_element else "Not Found"

        next_hearing_element = case_details_table.find('td', text='Next Hearing Date').find_next_sibling('td') # Example
        next_hearing_date = next_hearing_element.text.strip() if next_hearing_element else "Not Found"
        
        # Find the most recent order PDF link
        orders_table = soup.find('table', id='history_table') # Example selector
        pdf_link = "Not Found"
        if orders_table:
            first_row = orders_table.find('tbody').find('tr')
            if first_row:
                link_tag = first_row.find('a', href=lambda href: href and '.pdf' in href)
                if link_tag:
                    pdf_link = link_tag['href']

        return {
            "data": {
                "parties": parties,
                "filing_date": filing_date,
                "next_hearing_date": next_hearing_date,
                "latest_order_pdf": pdf_link
            },
            "html": page_html
        }

    except Exception as e:
        return {"error": f"An unexpected error occurred: {str(e)}", "html": driver.page_source if 'driver' in locals() else ""}
    finally:
        if 'driver' in locals():
            driver.quit()