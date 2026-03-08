from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time


def scrape_asahi_edge(keyword):
    edge_options = Options()

    # 【关键修改】：这里填入你刚才解压的 msedgedriver.exe 的绝对路径
    driver_path = r"C:\Users\Lucky\Desktop\新建文件夹\PYCProject\edgedriver_win64\msedgedriver.exe"

    service = Service(executable_path=driver_path)
    driver = webdriver.Edge(service=service, options=edge_options)

    url = f"https://sitesearch.asahi.com/sitesearch/?Keywords={keyword}"

    try:
        print(f"🚀 正在通过本地驱动启动 Edge...")
        driver.get(url)

        # 等待内容加载
        wait = WebDriverWait(driver, 20)
        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "SearchResultList")))
        time.sleep(2)

        articles = driver.find_elements(By.CSS_SELECTOR, ".SearchResultList li")
        print(f"✅ 成功找到 {len(articles)} 条新闻：\n" + "=" * 50)

        for article in articles:
            try:
                title = article.find_element(By.CSS_SELECTOR, ".SearchResultTitle").text.strip()
                date = article.find_element(By.CSS_SELECTOR, ".Date").text.strip()
                if title:
                    print(f"📅 {date} | 📰 {title}")
            except:
                continue

    except Exception as e:
        print(f"❌ 运行错误: {e}")
    finally:
        driver.quit()


if __name__ == "__main__":
    scrape_asahi_edge("日本")