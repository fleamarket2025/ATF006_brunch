from selenium.webdriver.common.by import By

def crawl_entries(driver):
    print("크롤링 시작!")
    entries = []
    rows = driver.find_elements(By.CSS_SELECTOR, 'table.brunch-table tbody tr')
    print(f"테이블에서 찾은 row 수: {len(rows)}")
    for i, row in enumerate(rows):
        cells = row.find_elements(By.TAG_NAME, 'td')
        if len(cells) < 9:
            continue
        try:
            author = cells[3].text.strip()
            user_id = cells[4].find_element(By.TAG_NAME, 'a').text.strip()
            status = cells[5].text.strip()
            category = cells[6].find_element(By.TAG_NAME, 'span').text.strip()
            comment = cells[8].find_element(By.CSS_SELECTOR, 'input.input-category.inner-comment').get_attribute("value").strip()
            entries.append((author, user_id, status, category, comment))
            print(f"추출됨: {author}, {user_id}, {status}, {category}, {comment}")
        except Exception as e:
            print(f"{i+1}번째 row 파싱 오류: {e}")
    print(f"크롤링 완료! 결과 개수: {len(entries)}")
    return entries
