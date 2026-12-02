"""Selenium으로 네이버 블로그·카페 검색 결과를 수집한다."""

from itertools import product
from time import monotonic, sleep
from urllib.parse import quote

import pandas as pd

QUARTERS = (("0101", "0331"), ("0401", "0630"), ("0701", "0930"), ("1001", "1231"))
PLATFORMS = (("blog", "Naver Blog"), ("cafe", "Naver Cafe"))
AD_MARKERS = ("소정의 원고료", "지원받아 작성", "협찬", "업체로부터", "유료광고", "체험단")
COLUMNS = ["Title", "Docs", "Quarter", "Platform", "Link"]


def scroll_results(driver, seconds):
    deadline = monotonic() + seconds
    while True:
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        sleep(1.2)
        if monotonic() > deadline:
            return


def read_cards(driver):
    from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
    from selenium.webdriver.common.by import By

    for card in driver.find_elements(By.CSS_SELECTOR, ".view_wrap"):
        try:
            title_element = card.find_element(By.CSS_SELECTOR, ".title_link")
            title = title_element.text
            summary = card.find_element(By.CSS_SELECTOR, ".dsc_link").text
            link = title_element.get_attribute("href")
        except (NoSuchElementException, StaleElementReferenceException):
            continue
        if title and summary and not any(word in title or word in summary for word in AD_MARKERS):
            yield title, summary, link


def collect_posts(keyword="해외여행", years=(2023, 2024, 2025), scroll_seconds=10):
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from webdriver_manager.chrome import ChromeDriverManager

    options = Options()
    options.add_argument("--headless")
    options.add_argument("window-size=1920x1080")
    options.add_argument("--disable-gpu")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    encoded = quote(keyword)
    rows = []
    try:
        for year, (quarter, (start, end)), (tab, platform) in product(
            years, enumerate(QUARTERS, 1), PLATFORMS
        ):
            url = (
                f"https://search.naver.com/search.naver?ssc=tab.{tab}.all"
                f"&sm=tab_opt&query={encoded}&nso=so:r,p:from{year}{start}to{year}{end}"
            )
            driver.get(url)
            sleep(2)
            scroll_results(driver, scroll_seconds)
            rows.extend(
                (title, summary, f"{year}_{quarter}Q", platform, link)
                for title, summary, link in read_cards(driver)
            )
    finally:
        driver.quit()

    if not rows:
        raise RuntimeError("수집된 게시물이 없습니다. 검색 결과 페이지 구조를 확인하세요.")
    return pd.DataFrame(rows, columns=COLUMNS).drop_duplicates(subset=["Title"]).reset_index(drop=True)
