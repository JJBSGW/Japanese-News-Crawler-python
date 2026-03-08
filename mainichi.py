import time
import pandas as pd
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import WebDriverException

# --- 配置区域 ---
DRIVER_PATH = r"C:\Users\Lucky\Desktop\新建文件夹\PYCProject\edgedriver_win64\msedgedriver.exe"
SEARCH_KEYWORD = "%E6%95%99%E8%82%B2"
START_DATE_STR = "2020-01-01"
END_DATE_STR = "2020-08-26"
STEP_DAYS = 15


def get_date_ranges(start_str, end_str, step):
    start = datetime.strptime(start_str, "%Y-%m-%d")
    end = datetime.strptime(end_str, "%Y-%m-%d")
    ranges = []
    curr = start
    while curr < end:
        next_date = min(curr + timedelta(days=step), end)
        ranges.append((curr.strftime("%Y-%m-%d"), next_date.strftime("%Y-%m-%d")))
        curr = next_date + timedelta(days=1)
    return ranges


def scrape_range(driver, start_date, end_date):
    url = f"https://mainichi.jp/search?q={SEARCH_KEYWORD}&op=and&la=ja-JP&dst={start_date}&den={end_date}"

    # --- 增加重试机制 ---
    max_retries = 3
    for attempt in range(max_retries):
        try:
            driver.get(url)
            break
        except WebDriverException as e:
            if attempt < max_retries - 1:
                print(f"⚠️ 网络连接异常，正在尝试第 {attempt + 1} 次重试...")
                time.sleep(5)
                continue
            else:
                print(f"❌ 无法连接到页面: {start_date}，跳过此区间")
                return []

    local_results = []
    seen_titles = set()

    while True:
        try:
            # 增加等待时间到 20 秒，应对网络波动
            WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "ul.articlelist > li"))
            )

            items = driver.find_elements(By.CSS_SELECTOR, "ul.articlelist > li")
            for item in items:
                try:
                    title_elem = item.find_element(By.CSS_SELECTOR, "h3.articlelist-title")
                    title = title_elem.text.strip()
                    if title and title not in seen_titles:
                        date_str = item.find_element(By.CSS_SELECTOR, "span.articletag-date").text.strip()
                        local_results.append({"来源": "每日新闻", "标题": title, "日期": date_str})
                        seen_titles.add(title)
                except:
                    continue

            # 滚动并点击
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1)  # 滚动后的物理缓冲

            try:
                more_btn = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, ".link-more button"))
                )
                old_count = len(items)
                driver.execute_script("arguments[0].click();", more_btn)

                # 等待新内容
                WebDriverWait(driver, 15).until(
                    lambda d: len(d.find_elements(By.CSS_SELECTOR, "ul.articlelist > li")) > old_count
                )
            except:
                break
        except Exception as e:
            print(f"💡 该段数据处理完毕或网络超时")
            break

    return local_results


def main():
    opts = Options()
    # --- 关键：忽略 SSL 错误和各种证书报错 ---
    opts.add_argument("--ignore-certificate-errors")
    opts.add_argument("--ignore-ssl-errors")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--log-level=3")
    opts.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

    driver = webdriver.Edge(service=Service(DRIVER_PATH), options=opts)
    all_results = []

    date_ranges = get_date_ranges(START_DATE_STR, END_DATE_STR, STEP_DAYS)

    try:
        for s_date, e_date in date_ranges:
            print(f"📅 正在抓取: {s_date} 至 {e_date} ...")
            batch_data = scrape_range(driver, s_date, e_date)

            if batch_data:
                all_results.extend(batch_data)
                print(f"✨ 新增 {len(batch_data)} 条，累计 {len(all_results)} 条")
                # 实时保存，防止后续断开导致数据全丢
                pd.DataFrame(all_results).to_excel("每日新闻_教育_实时备份5.xlsx", index=False)

            time.sleep(2)  # 两个日期区间之间歇一下，防止被封IP

    finally:
        print("🚩 正在关闭浏览器并生成最终报告...")
        driver.quit()
        if all_results:
            final_df = pd.DataFrame(all_results)
            final_df.drop_duplicates(subset=['标题'], inplace=True)
            final_df.to_excel(f"每日新闻_教育_最终版5.xlsx", index=False)
            print(f"✅ 抓取完成，共 {len(final_df)} 条数据。")


if __name__ == "__main__":
    main()