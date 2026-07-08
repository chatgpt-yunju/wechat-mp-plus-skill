"""
获取微信公众号 access_token
"""
import requests
import sys


def get_public_ip() -> str:
    """获取当前机器的公网 IP"""
    services = [
        "https://api.ipify.org?format=json",
        "https://ipinfo.io/json",
        "https://ifconfig.me",
    ]
    for url in services:
        try:
            if "ipify" in url or "ipinfo" in url:
                resp = requests.get(url, timeout=10)
                return resp.json()["ip"]
            else:
                resp = requests.get(url, timeout=10)
                return resp.text.strip()
        except Exception:
            continue
    return ""


def get_access_token(appid: str, app_secret: str) -> str:
    """
    通过 AppID + AppSecret 获取 access_token

    Args:
        appid: 微信公众号 AppID
        app_secret: 微信公众号 AppSecret

    Returns:
        access_token 字符串

    Raises:
        SystemExit: 获取失败时退出
    """
    url = (
        f"https://api.weixin.qq.com/cgi-bin/token"
        f"?grant_type=client_credential&appid={appid}&secret={app_secret}"
    )

    print("正在获取 access_token...")
    resp = requests.get(url, timeout=30)
    data = resp.json()

    if "access_token" in data:
        print("access_token 获取成功")
        return data["access_token"]

    errcode = data.get("errcode", "")
    errmsg = data.get("errmsg", "")
    print(f"获取 access_token 失败: errcode={errcode}, errmsg={errmsg}")

    if errcode == 40164:
        # IP 不在白名单
        public_ip = get_public_ip()
        print(f"\n[错误 40164] 当前公网 IP {public_ip} 不在白名单中。")
        print("请运行 IP 白名单自动配置：")
        print(f"  python scripts/wechat_plus.py --appid {appid} --appsecret *** --only-ip")
        print(f"或手动添加 IP {public_ip} 到公众号 IP 白名单。")

    sys.exit(1)
