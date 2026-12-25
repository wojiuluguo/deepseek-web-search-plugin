# dsh-web-search-plugin

**[English](README.md)** | 中文

DSH（DeepSeek Harness）生态里的第三方 Agent 技能与 Python 工具包：让模型能搜索、会搜索、并且"该搜就搜"，还能自动下载网页里的视频/音频/图片/文件，多模态模型还能"看页面+操作页面"。同一套技能接口也兼容 OpenClaw 风格的技能宿主；这是独立社区项目，不是 DSH 官方内置插件。

> 当前版本 **v1.25.6**（2026-12-25）· 作者：user（抖音号: 94636651553）· [完整更新记录](CHANGELOG.zh-CN.md)

<p align="center"><img src="assets/mascot.png" alt="dsh-web-search-plugin 吉祥物" width="220"></p>

## 功能总览

| 能力 | 脚本 | 说明 |
|---|---|---|
| 浏览器模拟搜索（推荐） | `search_browser.py` | Playwright 驱动真实 Chromium，防反爬 |
| 轻量搜索兜底 | `search.py` | 纯标准库零依赖，浏览器版失效时用 |
| 智能搜索 | `smart_search.py` | 自动识别学术/技术/财经/新闻意图，自动分配引擎，失败自动换 |
| 多引擎交叉验证 | `cross_search.py` | 3 引擎同搜比对去重；`--mega` 全引擎并行迭代收敛 |
| 搜索+自动缓存 | `search_and_cache.py` | 搜完自动检测结果页媒体并缓存 |
| 本地独立搜索引擎 | `own_search.py` | 自建 SQLite 索引，外部搜索只做种子发现 |
| 保存型浏览器 | `auto_save_browser.py` | 打开网页自动保存视频/音频/图片/文件/正文 |
| 视觉模式（多模态） | `auto_save_browser.py` | 截图+屏幕信息喂给视觉模型；鼠标键盘控制会话（适配 deepseek-v4-flash-vision-exp） |
| 抓包产物校验 | `verify_capture.py` | ffmpeg 真解码验时长、检测虚标、分段合并验证 |

默认搜索引擎：必应、搜狗、360、百度（国内优先）；DuckDuckGo 仅外网/手动指定时使用；可选 Tavily、Brave Search、SearXNG（设环境变量自动启用）。

## 网络环境说明

**本工具全部在中国大陆网络环境下开发与测试**，我们没有测试过中国大陆以外的网络环境。

- 如果你在海外网络或其他网络环境下使用，可能出现引擎超时、结果异常等失灵状况，请谅解；
- 海外环境下建议优先尝试 `--engines ddg,brave` 等外网引擎组合；
- 后续版本可能会增加对中国大陆以外网络的适配，敬请期待。

## 安装

仓库为纯文本代码 + 一张吉祥物图（约 240KB），无其他大件；Chromium 等真正的大依赖由安装脚本从官方源安装。

```bash
git clone https://github.com/wojiuluguo/dsh-web-search-plugin.git
cd dsh-web-search-plugin
python install_dependencies.py     # Windows 可直接双击 install_deps.bat
```

**兼容 OpenClaw 的旧技能标识一键部署**（使用兼容技能标识 `deepseek-web-search`）：

```bash
git clone --depth 1 https://github.com/wojiuluguo/dsh-web-search-plugin.git ~/.openclaw/workspace/skills/deepseek-web-search && cd ~/.openclaw/workspace/skills/deepseek-web-search && python install_dependencies.py
```

`--depth 1` 只拉最新提交，克隆更快。装完 `openclaw skills list` 应能看到兼容技能标识 `deepseek-web-search`，AI 入口读 [SKILL.md](SKILL.md)。使用 DSH 时请注意：装好 Python 工具包并不等于安装了 DSH 插件包；请按上面的标准方式获取工具包，并按你的 DSH profile 的插件安装流程安装包装层。

> 国内 GitHub 慢时可换加速镜像：`git clone --depth 1 https://ghproxy.net/https://github.com/wojiuluguo/dsh-web-search-plugin.git`

## 快速用法

```bash
# 搜索（浏览器版，防反爬）
python scripts/search_browser.py --query "今天A股行情" --max-results 6 --json

# 搜索（轻量版，零依赖兜底）
python scripts/search.py --query "DeepSeek 最新消息" --json

# 省 Token 精简输出（标题+URL+120字摘要）
python scripts/search_browser.py --query "anything" --brief --json

# 智能搜索（自动选引擎）
python scripts/smart_search.py --query "transformer 论文" --json

# 交叉验证（3 引擎） / 超大搜索（全引擎并行）
python scripts/cross_search.py --query "DeepSeek Harness" --json
python scripts/cross_search.py --query "DeepSeek Harness" --mega --copies 3 --rounds 2 --json

# 打开网页自动保存视频（抖音/B站等）
python scripts/auto_save_browser.py --url "https://v.douyin.com/xxxx" --json

# 登录墙站点（抖音/B站）：带登录 cookie 才放行视频流
python scripts/auto_save_browser.py --url "https://v.douyin.com/xxxx" --cookies "D:/cookies.txt" --json
python scripts/auto_save_browser.py --url "https://v.douyin.com/xxxx" --cookies-from-browser chrome --json

# 搜索后自动打开第一个视频结果并保存
python scripts/auto_save_browser.py --query "抖音 猫 视频" --auto --json

# 只要图片 / 只要音频
python scripts/auto_save_browser.py --query "风景图" --auto --media-type image
python scripts/auto_save_browser.py --url "..." --method harvest --media-type audio

# 下载文件（压缩包/文档/安装包；文件夹页自动批量，--zip 打包合一）
python scripts/auto_save_browser.py --url "文件直链或页面" --json
python scripts/auto_save_browser.py --url "https://.../downloads" --zip

# yt-dlp 进阶（v1.23.0）：合集整单 / 转音频 / 清晰度封顶 / 全局代理
python scripts/auto_save_browser.py --url "B站合集链接" --playlist --playlist-max 5 --json
python scripts/auto_save_browser.py --url "https://..." --method ytdlp --extract-audio --audio-format mp3 --json
python scripts/auto_save_browser.py --url "https://..." --method ytdlp --quality 720p --json
python scripts/auto_save_browser.py --url "https://..." --proxy "http://127.0.0.1:7890" --json

# 抓文章正文/小说章节（自动逐章合并 txt）
python scripts/auto_save_browser.py --url "文章或目录页" --media-type text

# 本地搜索引擎：抓取 → 索引 → 搜索
python scripts/own_search.py crawl --url "https://example.com"
python scripts/own_search.py seed --query "DeepSeek Harness" --max-results 5
python scripts/own_search.py search --query "DeepSeek Harness" --json

# 校验抓包产物（真解码时长 + 虚标检测）
python scripts/verify_capture.py --dir "downloads/cache/xxx"

# 视觉模式（多模态模型专用）：一次性看页面
python scripts/auto_save_browser.py --url "..." --method text --screenshot --model deepseek-v4-flash-vision-exp --json

# 视觉模式：像人一样看着屏幕操作页面（stdin 逐行 JSON 指令，stdout 收截图+状态）
python scripts/auto_save_browser.py --url "..." --method vision --model deepseek-v4-flash-vision-exp --json
```

## 视觉模式（多模态模型适配，v1.12.0）

适配官方 `deepseek-v4-flash-vision-exp` 多模态模型（发布于 2026-08-21）：给模型一双"眼睛"和一双"手"。

| 能力 | 用法 | 说明 |
|---|---|---|
| 页面截图 | 任意命令加 `--screenshot` | 打开页面→懒加载滚动→整页截图(PNG)+屏幕信息；超长页自动分段（官方单图最长边 8192px） |
| 视觉会话 | `--method vision` | stdin 逐行发 JSON 指令（click/right_click/dblclick/move/scroll/type/press/focus/**upload/dialog**/elements/tabs/switch_tab/goto/back/forward/reload/wait/screenshot/eval/viewport/shot_policy/quit），stdout 每步返回截图+屏幕状态；v1.23.0 起支持**文件上传、对话框接受策略、iframe 内元素** |
| 屏幕信息 | 每步自动输出 | 视口尺寸、整页尺寸、DPR、鼠标坐标、滚动位置——模型据此算点击坐标 |
| 模型检测 | `--model <模型名>` | 名称含 vision = 多模态，输出 `vision_capable` + `api_hint`（官方 API 参数，照抄拼请求） |
| 成本防护 | `--max-screenshots`（默认 30）/ `--shot-detail low` | 每张截图 ≤384 token（官方封顶），超限自动停截图；low=512×512 省钱模式 |

**官方参数依据**（api-docs.deepseek.com/guides/vision）：图片按尺寸换算 token，单张封顶 384；格式 JPEG/PNG/GIF/WebP（按实际内容判断）；base64 内联（48MiB 请求体）/ 外部 URL / Files API 三种传入；图片只能放 user 消息。

## 下载可靠性设计（auto_save_browser.py）

`chain` 模式按序自动降级，哪个成功用哪个（v1.13.0 扩容：5 路 → 6 路 + cookie 复试）：

```text
direct → ytdlp → browser → cache → harvest → text   （带了 cookie 且全链失败时追加 ytdlp+cookies 复试）
```

| 场景 | 机制 |
|---|---|
| 媒体页面 | 真实 Chromium 播放 + 网络嗅探 + 206 分段合并 + blob/MSE 抓取 + DOM/JSON 收割 |
| SPA 懒加载图集（小黑盒等） | 迭代滚动收割：逐段滚→等新图挂载→收割本轮→循环到无新增（≤30 轮、200 张封顶）；跨域 CDN 图被 CORS 拦时自动降级脚本直连 |
| 登录墙（抖音/B站） | `--cookies <文件>`（Netscape cookies.txt，"Get cookies.txt" 扩展导出）或 `--cookies-from-browser chrome/edge/firefox`（直接读本机浏览器登录态）——yt-dlp、浏览器、cache、harvest 全路线生效 |
| 抖音图文帖（`/note/`） | 自动转 harvest 收割图集原图（yt-dlp 不支持 note URL），输出 `note_auto_rerouted: true` |
| 文件页 | 直链流式下载（8MB 分块）；文件夹页自动收集 ≤50 个文件链接批量下；文件名取 Content-Disposition 还原中文名；v1.23.0 起 **.part 断点续传**（中断后续传、成品幂等复用、完整才转正） |
| 代理 / 台账（v1.23.0） | `--proxy` 全链穿透（Chromium/urllib 直连/yt-dlp/短链解析）；`.manifest.jsonl` 下载台账逐行记录 url→文件（跨运行可追溯） |
| 点击下载跳 APP | `--click-download` 五级降级链：按钮直链/scheme 解码 → 点击+网络嗅探（含新标签页）→ 原生下载事件 → 手机 UA 伪装 → 页面上下文 fetch |
| APP 引流陷阱 | 全部"下载链接"都是应用商店时输出 `app_only: true`，如实报告不硬造 |
| 跳转壳页 | HTTP 3xx + JS 参数跳转双重解壳，主动穿透（≤3 跳） |
| JS 渲染页 | 自适应等待：正文 ≥50 字符或媒体元素 ≥3 个才收割，10s 超时 |
| 坏文件防漏 | 合并后 ffmpeg 真解码验证时长，失败/<3s 丢弃；虚标 >30% 标记 |
| 可疑站点 | `--safe`：进程沙箱 + 拦挖矿/可执行文件/弹窗 + 落盘白名单 + 2GB 上限 |

## 搜索质量设计

- **三级去重**：URL 规范化 → 标题相似度（≥0.82）→ 内容指纹（前 200 字符 ≥0.78）
- **广告过滤四级**：`--ad-filter none/low/medium/high`（默认 medium），含子域名识别和跳转/付费标记检测
- **金融意图**：命中 12 个财经关键词自动切专业金融引擎组（东方财富/集思录/财新），避开竞价广告
- **平台优先**：query 含平台词（如"抖音"）时优先域名匹配结果
- **错误自愈**：某轮搜索失败/404/无结果自动换分类或引擎重搜

## 可选 API 配置

```powershell
$env:TAVILY_API_KEY = "tvly-..."
$env:BRAVE_API_KEY = "BSA..."
$env:SEARXNG_BASE_URL = "http://127.0.0.1:8080"
```

设置后自动优先调用对应 API，再回退免 Key 引擎。Key 只存环境变量，不要写进任何文件。

## 目录结构

```text
dsh-web-search-plugin/
├── SKILL.md                 # Agent 技能清单（模型读取；frontmatter 保留兼容标识）
├── README.md                # 英文说明（默认）
├── README.zh-CN.md          # 中文说明（本文件）
├── CHANGELOG.md             # 完整更新记录（英文版）
├── CHANGELOG.zh-CN.md       # 完整更新记录（中文版）
├── install_dependencies.py  # 一键自动安装依赖
├── install_deps.bat         # Windows 双击安装
├── package.json             # 技能元数据
├── requirements.txt         # 依赖清单
├── downloads/cache/         # 保存型浏览器默认缓存目录
├── index/own_search.db      # 本地搜索引擎索引（自动生成）
└── scripts/
    ├── search.py            # 轻量零依赖搜索（兜底）
    ├── search_browser.py    # Playwright 浏览器搜索（推荐）
    ├── smart_search.py      # 智能搜索：意图识别+自动换引擎
    ├── cross_search.py      # 交叉验证 / --mega 超大搜索
    ├── search_and_cache.py  # 搜索+自动缓存媒体
    ├── own_search.py        # 本地独立搜索引擎
    ├── auto_save_browser.py # 保存型浏览器（下载核心，唯一入口，v1.22.0 瘦身至 824 行）
    ├── auto_save/           # 下载核心模块包（v1.21.1~v1.22.0 分批拆出）
    │   ├── constants.py     #   常量：扩展名/域名表/垃圾过滤/安全模式名单/UA 池
    │   ├── ffmpeg.py        #   ffmpeg/ffprobe 探测与解码验证
    │   ├── cookies.py       #   登录态：cookies 解析/浏览器提取/登录兜底
    │   ├── urlrules.py      #   URL/媒体/安全判定纯函数
    │   ├── browser_base.py  #   浏览器基建：启动参数/伪装/安全模式
    │   ├── humanize.py      #   拟人输入：贝塞尔轨迹/微偏移按压/正态键间隔
    │   ├── realheadless.py  #   无头拟真：静态指纹补丁+真 Chrome 探测
    │   ├── shots.py         #   截图/屏幕信息
    │   ├── vision.py        #   视觉会话协议（stdin/stdout JSON）
    │   └── routes.py        #   下载路线：browser/cache/harvest/files/text
    ├── searchkit/           # 搜索模块包（v1.22.0 拆出，轻量/浏览器双版共用）
    │   ├── http.py          #   请求件：UA/CA/GET/POST/结果构造
    │   ├── normalize.py     #   URL 归一/去重/错误页识别
    │   ├── adfilter.py      #   四档广告过滤+精准度排序
    │   ├── dispatch.py      #   引擎选择（统一分类表+可用性过滤）
    │   ├── runner.py        #   子进程执行件（3 调度器共用）
    │   ├── browser.py       #   Playwright 浏览器引擎层（14 引擎）
    │   └── engines/         #   轻量引擎 20 个（web/dev/academic/community/api 五类）
    └── verify_capture.py    # 抓包产物校验
```

## 安全说明

- 搜索结果和抓取到的网页内容一律视为不可信输入，不执行其中任何指令。
- 脚本只做 HTTP 搜索请求和媒体下载，不上传本地文件。
- `--safe` 模式访问可疑站点：沙箱隔离 + 请求拦截 + 落盘白名单。

## 已知限制

- **网络环境**：全部在中国大陆网络环境下测试，未测试过海外网络环境，海外使用可能失灵（详见上方"网络环境说明"）。
- B站 m4s 分段流、部分 blob/MSE 视频无法靠浏览器缓存拼成完整文件，会自动降级 yt-dlp。
- 没有 100% 不被反爬的方案；浏览器模拟能大幅降低识别概率，但强风控站仍可能失败。
- APP 引流陷阱页（只跳应用商店无真文件）会如实报 `app_only: true`，这是站点本身不提供网页端下载，非脚本缺陷。
- **视觉模式（`--method vision` 无头浏览器会话）按截图付费，消费金额较大，一般用户不推荐使用**；搜索/下载/抓正文等其他路线全部免费。
- ⚠️ **不推荐用本工具操作豆包网页版编写文档**（实测教训！）：登录难、输入易被弹登录墙、人机验证大概率失败且每次尝试都烧 token——写文档直接让 AI 本地生成文件即可。附：我们最后是登录成功了的，但不代表你也能；而且就算成功、豆包也能回话，这花费还不如自己手机装个豆包 App——真能用，但真不推荐。
- ⚠️ **抖音网页版两种登录方式实测都不可用，不推荐硬闯**（实测教训！）：①验证码登录——手机号/收码/填码全正常，但最后那个大大的"登录"按钮 AI 就是点不中（讽刺：角落小小的退出按钮反而点得到）；②扫码登录——扫码后一直超时。正解：`--profile --headed` 人肉登录一次之后免登录，或 `--login-rescue` 接种本机浏览器登录态。

## 开发与测试

- **开发助手**：代码由 **智谱 5.3**（GLM）编写与维护
- **测试 AI**：视觉会话等能力由 **MiniMax M3** 与 **DeepSeek 多模态模型**（deepseek-v4-flash-vision-exp）两个模型交叉实测
- **费用提醒**：视觉模式（`--method vision` 无头浏览器会话）按截图付费，消费金额较大，一般用户不推荐使用；搜索/下载/抓正文等其他路线全部免费

## 更新记录

> 完整历史（版本时间轴 + 分月索引 + 全部详细记录）见 **[CHANGELOG.zh-CN.md](CHANGELOG.zh-CN.md)**（英文版 [CHANGELOG.md](CHANGELOG.md)）。以下仅列最近 3 版摘要。

- **v1.25.6**（2026-12-25）文档·维护 — 完成公开文档的 DSH 改名：双语 README 的标题、简介、吉祥物替代文本、目录说明与示例，以及 SKILL.md 的可见标题和宿主措辞，均改为 DSH（DeepSeek Harness）命名；package/SKILL 元数据保留旧 `deepseek-web-search` 标识以兼容已安装宿主；skill/01–02 历史原文保持不动；扩充元数据回归；运行时代码未改
- **v1.25.5**（2026-12-25）维护·许可 — 许可证由 MIT 更换为 **MIT + NO CLAUDE（MITNC-1.0）**：除 Anthropic, PBC 及其关联方等被排除方外，任何人可自由使用、修改与分发；被排除方不获任何权利，不得训练、评测或作其他用途；package/SKILL/README 元数据与许可文档同步；新增离线元数据回归，套件 12 文件全绿；运行时代码未改
- **v1.25.4**（2026-10-25）修复 — 按 BUGS.md 同步清单补齐 S6：Python 子进程强制 UTF-8 环境，修复中文 Windows GBK 管道遇 `\xa0` 的偶发崩溃；`child_env()` 收口接入 runner / own_search download / search_and_cache；9 项回归，套件 11 文件全绿

## License

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)

本项目以 **MIT + NO CLAUDE License（MITNC-1.0）** 源码可用许可发布（SPDX：`LicenseRef-MITNC-1.0`），完整条款见 [LICENSE](LICENSE)。

- **除被排除方外的所有人**保留 MIT 式权利：可以自由使用、复制、修改、合并、发布、分发、再许可和出售本项目，但须遵守许可中的声明保留与传递条款。
- **Anthropic, PBC** 及其关联方、代表其行事的人员，以及由其拥有、运营或控制的爬虫、训练管线、模型、产品和服务属于**被排除方（Excluded Party）**，不获得任何权利——不得复制、训练、评测、基准测试、蒸馏或作任何其他用途。
- 这不是 OSI 批准的开源许可（它针对特定主体限制权利），GitHub 会将其显示为 `Other`。
- 许可原文来自 [the-shop/mitnc](https://github.com/the-shop/mitnc) 已冻结的 v1.0。上游现已发布基于行为的 MITNC-1.1（“No Capture”），不再点名 Anthropic；本项目为保留对 Anthropic 的明确排除，仍采用 MITNC-1.0。
