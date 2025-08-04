# eCourts Case Scraper Web App ⚖️

This project is a simple Flask web application that allows a user to search for case information on the Indian eCourts services website. It automates the process of entering case details, solving the CAPTCHA, and scraping the resulting case metadata and order/judgment links.

## Features

* **Simple Web UI:** An easy-to-use form to input Case Type, Case Number, and Filing Year.
* **Automated Scraping:** Uses **Selenium** to programmatically control a web browser, navigating the dynamic eCourts website.
* **CAPTCHA Handling:** Includes a simple solver for the math-based text CAPTCHAs used on the site.
* **Data Parsing:** Parses the results page using **BeautifulSoup** to extract key information like:
    * Parties’ names
    * Filing and next-hearing dates
    * A link to the latest order/judgment PDF.
* **Query Logging:** Logs every search query and its outcome (success or error) into a local **SQLite** database (`queries.db`).
* **Dynamic Display:** Renders the scraped details cleanly on the user interface and provides a direct link to download the PDF.
* **Error Handling:** Displays user-friendly messages for invalid case numbers, site downtime, or other scraping errors.

---
## Technology Stack

* **Backend:** Python, Flask
* **Web Scraping & Automation:** Selenium, BeautifulSoup, webdriver-manager
* **Database:** SQLite
* **Frontend:** HTML, Tailwind CSS (via CDN)