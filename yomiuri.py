import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def scrape_mainichi():
    # --- 配置区域 ---
    driver_path = r"C:\Users\Lucky\Desktop\新建文件夹\PYCProject\edgedriver_win64\msedgedriver.exe"
    # 修改日期范围：dst=2020-01-01, den=2026-12-31
    url = "https://mainichi.jp/search?q=%E6%95%99%E8%82%B2&op=and&la=ja-JP&dst=2024-01-01&den=2024-08-26"

    opts = Options()
    opts.add_argument("--log-level=3")
    # 如果数据量太大，建议开启无头模式提高速度
    # opts.add_argument("--headless")

    driver = webdriver.Edge(service=Service(driver_path), options=opts)
    results = []
    seen_titles = set()

    try:
        driver.get(url)
        batch_count = 0

        while True:  # 使用死循环，直到找不到“加载更多”按钮为止
            batch_count += 1
            print(f"每日新闻：正在处理第 {batch_count} 批次数据...")

            # 等待列表加载
            try:
                WebDriverWait(driver, 15).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "ul.articlelist > li"))
                )
            except:
                print("未发现文章列表，可能已加载完毕或网络超时。")
                break

            # 仅提取当前页面上所有的文章
            items = driver.find_elements(By.CSS_SELECTOR, "ul.articlelist > li")

            # 优化：为了防止重复处理旧数据，我们只看这一批次新出现的
            new_found = 0
            for item in items:
                try:
                    title_elem = item.find_element(By.CSS_SELECTOR, "h3.articlelist-title")
                    title = title_elem.text.strip()

                    if title and title not in seen_titles:
                        date = item.find_element(By.CSS_SELECTOR, "span.articletag-date").text.strip()
                        results.append({"来源": "每日新闻", "标题": title, "日期": date})
                        seen_titles.add(title)
                        new_found += 1
                except:
                    continue

            print(f"本批次新增 {new_found} 条，累计总数: {len(results)}")

            # 查找并点击“加载更多”按钮
            try:
                # 滚动到底部以确保按钮可见
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1)

                more_btn = driver.find_element(By.CSS_SELECTOR, ".link-more button")
                if more_btn.is_displayed():
                    driver.execute_script("arguments[0].click();", more_btn)
                    # 关键：等待新内容加载。这里用一个小技巧，等待列表条数增加
                    time.sleep(3)
                else:
                    break
            except:
                print("每日新闻：找不到‘加载更多’按钮，判定为已加载全部内容。")
                break

    except Exception as e:
        print(f"发生错误: {e}")
    finally:
        driver.quit()
        if results:
            df = pd.DataFrame(results)
            file_name = "每日新闻_教育_2024-2024(8.26.xlsx"
            df.to_excel(file_name, index=False)
            print(f"✅ 抓取完成！数据已保存至: {file_name}")
            print(f"📊 总计抓取数量: {len(results)}")


if __name__ == "__main__":
    scrape_mainichi()