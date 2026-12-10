import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# 设置 Chrome 选项使用现有浏览器
options = webdriver.ChromeOptions()
options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")

# 连接到现有浏览器
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

# 切换到抖音上传页面
driver.switch_to.window(driver.window_handles[-1])

# 等待页面加载
time.sleep(2)

# 查找文件输入元素
file_inputs = driver.find_elements(By.CSS_SELECTOR, 'input[type="file"]')
print(f"Found {len(file_inputs)} file inputs")

if file_inputs:
    # 发送文件路径
    file_path = r"G:\SD\ComfyUI\ComfyUI_windows_portable\ComfyUI\output\T8_Director\a4f0279d\82fb2611_00001_.mp4"
    file_inputs[0].send_keys(file_path)
    print("File uploaded successfully")
else:
    print("No file input found")

time.sleep(5)
# 不关闭浏览器，让用户继续操作
