"""
微信公众号 IP 白名单自动配置模块

通过浏览器自动化（Playwright/Selenium）自动完成以下流程：
1. 检测当前公网 IP
2. 打开微信公众平台登录页面
3. 等待用户扫码登录
4. 导航到「设置与开发」→「基本配置」
5. 查看 IP 白名单，检查当前 IP 是否已存在
6. 如果不存在，点击「修改」并添加当前 IP
7. 保存并关闭

依赖：pip install playwright && playwright install chromium
"""

import time
import sys

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
except ImportError:
    print("[警告] 未安装 playwright，IP 白名单自动配置不可用。")
    print("请运行: pip install playwright && playwright install chromium")
    PlaywrightSyncAPI = None
except Exception:
    # 兼容某些环境下 sync_playwright 导入异常
    sync_playwright = None

from scripts.get_access_token import get_public_ip


def auto_configure_ip_whitelist(headless: bool = False) -> bool:
    """
    自动配置 IP 白名单

    Args:
        headless: 是否无头模式运行（配置白名单需要扫码登录，建议 False）

    Returns:
        True 表示配置成功或 IP 已在白名单中
    """
    if sync_playwright is None:
        print("[错误] playwright 未安装，无法自动配置 IP 白名单。")
        print("请运行: pip install playwright && playwright install chromium")
        return False

    # 1. 获取当前公网 IP
    public_ip = get_public_ip()
    if not public_ip:
        print("[错误] 无法获取当前公网 IP。")
        return False

    print(f"当前公网 IP: {public_ip}")

    # 2. 启动浏览器
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page()

        # 3. 打开微信公众平台登录页面
        print("正在打开微信公众平台登录页面...")
        page.goto("https://mp.weixin.qq.com/", wait_until="networkidle")
        time.sleep(2)

        # 4. 等待用户扫码登录
        print("\n" + "=" * 50)
        print("请在浏览器中扫码登录微信公众平台")
        print("=" * 50 + "\n")

        # 等待 URL 变化（登录成功后会跳转到后台）
        try:
            page.wait_for_url("**/cgi-bin/home*", timeout=120000)
            print("登录成功！")
        except PlaywrightTimeout:
            print("[错误] 等待登录超时（2分钟），请重试。")
            browser.close()
            return False

        # 5. 从 URL 中提取 token
        current_url = page.url
        token = ""
        if "token=" in current_url:
            token = current_url.split("token=")[1].split("&")[0]

        if not token:
            print("[错误] 无法获取 token，登录可能失败。")
            browser.close()
            return False

        # 6. 导航到基本配置页面
        print("正在导航到基本配置页面...")
        dev_url = (
            f"https://mp.weixin.qq.com/advanced/advanced"
            f"?action=dev&t=advanced/dev&token={token}&lang=zh_CN"
        )
        page.goto(dev_url, wait_until="networkidle")
        time.sleep(2)

        # 7. 点击「查看」IP 白名单
        print("正在查看当前 IP 白名单...")
        try:
            view_link = page.locator("a:has-text('查看')").first
            view_link.click()
            time.sleep(2)
        except Exception:
            print("[错误] 无法找到 IP 白名单查看按钮。")
            browser.close()
            return False

        # 8. 读取当前白名单内容
        dialog_text = page.locator("body").inner_text()

        if public_ip in dialog_text:
            print(f"IP {public_ip} 已在白名单中，无需重复添加。")
            browser.close()
            return True

        print(f"IP {public_ip} 不在白名单中，正在添加...")

        # 9. 点击「修改」按钮
        try:
            modify_btn = page.locator("button:has-text('修改')").first
            modify_btn.click()
            time.sleep(1)
        except Exception:
            print("[错误] 无法找到修改按钮。")
            browser.close()
            return False

        # 10. 在文本框中添加 IP
        try:
            textarea = page.locator("textarea").first
            current_value = textarea.input_value()
            if current_value and not current_value.endswith("\n"):
                new_value = current_value + "\n" + public_ip
            else:
                new_value = current_value + public_ip
            textarea.fill(new_value)
            time.sleep(1)
        except Exception:
            print("[错误] 无法找到 IP 白名单输入框。")
            browser.close()
            return False

        # 11. 点击保存
        try:
            save_btn = page.locator("button:has-text('保存')").first
            save_btn.click()
            time.sleep(3)
        except Exception:
            print("[错误] 无法找到保存按钮。")
            browser.close()
            return False

        print(f"IP {public_ip} 已成功添加到白名单！")
        print("等待 1-2 分钟让配置生效...")

        browser.close()
        return True


def check_ip_in_whitelist(appid: str, app_secret: str) -> bool:
    """
    通过尝试获取 access_token 来检查 IP 是否在白名单中

    Args:
        appid: 微信公众号 AppID
        app_secret: 微信公众号 AppSecret

    Returns:
        True 表示 IP 已在白名单中
    """
    import requests

    url = (
        f"https://api.weixin.qq.com/cgi-bin/token"
        f"?grant_type=client_credential&appid={appid}&secret={app_secret}"
    )
    try:
        resp = requests.get(url, timeout=30)
        data = resp.json()
        if "access_token" in data:
            return True
        if data.get("errcode") == 40164:
            return False
        # 其他错误也返回 False
        return False
    except Exception:
        return False
