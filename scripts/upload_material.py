"""
微信公众号素材上传模块
"""
import requests
import sys


def upload_cover_image(access_token: str, image_path: str) -> str:
    """
    上传封面图到永久素材库

    Args:
        access_token: 微信接口调用凭证
        image_path: 本地图片文件路径

    Returns:
        thumb_media_id（用于后续草稿创建）

    Raises:
        SystemExit: 上传失败时退出
    """
    url = (
        f"https://api.weixin.qq.com/cgi-bin/material/add_material"
        f"?access_token={access_token}&type=image"
    )

    print(f"正在上传封面图: {image_path}...")

    with open(image_path, "rb") as f:
        files = {"media": (image_path.split("/")[-1].split("\\")[-1], f, "image/jpeg")}
        resp = requests.post(url, files=files, timeout=60)

    data = resp.json()

    if "media_id" in data:
        media_id = data["media_id"]
        print(f"封面图上传成功，thumb_media_id: {media_id}")
        return media_id

    errcode = data.get("errcode", "")
    errmsg = data.get("errmsg", "")
    print(f"封面图上传失败: errcode={errcode}, errmsg={errmsg}")
    sys.exit(1)


def upload_content_image(access_token: str, image_path: str) -> str:
    """
    上传文章内嵌图片到微信图片素材库（返回 URL 用于在文章中引用）

    Args:
        access_token: 微信接口调用凭证
        image_path: 本地图片文件路径

    Returns:
        图片在微信服务器上的 URL

    Raises:
        SystemExit: 上传失败时退出
    """
    url = f"https://api.weixin.qq.com/cgi-bin/media/uploadimg?access_token={access_token}"

    print(f"正在上传文章内嵌图片: {image_path}...")

    with open(image_path, "rb") as f:
        files = {"media": (image_path.split("/")[-1].split("\\")[-1], f, "image/jpeg")}
        resp = requests.post(url, files=files, timeout=60)

    data = resp.json()

    if "url" in data:
        img_url = data["url"]
        print(f"文章内嵌图片上传成功: {img_url}")
        return img_url

    errcode = data.get("errcode", "")
    errmsg = data.get("errmsg", "")
    print(f"文章内嵌图片上传失败: errcode={errcode}, errmsg={errmsg}")
    sys.exit(1)
