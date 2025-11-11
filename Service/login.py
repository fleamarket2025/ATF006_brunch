from selenium import webdriver

def brunch_fresh_driver(fresh_profile_dir):
    options = webdriver.ChromeOptions()
    options.add_argument(f"--user-data-dir={fresh_profile_dir}")
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--remote-debugging-port=9222')
    driver = webdriver.Chrome(options=options)
    return driver
