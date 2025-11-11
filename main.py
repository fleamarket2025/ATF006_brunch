from Service.login import brunch_fresh_driver
from Service.crawl import crawl_entries
from Function.sheets import write_to_google_sheet
import time
import threading
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# 경로명도 ATF006 기준으로 맞춰주세요
fresh_profile_dir = r"C:\Users\flea.market_knworks\AppData\Local\Google\Chrome\User Data Selenium"
creds_file = r"C:\Users\flea.market_knworks\Downloads\jason key\my-project-90196-458606-2ca53b4405f2.json"
sheet_url = "https://docs.google.com/spreadsheets/d/1yO9tSBZq59E_xdxUnqPnWxShhS3W175C0d2hr0NojSA/edit#gid=1035611215"

def inject_crawler_popup(driver):
    js = """
    (function() {
      if (document.getElementById('custom_crawler_popup')) return;
      var popup = document.createElement('div');
      popup.id = 'custom_crawler_popup';
      popup.style.cssText = 'position:fixed;top:60px;right:60px;z-index:9999;padding:25px 20px;background:#fff;border:2px solid #1976d2;box-shadow:1px 2px 18px #2224;background:rgba(255,255,255,0.97);font-size:17px;border-radius:10px;text-align:center;';
      var question = document.createElement('div');
      question.id = 'crawler_question';
      question.style.marginBottom = '10px';
      question.textContent = '크롤링 하시겠습니까?';
      popup.appendChild(question);
      var yesBtn = document.createElement('button');
      yesBtn.id = 'yes_btn';
      yesBtn.style.marginRight = '10px';
      yesBtn.style.padding = '6px 18px';
      yesBtn.textContent = '예';
      popup.appendChild(yesBtn);
      var noBtn = document.createElement('button');
      noBtn.id = 'no_btn';
      noBtn.style.padding = '6px 18px';
      noBtn.textContent = '아니오';
      popup.appendChild(noBtn);
      var status = document.createElement('div');
      status.id = 'crawler_status';
      status.style.marginTop = '18px';
      status.style.minHeight = '20px';
      status.style.color = '#1976d2';
      status.style.fontWeight = 'bold';
      popup.appendChild(status);
      document.body.appendChild(popup);
      if (!window.__crawler_popup__) window.__crawler_popup__ = { asked: false, done: false };
      yesBtn.onclick = function() {
        status.textContent = '크롤링 진행 중';
        window.__crawler_popup__.asked = 'yes';
      };
      noBtn.onclick = function() {
        window.__crawler_popup__.asked = 'no';
      };
    })();
    """
    driver.execute_script(js)

def pop_status(driver):
    return driver.execute_script("return window.__crawler_popup__ ? window.__crawler_popup__.asked : false;")

def set_status(driver, msg):
    driver.execute_script(
        "document.getElementById('crawler_status').textContent = '{}'; window.__crawler_popup__.asked = false;".format(msg)
    )

def run_crawl_cycle(driver):
    inject_crawler_popup(driver)
    while True:
        val = pop_status(driver)
        if val in ['yes', 'no']:
            return val
        time.sleep(0.2)

def wait_and_inject_after_login(driver, target_url_substring, timeout=300):
    print("브런치 로그인 후 메인 화면이 열릴 때까지 자동 대기 중...")
    WebDriverWait(driver, timeout).until(
        EC.url_contains(target_url_substring)
    )
    inject_crawler_popup(driver)

def auto_popup_keeper(driver, poll_interval=0.7):
    last_url = None
    while True:
        try:
            current_url = driver.current_url
            if current_url != last_url:
                time.sleep(1.2)
                inject_crawler_popup(driver)
                last_url = current_url
        except Exception:
            pass
        time.sleep(poll_interval)

def main():
    driver = brunch_fresh_driver(fresh_profile_dir)
    driver.get("https://brunch-admin.onkakao.net/topCreatorUser/WAITING/list")
    inject_crawler_popup(driver)
    wait_and_inject_after_login(driver, "/topCreatorUser/WAITING/list")
    t = threading.Thread(target=auto_popup_keeper, args=(driver,))
    t.daemon = True
    t.start()
    while True:
        choice = run_crawl_cycle(driver)
        if choice == 'no':
            driver.quit()
            break
        elif choice == 'yes':
            set_status(driver, '크롤링 진행 중')
            result = crawl_entries(driver)
            print("크롤링 결과 구글 시트 전송 중...")
            write_to_google_sheet(creds_file, sheet_url, result)
            print("구글 시트 전송 완료!")
            set_status(driver, '크롤링 완료')
            time.sleep(1.5)
            driver.execute_script(
                "document.getElementById('crawler_question').textContent = '크롤링 하시겠습니까?'"
            )

if __name__ == "__main__":
    main()
