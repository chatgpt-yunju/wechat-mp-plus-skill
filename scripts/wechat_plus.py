"""
微信公众号 Plus 版 - 主入口脚本

完整工作流：
1. 检测 IP 是否在白名单 → 不在则自动配置
2. 获取 access_token
3. 上传封面图
4. 同步文章到草稿箱

用法：
  python wechat_plus.py --appid XXX --appsecret XXX --title "标题" --content article.html --cover cover.jpg
  python wechat_plus.py --appid XXX --appsecret XXX --only-ip
"""

import argparse
import sys
import os
import time

# 将 scripts 目录加入 path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from scripts.get_access_token import get_access_token, get_public_ip
from scripts.upload_material import upload_cover_image
from scripts.sync_draft import add_draft
from scripts.ip_whitelist import check_ip_in_whitelist, auto_configure_ip_whitelist
from scripts.wechat_config import WeChatConfig


def main():
    parser = argparse.ArgumentParser(
        description="微信公众号 Plus 版 - 自动 IP 白名单 + 草稿同步",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 完整发布流程（自动处理 IP 白名单）
  python wechat_plus.py --appid "wx123" --appsecret "secret" \\
    --title "文章标题" --content article.html --cover cover.jpg

  # 仅配置 IP 白名单
  python wechat_plus.py --appid "wx123" --appsecret "secret" --only-ip

  # 跳过 IP 检查直接同步草稿
  python wechat_plus.py --appid "wx123" --appsecret "secret" \\
    --title "标题" --content article.html --cover cover.jpg --skip-ip-check
        """,
    )

    parser.add_argument("--appid", required=True, help="微信公众号 AppID")
    parser.add_argument("--appsecret", required=True, help="微信公众号 AppSecret")
    parser.add_argument("--title", help="文章标题（不超过 64 字节 UTF-8）")
    parser.add_argument("--author", default="", help="作者名")
    parser.add_argument("--content", help="文章 HTML 文件路径")
    parser.add_argument("--cover", help="封面图文件路径")
    parser.add_argument("--digest", default="", help="文章摘要（不超过 120 字节 UTF-8）")
    parser.add_argument("--skip-ip-check", action="store_true", help="跳过 IP 白名单检查")
    parser.add_argument("--only-ip", action="store_true", help="仅配置 IP 白名单，不同步草稿")

    args = parser.parse_args()

    print("=" * 60)
    print("  微信公众号 Plus 版 - 自动化工具")
    print("=" * 60)
    print()

    # ─── 第一步：IP 白名单检查与配置 ───
    if not args.skip_ip_check:
        print("【步骤 1/4】检查 IP 白名单...")
        public_ip = get_public_ip()
        print(f"  当前公网 IP: {public_ip}")

        if check_ip_in_whitelist(args.appid, args.appsecret):
            print("  IP 已在白名单中，继续下一步。")
        else:
            print("  IP 不在白名单中，启动自动配置...")
            print()
            success = auto_configure_ip_whitelist(headless=False)
            if not success:
                print("\n[错误] IP 白名单自动配置失败。")
                print(f"  请手动将 IP {public_ip} 添加到公众号白名单。")
                sys.exit(1)

            # 等待白名单生效
            print("  等待白名单生效（10秒）...")
            time.sleep(10)

            # 再次验证
            if not check_ip_in_whitelist(args.appid, args.appsecret):
                print("  [警告] IP 白名单可能尚未生效，再等待 30 秒...")
                time.sleep(30)
                if not check_ip_in_whitelist(args.appid, args.appsecret):
                    print("  [错误] IP 白名单仍未生效，请稍后重试或手动检查。")
                    sys.exit(1)

            print("  IP 白名单配置成功！")
    else:
        print("【步骤 1/4】跳过 IP 白名单检查")
    print()

    # 如果仅配置 IP 白名单，到这里就结束
    if args.only_ip:
        print("IP 白名单配置完成，退出。")
        print("=" * 60)
        return

    # ─── 参数校验 ───
    if not args.title or not args.content or not args.cover:
        print("[错误] 同步草稿需要 --title, --content, --cover 参数")
        sys.exit(1)

    # ─── 第二步：获取 access_token ───
    print("【步骤 2/4】获取 access_token...")
    access_token = get_access_token(args.appid, args.appsecret)
    print()

    # ─── 第三步：上传封面图 ───
    print("【步骤 3/4】上传封面图...")
    thumb_media_id = upload_cover_image(access_token, args.cover)
    print()

    # ─── 第四步：同步草稿 ───
    print("【步骤 4/4】同步文章到草稿箱...")

    # 读取文章 HTML 内容
    with open(args.content, "r", encoding="utf-8") as f:
        content = f.read()

    # 自动生成摘要（如果未提供）
    digest = args.digest
    if not digest:
        # 从 HTML 中提取纯文本前 40 个字符作为摘要
        import re
        plain_text = re.sub(r"<[^>]+>", "", content)
        plain_text = plain_text.strip()[:40]
        digest = plain_text

    draft_id = add_draft(
        access_token=access_token,
        thumb_media_id=thumb_media_id,
        title=args.title,
        content=content,
        author=args.author,
        digest=digest,
    )
    print()

    # ─── 完成 ───
    print("=" * 60)
    print("  同步完成！")
    print(f"  标题: {args.title}")
    print(f"  作者: {args.author or '(未设置)'}")
    print(f"  草稿 ID: {draft_id}")
    print()
    print("  请登录微信公众平台 → 草稿箱 查看文章。")
    print("=" * 60)


if __name__ == "__main__":
    main()
