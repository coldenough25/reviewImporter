import re
import unicodedata

from seleniumbase import Driver

import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException

def toUrlFormat(text: str) -> str:
    """
    Convert any text into a URL-friendly format:
    - Replace spaces with '-'
    - Remove accents (e.g., é → e, ç → c)
    - Remove special characters (!@#$%&*, etc.)
    - Keep only letters, digits, and hyphens
    - Convert to lowercase
    """
    if not isinstance(text, str):
        text = str(text)

    # Normalize to NFD form (separate base char + accent)
    text = unicodedata.normalize('NFD', text)

    # Remove diacritics (accents, ~, ^, `, etc.)
    text = ''.join(ch for ch in text if unicodedata.category(ch) != 'Mn')

    # Replace spaces (and consecutive spaces) with single hyphen
    text = re.sub(r'\s+', '-', text)

    # Remove any character that's not a-z, A-Z, 0-9, or '-'
    text = re.sub(r'[^a-zA-Z0-9-]', '', text)

    # Convert to lowercase and strip extra hyphens
    text = text.lower().strip('-')

    return text

driver = Driver(uc=True, headless=False)

#EDIT THE PAGE SO IT CAN GET DIFFERENT
driver.get("https://musicboard.app/lechner/reviews?page=2")
albumTitles = []
artists = []
reviewTitles = []
reviewTexts = []

exceptedReviews = []

try:
    wait = WebDriverWait(driver, 10).until(EC.visibility_of_all_elements_located((By.CSS_SELECTOR, 'a[class^="reviewitem_artistLink"]')))

    # Now get all of them
    reviews = driver.find_elements(By.CSS_SELECTOR, 'div[class*="reviewitem_container"]')
    
    for r in reviews:
        try:
            albumTitles.append(r.find_element(By.CSS_SELECTOR, 'h5[class^="reviewitem"]').text)
            reviewTitles.append(r.find_element(By.CSS_SELECTOR, 'h5[class="textColor"]').text)
            reviewTexts.append(r.find_element(By.CSS_SELECTOR, 'p[class="textColor"]').text)
            artists.append(r.find_element(By.CSS_SELECTOR, 'a[class*="reviewitem_artistLink"]').text)
        except NoSuchElementException:
            exceptedReviews.append(r.text)



    for i in range(0, len(albumTitles) - 1):
        artist = toUrlFormat(artists[i])
        albumTitle = toUrlFormat(albumTitles[i])
        reviewTitle = reviewTitles[i]
        reviewText = reviewTexts[i]
        fullReview = """{0}

{1}
""".format(reviewTitle, reviewText)
        print("https://dontpad.com/piervitireviews/"+artist+"/"+albumTitle+"\n")

        driver.uc_open_with_reconnect("https://dontpad.com/piervitireviews/"+artist+"/"+albumTitle, reconnect_time=6)

        # attempt to click the CAPTCHA checkbox if present
        driver.uc_gui_click_captcha()
        
        wait = WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.ID, "text")))

        # Locate the textarea (by ID, name, etc.)
        textarea = driver.find_element(By.ID, "text")

        # Trigger input/change events so frameworks detect the change
        driver.execute_script("""
            arguments[0].value = arguments[1];
            arguments[0].dispatchEvent(new Event('input', { bubbles: true }));
            arguments[0].dispatchEvent(new Event('change', { bubbles: true }));
        """, textarea, fullReview)

        time.sleep(5)

    for i in exceptedReviews:
        print(i + "\n\n")

finally:
    driver.quit()