---
name: "wechat-mp-plus"
description: "微信公众号 Plus 版技能：自动检测本机公网 IP 并加入白名单，一键同步文章到草稿箱。当用户提到公众号、草稿箱、微信文章发布、IP白名单配置时调用。"
---

# 微信公众号 Plus 版技能

本技能封装了微信公众号文章发布的完整工作流，核心增强功能是**自动检测本机公网 IP 并配置到公众号 IP 白名单**，解决了手动查 IP、登录后台、添加白名单的繁琐流程。

## 能力概览

| 功能 | 说明 |
|------|------|
| 自动 IP 白名单 | 检测公网 IP → 浏览器自动化登录公众号 → 自动添加 IP 到白名单 |
| 获取 access_token | 通过 AppID + AppSecret 获取接口调用凭证 |
| 上传封面图 | 将本地图片上传到永久素材库，获取 thumb_media_id |
| 同步草稿 | 将 HTML 文章内容、标题、作者、封面图一起提交到草稿箱 |

## 使用前提

1. 已安装 Python 3.8+ 和 pip
2. 已安装依赖：`pip install -r requirements.txt`
3. 拥有微信公众号的 AppID 和 AppSecret
4. 微信公众号管理员的微信（用于扫码登录配置 IP 白名单）

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 一键发布（自动处理 IP 白名单 + 同步草稿）
python scripts/wechat_plus.py \
  --appid "你的AppID" \
  --appsecret "你的AppSecret" \
  --title "文章标题" \
  --author "作者名" \
  --content "article.html" \
  --cover "cover.jpg"
```

## 工作流详解

### 第一步：自动配置 IP 白名单

脚本会自动检测当前机器的公网 IP，然后通过浏览器自动化完成以下操作：

1. 打开微信公众平台登录页面
2. 等待用户扫码登录
3. 导航到「设置与开发」→「基本配置」
4. 查看 IP 白名单，检查当前 IP 是否已存在
5. 如果不存在，点击「修改」并添加当前 IP
6. 保存并关闭

如果 IP 已在白名单中，则跳过此步骤。

### 第二步：获取 access_token

```python
from scripts.get_access_token import get_access_token

token = get_access_token(appid, app_secret)
```

### 第三步：上传封面图

```python
from scripts.upload_material import upload_cover_image

thumb_media_id = upload_cover_image(access_token, "cover.jpg")
```

### 第四步：同步草稿

```python
from scripts.sync_draft import add_draft

draft_id = add_draft(
    access_token=token,
    thumb_media_id=thumb_media_id,
    title="文章标题",
    author="作者",
    digest="摘要",
    content=html_content
)
```

## 参数说明

| 参数 | 必填 | 说明 |
|------|------|------|
| `--appid` | 是 | 微信公众号 AppID |
| `--appsecret` | 是 | 微信公众号 AppSecret |
| `--title` | 是 | 文章标题（不超过 64 字节） |
| `--author` | 否 | 作者名，默认为空 |
| `--content` | 是 | 文章 HTML 文件路径 |
| `--cover` | 是 | 封面图文件路径（JPG/PNG） |
| `--digest` | 否 | 文章摘要（不超过 120 字节） |
| `--skip-ip-check` | 否 | 跳过 IP 白名单检查 |
| `--only-ip` | 否 | 仅配置 IP 白名单，不同步草稿 |

## 注意事项

- 微信公众号标题限制 64 字节（UTF-8 编码）
- 摘要(digest)限制 120 字节
- 封面图建议尺寸 900x383 或 1:1
- access_token 有效期 2 小时，脚本每次运行都会重新获取
- IP 白名单配置后可能需要 1-2 分钟生效
- 草稿创建成功后，可在微信公众平台 → 草稿箱 中查看和编辑

## 错误码参考

| 错误码 | 含义 | 解决方案 |
|--------|------|----------|
| 40164 | IP 不在白名单 | 运行 IP 白名单自动配置 |
| 45003 | 标题超长 | 缩短标题至 64 字节以内 |
| 45004 | 摘要超长 | 缩短摘要至 120 字节以内 |
| 40007 | 媒体文件无效 | 检查图片格式和大小 |
| 48001 | API 未授权 | 检查公众号类型和权限 |
