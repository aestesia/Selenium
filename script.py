from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import re
import time

# Initialize the Chrome WebDriver
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))

# Navigate to the desired webpage
driver.get("https://weathershopper.pythonanywhere.com/")

# HOME PAGE
temperature = driver.find_element(By.ID, "temperature")

# Get temperature
text = temperature.text
number = int(re.search(r'\d+', temperature.text).group())

# Shop for moisturizers if the weather is below 19 degrees. Shop for suncreens if the weather is above 34 degrees.
if(number < 19):
    moistBtn = driver.find_element(By.XPATH, "/html/body/div[1]/div[3]/div[1]/a/button")
    moistBtn.click()
elif(number > 34):
    sunScrBtn = driver.find_element(By.XPATH, "/html/body/div[1]/div[3]/div[2]/a/button")
    sunScrBtn.click()

# If Moisture:
# Add two moisturizers to your cart. First, select the least expensive mositurizer that contains Aloe. 
# For your second moisturizer, select the least expensive moisturizer that contains almond.
# If Sunscreen:
# Add two sunscreens to your cart. First, select the least expensive sunscreen that is SPF-50. 
# For your second sunscreen, select the least expensive sunscreen that is SPF-30.
price1 = []
price2 = []

# Get prices from catalouge
for x in range(2, 4):
    for y in range(1, 4):
        xpath = f"/html/body/div[1]/div[{x}]/div[{y}]"        
        try:
            element = driver.find_element(By.XPATH, xpath)
            texts = element.text
            price = re.findall(r"Price: \s*(?:Rs\.\s*)?(\d+)", texts)
            # Moisture: Aloe, Sunscreen: SPF-50
            if "aloe" in texts.lower() or "spf-50" in texts.lower():
                price1.append(price[0])
            # Moisture: Almond, Sunscreen: SPF-30
            if "almond" in texts.lower() or "spf-30" in texts.lower():
                price2.append(price[0])
        except Exception as e:
            print(f"Element not found at div[{x}]/div[{y}]: {e}")

# Get least expensive
price1.sort()
price2.sort()
least_exp_price = []
least_exp_price.append(price1[0])
least_exp_price.append(price2[0])
least_exp_prod_names = []

# Add to cart
for x in least_exp_price:    
    least_exp_xpath = f"//p[contains(text(), 'Price:') and contains(text(), '{x}')]/parent::div//button"
    product_name_xpath = f"//p[contains(text(), 'Price:') and contains(text(), '{x}')]/preceding-sibling::p[1]"
    product_name = driver.find_element(By.XPATH, product_name_xpath).text
    add_btn = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.XPATH, least_exp_xpath))
    )
    add_btn.click()
    least_exp_prod_names.append(product_name)
# print(least_exp_prod_names)
# print(least_exp_price)

# Go to Cart
cart_btn_xpath = "/html/body/nav/ul/button"
cart_btn = WebDriverWait(driver, 10).until(
    EC.element_to_be_clickable((By.XPATH, cart_btn_xpath))
)
cart_btn.click()

# Verify the shopping cart products & price
for x in range(0, len(least_exp_prod_names)):
    xpath = f"/html/body/div[1]/div[2]/table/tbody/tr[{x+1}]"
    data_row = driver.find_element(By.XPATH, xpath).text
    data_catalouge = least_exp_prod_names[x] + " " + least_exp_price[x]
    assert data_catalouge == data_row, f"Cart mismatch: {data_catalouge} vs {data_row}"
    # print(data_row)
    # print(least_exp_prod_names[x] + " " + least_exp_price[x])

# Verify Total Price
element = driver.find_element(By.ID, "total").text
total_price_cart = re.findall(r"Total: Rupees\s*(\d+)", element)
int_total_price_cart = int(total_price_cart[0])
int_least_exp_price = [int(x) for x in least_exp_price]
assert int_total_price_cart == sum(int_least_exp_price), f"Price mismatch: {int_total_price_cart} vs {int_least_exp_price}"

time.sleep(20)
# Quit the browser
driver.quit()