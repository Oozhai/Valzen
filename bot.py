import re
import time
import random
import string
import threading
from faker import Faker
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

fake = Faker()

REFERRAL_LINK = "https://zentrawallet.xyz/auth/sign-up?ref=ZENTRA_10eb88cf"
EMAIL_PROVIDERS = ["gmail.com", "yahoo.com", "hotmail.com", "outlook.com"]

account_count = 0
count_lock = threading.Lock()


def random_email():
    first = fake.first_name().lower()
    last = fake.last_name().lower()
    number = random.randint(1, 99)
    separators = [".", "_", ""]
    sep = random.choice(separators)
    provider = random.choice(EMAIL_PROVIDERS)
    patterns = [
        f"{first}{sep}{last}{number}@{provider}",
        f"{first}{sep}{last}@{provider}",
        f"{first}{number}@{provider}",
        f"{first[0]}{sep}{last}{number}@{provider}",
        f"{last}{sep}{first[0]}{number}@{provider}",
    ]
    return random.choice(patterns)


def random_nickname():
    first = fake.first_name()
    last = fake.last_name()
    number = random.randint(1, 999)
    patterns = [
        f"{first}{last}",
        f"{first}{last}{number}",
        f"{first}_{last}",
        f"{first}{number}",
        f"{first[0]}{last}{number}",
    ]
    return random.choice(patterns)


def random_password():
    words = [fake.word().capitalize() for _ in range(2)]
    number = random.randint(10, 999)
    symbols = ["!", "@", "#", "$", "&"]
    return f"{words[0]}{words[1]}{number}{random.choice(symbols)}"


def create_driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1280,800")
    options.add_argument("--log-level=3")
    options.binary_location = "/usr/bin/chromium"
    service = Service("/usr/bin/chromedriver")
    return webdriver.Chrome(service=service, options=options)


def create_account(thread_id):
    global account_count
    driver = None
    try:
        driver = create_driver()
        wait = WebDriverWait(driver, 15)

        driver.get(REFERRAL_LINK)

        nickname = random_nickname()
        email = random_email()
        password = random_password()

        wait.until(EC.presence_of_element_located((By.ID, "nickname"))).send_keys(nickname)
        driver.find_element(By.ID, "email").send_keys(email)
        driver.find_element(By.ID, "password").send_keys(password)
        driver.find_element(By.ID, "confirmPassword").send_keys(password)

        captcha_label = driver.find_element(By.CSS_SELECTOR, "label[for='captchaAnswer'] span.truncate")
        captcha_text = captcha_label.text
        nums = re.findall(r'\d+', captcha_text)
        op_match = re.search(r'[+\-*/]', captcha_text)

        if nums and op_match:
            a, b = int(nums[0]), int(nums[1])
            op = op_match.group()
            answers = {'+': a + b, '-': a - b, '*': a * b, '/': a // b}
            answer = answers.get(op, 0)
            driver.find_element(By.ID, "captchaAnswer").send_keys(str(answer))

        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        time.sleep(2)

        with count_lock:
            account_count += 1
            print(f"[Thread {thread_id}] SUCCESS - Account created | {email} | Total: {account_count}")

    except Exception as e:
        print(f"[Thread {thread_id}] FAILED: {e}")
    finally:
        if driver:
            driver.quit()


def run_batch(batch_num, size):
    print(f"\n[*] Batch {batch_num} starting - {size} threads")
    threads = []
    for i in range(size):
        t = threading.Thread(target=create_account, args=(f"{batch_num}-{i+1}",))
        threads.append(t)
        t.start()
        time.sleep(random.uniform(0.5, 1.5))

    for t in threads:
        t.join()
    print(f"[+] Batch {batch_num} complete")


def main():
    batch_num = 1
    print("=" * 50)
    print("  Zentra Wallet Bot - Starting")
    print("=" * 50)

    while True:
        batch_size = random.randint(2, 5)
        run_batch(batch_num, batch_size)
        batch_num += 1

        delay = random.uniform(3, 10)
        print(f"[*] Next batch in {delay:.1f}s...")
        time.sleep(delay)


if __name__ == "__main__":
    main()
