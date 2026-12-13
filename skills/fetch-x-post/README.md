# fetch-x-post

一个用于 **Gemini** 的自定义 Skill，无需登录或 JS 渲染即可直接读取 X（Twitter）公开帖子的全文、作者信息、发布时间、互动数据、媒体链接与引用帖。

## 解决了什么问题？

直接访问 `x.com` 链接时，常会遇到 HTTP 403、登录墙或 JS 渲染限制，导致无法抓取正文。本 Skill 通过公开的 FxTwitter API（`api.fxtwitter.com`）与官方 oEmbed 接口（`publish.x.com/oembed`）自动兜底，直接返回结构化 JSON。

## 安装方法

把本仓库链接发送给你的 Gemini，让它自动导入安装；或将 `SKILL.md` 与 `scripts/fetch_x_post.py` 打包上传至技能库即可。

## 使用示例

安装后，直接向 Gemini 发送包含 X 链接的消息即可：

- 「帮我读取这条帖子：`https://x.com/.../status/...`」
- 「总结一下这条推文在说什么，核实一下里面的内容是真的吗：`https://x.com/.../status/...`」
