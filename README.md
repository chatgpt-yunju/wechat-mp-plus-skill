# 微信公众号 Plus 版 Skill

> 自动检测本机公网 IP 并加入白名单，一键同步文章到草稿箱。

## 为什么需要这个工具

调用微信公众号 API（如 `draft/add`）时，微信要求请求来源 IP 必须在「IP 白名单」中。传统流程是：查公网 IP → 登录公众号后台 → 找到 IP 白名单 → 添加 IP → 等待生效，整个过程繁琐且容易出错。

本工具的核心增强功能是**自动完成 IP 白名单配置**：通过 Playwright 浏览器自动化，自动检测公网 IP、打开公众号后台、扫码登录后自动添加 IP 到白名单，之后无缝完成 access_token 获取、封面图上传和草稿同步。

## 项目结构

```
wechat-mp-plus-skill/
├── SKILL.md                      # Skill 定义文件
├── README.md                     # 项目文档
├── requirements.txt              # Python 依赖
├── .gitignore
├── scripts/
│   ├── __init__.py
│   ├── wechat_config.py          # 配置管理（标题/摘要长度校验）
│   ├── get_access_token.py       # 获取 access_token + 公网 IP 检测
│   ├── ip_whitelist.py           # IP 白名单自动配置（Playwright）
│   ├── upload_material.py        # 封面图/内嵌图片上传
│   ├── sync_draft.py             # 草稿箱增删查
│   └── wechat_plus.py            # 主入口（命令行工具）
├── templates/
│   └── article_template.html     # 公众号文章 HTML 模板
└── examples/
    └── example_article.html      # 示例文章
```

## 安装

```bash
git clone https://github.com/yunjunet/wechat-mp-plus-skill.git
cd wechat-mp-plus-skill
pip install -r requirements.txt
playwright install chromium
```

## 使用方法

### 完整发布流程（推荐）

```bash
python scripts/wechat_plus.py \
  --appid "你的AppID" \
  --appsecret "你的AppSecret" \
  --title "文章标题" \
  --author "作者名" \
  --content article.html \
  --cover cover.jpg \
  --digest "文章摘要"
```

工具会自动按顺序执行：
1. 检测公网 IP → 检查是否在白名单 → 不在则自动打开浏览器配置
2. 获取 access_token
3. 上传封面图到永久素材库
4. 将文章 HTML + 标题 + 封面图提交到草稿箱

### 仅配置 IP 白名单

```bash
python scripts/wechat_plus.py \
  --appid "你的AppID" \
  --appsecret "你的AppSecret" \
  --only-ip
```

浏览器会打开公众号登录页面，扫码登录后自动添加当前 IP 到白名单。

### 跳过 IP 检查（IP 已在白名单中时使用）

```bash
python scripts/wechat_plus.py \
  --appid "你的AppID" \
  --appsecret "你的AppSecret" \
  --title "标题" \
  --content article.html \
  --cover cover.jpg \
  --skip-ip-check
```

## 参数说明

| 参数 | 必填 | 默认值 | 说明 |
|------|------|--------|------|
| `--appid` | 是 | - | 微信公众号 AppID |
| `--appsecret` | 是 | - | 微信公众号 AppSecret |
| `--title` | 仅同步草稿时 | - | 文章标题（UTF-8 不超过 64 字节） |
| `--author` | 否 | 空 | 作者名 |
| `--content` | 仅同步草稿时 | - | 文章 HTML 文件路径 |
| `--cover` | 仅同步草稿时 | - | 封面图路径（JPG/PNG） |
| `--digest` | 否 | 自动提取 | 文章摘要（UTF-8 不超过 120 字节） |
| `--skip-ip-check` | 否 | False | 跳过 IP 白名单检查 |
| `--only-ip` | 否 | False | 仅配置 IP 白名单 |

## 模块说明

### wechat_config.py

配置管理模块，提供标题和摘要的 UTF-8 字节长度校验与自动截断，避免因超长导致 API 报错。

### get_access_token.py

通过 `client_credential` 方式获取 access_token，同时集成公网 IP 检测功能（支持多个 IP 查询服务容灾）。

### ip_whitelist.py

核心增强模块，使用 Playwright 浏览器自动化完成 IP 白名单配置：

1. 获取当前公网 IP
2. 打开微信公众平台登录页面
3. 等待扫码登录（120 秒超时）
4. 导航到「设置与开发」→「基本配置」
5. 查看 IP 白名单，判断当前 IP 是否已存在
6. 不存在则点击「修改」→ 添加 IP → 保存

### upload_material.py

封装了永久素材上传（封面图）和文章内嵌图片上传两个接口。

### sync_draft.py

封装了草稿的增、删、查三个操作，自动处理 UTF-8 编码和 JSON 序列化问题。

## 错误码参考

| 错误码 | 含义 | 解决方案 |
|--------|------|----------|
| 40164 | IP 不在白名单 | 运行 `--only-ip` 自动配置 |
| 45003 | 标题超长 | 缩短标题（UTF-8 不超过 64 字节） |
| 45004 | 摘要超长 | 缩短摘要（UTF-8 不超过 120 字节） |
| 40007 | 媒体文件无效 | 检查图片格式和大小 |
| 48001 | API 未授权 | 检查公众号类型和接口权限 |

## 注意事项

- 封面图建议尺寸 900x383（2.35:1）或 1:1 正方形
- access_token 有效期 2 小时，每次运行都会重新获取
- IP 白名单配置后可能需要 1-2 分钟生效
- Playwright 首次使用需安装浏览器：`playwright install chromium`
- 配置 IP 白名单需要公众号管理员微信扫码登录
- 草稿创建成功后可在公众平台 → 草稿箱 中预览和编辑

## 技术栈

- Python 3.8+
- requests - HTTP 请求
- Playwright - 浏览器自动化（IP 白名单配置）

## License

MIT
