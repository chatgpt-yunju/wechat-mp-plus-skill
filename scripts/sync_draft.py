"""
微信公众号草稿箱同步模块
"""
import requests
import json
import sys

from scripts.wechat_config import WeChatConfig


def add_draft(
    access_token: str,
    thumb_media_id: str,
    title: str,
    content: str,
    author: str = "",
    digest: str = "",
    content_source_url: str = "",
    need_open_comment: int = 0,
    only_fans_can_comment: int = 0,
) -> str:
    """
    新增草稿到公众号草稿箱

    Args:
        access_token: 微信接口调用凭证
        thumb_media_id: 封面图的 media_id
        title: 文章标题（不超过 64 字节 UTF-8）
        content: 文章 HTML 内容
        author: 作者名
        digest: 文章摘要（不超过 120 字节 UTF-8）
        content_source_url: 原文链接
        need_open_comment: 是否开启评论（0 否, 1 是）
        only_fans_can_comment: 是否仅粉丝可评论（0 否, 1 是）

    Returns:
        草稿的 media_id

    Raises:
        SystemExit: 创建失败时退出
    """
    # 验证并截断标题和摘要
    title = WeChatConfig.truncate_title(title)
    digest = WeChatConfig.truncate_digest(digest) if digest else ""

    url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={access_token}"

    print("正在新增草稿...")

    payload = {
        "articles": [
            {
                "title": title,
                "author": author,
                "digest": digest,
                "content": content,
                "content_source_url": content_source_url,
                "thumb_media_id": thumb_media_id,
                "need_open_comment": need_open_comment,
                "only_fans_can_comment": only_fans_can_comment,
            }
        ]
    }

    # 使用 ensure_ascii=False 确保 UTF-8 编码正确传输
    resp = requests.post(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        timeout=60,
    )

    data = resp.json()

    if "media_id" in data:
        draft_id = data["media_id"]
        print(f"草稿创建成功！草稿 media_id: {draft_id}")
        return draft_id

    errcode = data.get("errcode", "")
    errmsg = data.get("errmsg", "")
    print(f"草稿创建失败: errcode={errcode}, errmsg={errmsg}")

    # 提供错误码对应的解决方案
    error_solutions = {
        45003: "标题超长，请缩短至 64 字节以内（UTF-8 编码）",
        45004: "摘要超长，请缩短至 120 字节以内（UTF-8 编码）",
        40007: "媒体文件无效，请检查 thumb_media_id 是否正确",
        48001: "API 未授权，请检查公众号类型和权限",
        40164: "IP 不在白名单，请先配置 IP 白名单",
    }

    if errcode in error_solutions:
        print(f"  解决方案: {error_solutions[errcode]}")

    sys.exit(1)


def get_draft_list(access_token: str) -> list:
    """
    获取草稿列表

    Args:
        access_token: 微信接口调用凭证

    Returns:
        草稿列表
    """
    url = f"https://api.weixin.qq.com/cgi-bin/draft/batchget?access_token={access_token}"

    print("正在获取草稿列表...")

    payload = {"offset": 0, "count": 20, "no_content": 1}
    resp = requests.post(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        timeout=30,
    )

    data = resp.json()

    if data.get("errcode", 0) == 0:
        item_count = data.get("item_count", 0)
        print(f"共 {item_count} 篇草稿")
        return data.get("item", [])
    else:
        print(f"获取草稿列表失败: errcode={data.get('errcode')}, errmsg={data.get('errmsg')}")
        return []


def delete_draft(access_token: str, media_id: str) -> bool:
    """
    删除草稿

    Args:
        access_token: 微信接口调用凭证
        media_id: 草稿的 media_id

    Returns:
        True 表示删除成功
    """
    url = f"https://api.weixin.qq.com/cgi-bin/draft/delete?access_token={access_token}"

    payload = {"media_id": media_id}
    resp = requests.post(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        timeout=30,
    )

    data = resp.json()
    if data.get("errcode", 0) == 0:
        print(f"草稿 {media_id} 已删除")
        return True
    else:
        print(f"删除草稿失败: errcode={data.get('errcode')}, errmsg={data.get('errmsg')}")
        return False
