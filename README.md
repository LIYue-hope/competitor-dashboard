# 竞品看板
https://liyue-hope.github.io/competitor-dashboard/

游戏行业竞品资讯监测看板。GitHub Actions 每天定时跑一批采集脚本，把结果写成 `data/*.json`
提交回仓库，再构建 Vue3 静态站部署到 GitHub Pages。整个系统没有后端、没有数据库，
数据文件本身就是"数据库"，页面只读 JSON。

## 后续更新安排

- [x] 将上周预览中的综合热度榜固定为上一周数据，不随日期每日更新变动（已实现，2026-09-02）
- [x] 修复 TapTap 新游连续 3 天采集 0 条：列表页 2026-09 改版为 Nuxt SPA，`crawl_taptap.py`
  改走 webapiv2 日历接口 `calendar/v1/upcoming`（已实现，2026-09-05）
- [ ] 构建服务器实现页面中点击刷新能够抓取网页中的最新数据而不是拿到仓库中的最性能数据
- [x] 调整 LLM 输出每日总结的提示词、尽可能避免规则文本的输出：综述要求 100–140 字、
  补充具体素材，配合缓存失效、限流重试与主备模型回退（已实现，2026-08-26）

第 1 条已由本周改动落地：`weekly_digest.json` 按自然周成稿即冻结、同周不再重写；
默认板块改为「上周总览」并记忆选择。详见下文「数据文件」「CI 工作流」与看板板块说明。

## 看板包含什么

左侧五个互斥板块（侧栏显示条目计数，默认打开「上周总览」；所选板块记在
`localStorage`，刷新后停留在上次打开的板块）：

- **上周总览** — 上一自然周（北京时间周一到周日）的跨源综述 + 综合热度榜 Top 10
- **新游监测** — TapTap / 好游快爆 / 九游 / 游资网 四个二级 Tab，看新游预约与开测排期
- **热门动态** — 按发行商分组（腾讯 / 网易 / 米哈游 / 鹰角、库洛、叠纸 / 其他），
  看各游戏官方近 7 天的版本前瞻、更新公告、新活动、赛事等动态；米哈游分组新增
  星布谷地，其他分组新增蓝色星原：旅谣和闪耀吧！噜咪。
- **游戏资讯** — 3DMGame / 游侠网 / 游民星空 / GameLook / 游资网 五个来源，
  每个来源内部再分「新闻 / 新闻总结 / 评测（测评）」子 Tab；
  GameLook 与游资网站点没有评测，只有前两个；新闻默认每页显示 15 条，可切换为 30 / 100 条或全部；
  按分页条数显示时，可通过列表底部页码浏览其余新闻，以兼顾长列表浏览与页面性能。资讯列表下方展示各网站每日新增资讯曲线，横轴为日期、纵轴为当天新增条数，数据从 2026-09-01 起每日持久化更新；曲线支持近一周、近半月、近一月、近半年与总数据筛选，默认近一周，资讯刷新成功后会同步采用刚拉取的数值。
- **历史数据** — 侧栏一级板块；从 2026-08-31 起累计展示历史热度榜和历史游戏资讯榜：
  热度榜在每周一上周总览成稿后更新，资讯榜每天随资讯采集增量更新；前端可按
  20 / 50 / 100 条分页查看，两个榜单的显示条数可分别筛选

左侧一级板块点击后只切换右侧内容并自动展开当前组，不改变页面滚动位置；点击标题右侧的 `>` 可展开或收起该板块的小标题。点击小标题或滚动到对应内容时，该小标题以浅蓝色高亮（例如「历史数据」可展开「历史热度榜」和「历史游戏资讯榜」）。

页面顶部的「数据概览」固定在左右内容区域的共同上方，不会随左侧板块切换而变化，但会随页面滚动离开视口；进入游戏详情时隐藏。概览以已完成采集的昨日数据为基准，展示昨日资讯总量、较前日变化、近 7 日峰值来源、未来 7 日新游、官方动态数和最新数据时间；其下另列未来 7 日内被来源标记为「挂机/搬砖」的游戏。该列表按游戏和上线日期合并，同日多来源以顿号列出；不同上线日期则分别列出对应的来源和日期，点击游戏名可前往站内详情页。历史热度榜按各游戏历史最高的一周热度排序：只有本周热度更高时才更新该游戏记录；历史游戏资讯榜按累计资讯数量排序。两个历史榜均使用相同的紧凑页码分页，吸顶标题向左扩大背景留白，完整遮住下层的「历史数据」标题。

资讯趋势图默认展示各来源每日新增曲线与不可关闭的「总量」曲线；可按需勾选「各源占比」和「7 日移动均线」。当任一来源当日缺失时，总量和均线会标记为数据不完整并断线，占比不会将该来源误作 0。勾选各源占比后，曲线图下方会出现当前范围最新 14 个数据日的 100% 堆叠条，并保留每个来源的条数和占比提示。地址栏会同步当前板块及资讯来源、分类、关键词、日期筛选和趋势选项，复制链接可分享同一视图；经营概览中的「导出当前页面 Excel」会下载 `页面名-YYYYMMDD-HHMMSS.xls`（北京时间）格式的多工作表工作簿：各来源或小标签分别写入独立工作表，历史数据始终包含「历史热度榜」和「历史游戏资讯榜」两个工作表。

顶栏有深浅色切换（跟随系统，可手动覆盖，记在 `localStorage`），以及当前已加载数据中可用的最新采集时间戳。
吸顶栏和 Tab 栏用半透明磨砂底；不支持 `backdrop-filter` 的浏览器回退为不透明底色。
新游监测、热门动态和游戏资讯的吸顶 Tab 栏只有在自身真正滑到顶栏下方后才会折叠，
会在滚动折叠或展开时平滑过渡，并遵从系统的“减少动态效果”设置；顶部概览区（包括未来 7 日
可挂机/搬砖游戏列表）的滚动不会提前改变后方 Tab 栏的布局。
鼠标悬停或通过键盘聚焦 Tab 标签、新闻条目、官方动态和游戏卡片等具体内容时，该条目会平滑放大，以突出当前焦点；游戏资讯中的新闻、评测和每日游戏总结条目使用 1.02 倍，周报热度榜和历史榜条目同为 1.02 倍，其余条目使用 1.05 倍。游戏资讯较小的放大幅度可减少游戏框向外扩张、越过底栏的情况；游戏资讯和热门动态的条目带完整左右框线；顶栏和吸顶 Tab 栏本身不会整体缩放。

## 单款游戏详情

点击新游卡片、上周热度榜、历史榜、资讯条目的游戏名，或热门动态中带下划线的游戏名，可在站内查看同款游戏的跨来源信息。顶部挂机/搬砖游戏列表也提供详情入口；文章标题仍打开原站；挂机/搬砖列表与新游卡片不再单列「来源详情」，各网站入口集中在游戏详情内。

详情保留顶栏和侧栏，集中展示游戏概况、当前收录资讯、官方动态、上线与测试排期，以及已有历史统计。资讯可按五个来源及新闻/评测筛选，每页最多 10 篇，采用与历史榜相同的上一页、紧凑页码与下一页控件，摘要最多显示两行，超过时以「……」收尾。下滑至游戏标题时，游戏名会平滑缩小并吸顶在顶栏下方，向上回到标题位置时恢复字号（慢速上滑及回到页面顶部也会按实际滚动位置恢复）；遵从系统的减少动态效果设置。评分、预约量按来源分别展示；排期同日期同类型合并来源，不同日期或类型保留独立记录，日期冲突不代表延期。来源加载失败和当前范围内无匹配记录分别提示。

「复制详情链接」生成 query 深链接，例如 `/competitor-dashboard/?section=new-games&game=genshin-impact`。中文及 `/`、`&` 等字符由 `URLSearchParams` 编码。支持刷新、直接打开、新标签页、浏览器前进后退；返回原列表保留筛选、分页和滚动位置，恢复触发链接焦点。切换侧栏板块退出详情；直接打开详情时，返回 URL 指定的有效板块，否则回到上周总览。

**数据边界**：新闻通常仅保留最近 10 天、评测 15 天、官方动态 7 天，因此详情称为「当前收录资讯」。历史统计来自已有 `weekly_digest.json` 和 `weekly_history.json`；完整累计底稿 `news_history` 优先于前 100 名展示榜。历史累计数不表示完整历史原文仍可查看，`weeks` 与峰值 `heat_ranking` 也不足以生成连续周热度曲线。第一版仅展示已有统计卡片，不新增采集、数据库、AI 介绍或历史补抓。

名称解析在 `web/src/utils/gameIdentity.js`，人工别名在 `web/src/config/gameAliases.json`：

```json
{"games":[{"key":"genshin-impact","name":"原神","aliases":["Genshin Impact"]}]}
```

新增映射时填写稳定 `key`、显示 `name` 和确定属于同款游戏的 `aliases`。英文匹配忽略大小写；空白及中文冒号会规范化，不用包含匹配或相似度自动合并，空名称与占位名称不生成入口。同一别名不得属于多个游戏，冲突会使测试失败。别名仅用于前端详情聚合，不改采集或历史文件。多条历史记录仅在 `article_ids` 完整时合并去重计数，否则分别展示原统计，避免简单相加。

详情索引由已加载 JSON 的 `computed` 生成，不重新请求整套数据；现有刷新按钮更新数据后详情同步更新。该功能使用静态 Vue 视图，可随现有 GitHub Pages 构建部署。

纯函数与导航测试使用 Node 内置测试框架。运行测试或构建前，在项目根目录设置临时目录：

```powershell
$projectTestTmp = Join-Path (Get-Location) '.codex\test-tmp'
New-Item -ItemType Directory -Force $projectTestTmp | Out-Null
$env:TEMP = $projectTestTmp; $env:TMP = $projectTestTmp
$env:TMPDIR = $projectTestTmp; $env:TEST_TMPDIR = $projectTestTmp
node --test web/src/utils/*.test.js web/src/composables/*.test.js
npm --prefix web run build
```

如 Windows 沙箱阻止测试子进程并报 `spawn EPERM`，可在支持该选项的 Node 版本中添加 `--test-isolation=none`；测试临时目录保持不变。

## 目录结构

```
scripts/                 数据采集层（Python 3.11+，仅 requests + beautifulsoup4）
  crawl_*.py             一个数据源一个脚本，互相独立
  retry_crawl.py         抓取脚本失败重试入口
  crawl_16p.py           游资网新游开测表（16p.com / gameres gamecenter 接口）
  crawl_gameres.py       游资网资讯
  crawl_taptap_rank.py   TapTap 热门 / 预约 / 新品榜
  summarize_news.py      五个资讯源的每日新闻总结
  summarize_week.py      上周跨源热度榜 + 周报综述
  utils.py               HTTP 封装（重试）、大厂关键词、挂机/搬砖关键词
  game_name.py           从新闻标题提取游戏名（纯函数，资讯爬虫共用）
  heat_utils.py          热度计算纯函数（量级解析、对数归一、上周日期窗口）
  test_*.py              标准库 unittest 单测，不走网络
data/                    采集产物 JSON，展示层直接读取
web/                     展示层（Vue 3.4 + Vite 5）
  src/App.vue            顶栏 + 左侧板块 + 数据加载
  src/components/        各板块面板
  src/composables/       吸顶 Tab 等复用逻辑
.github/workflows/       定时采集 → 提交数据 → 构建部署 Pages
```

## 数据文件

| 文件 | 产出脚本 | 顶层结构 |
| --- | --- | --- |
| `taptap_upcoming.json` | `crawl_taptap.py` | 游戏对象扁平数组 |
| `taptap_rank.json` | `crawl_taptap_rank.py` | `{crawled_at, lists:{hot, reserve, new}}` |
| `haoyoukuaibao_upcoming.json` | `crawl_haoyoukuaibao.py` | `{crawled_at, days:[{date, date_label, games}]}` |
| `9game_upcoming.json` | `crawl_9game.py` | 同上（按日期分组） |
| `16p_upcoming.json` | `crawl_16p.py` | 同上（游资网新游，7 天朝未来） |
| `hot_games_dynamics.json` | `crawl_hot_games.py` | `{crawled_at, window_days, publishers:[{key, label, games}]}` |
| `<源>_news.json` / `<源>_reviews.json` | `crawl_3dmgame/youxia/gamersky/gamelook/gameres.py` | `{crawled_at, window_days, items:[{title, url, game_name, published_at, summary}]}` |
| `<源>_digest.json` | `summarize_news.py` | `{generated_at, source, window_days, top_n, items:[{date, digest, top_games, ...}]}` |
| `daily_news_history.json` | `snapshot_daily_news_counts.py` | `{start_date, sources, days:[{date, counts:{<source_key>: 条数}}]}`，资讯新增曲线的长期快照 |
| `weekly_digest.json` | `summarize_week.py` | `{week_start, week_end, digest, heat_formula, hot_ranking:[...]}` |
| `weekly_history.json` | `summarize_week.py` | `{history_start, weeks, heat_ranking, news_data_version, news_days, news_history, news_ranking}`；`news_history` 为全量累计底稿，`news_ranking` 为展示前 100 名 |
| `community_history.json` | `summarize_week.py` | TapTap 关注/评价/讨论存量快照，用于算周内增量 |

`weekly_digest.json` 按自然周「每周生成一期并冻结」：只在每周结束后的第一次运行
按当时的爬取数据成稿，之后该周文件不随每日更新重写（榜单与条数保持成稿时的样子，
等下一自然周第一次运行再进入新一轮）；`community_history.json` 的社区快照不冻结，
每天照常追加一张，供跨周算周内新增。

`weekly_history.json` 自 2026-08-31 起分开整理两个榜单：历史热度榜只在每周一上周总览
成功成稿后更新一次：每款游戏只保留热度最高的一周，本周未超过既有热度时保留原记录；历史游戏资讯榜每天读取各资讯源的滚动保留窗口并增量合并，
不受热度榜门槛或周报 Top 10 限制。资讯榜会将同名游戏合并、累计资讯数量，并显示该游戏首篇资讯日
至末篇资讯日。`news_history` 保留完整累计底稿，页面的 `news_ranking` 仅派生前 100 款，避免榜外游戏
再次上榜时丢失既有资讯数；`news_days` 记录每日整理日期。已有 v2 底稿会保留并迁移到每日整理逻辑；
后续按文章 URL（缺失时回退来源、日期与标题）去重，避免重跑或滚动窗口重叠导致重复累计。

如需仅修复已有 `weekly_history.json` 的资讯展示排序（不读取采集源，也不改动 `news_history` 累计底稿），可运行
`python scripts/summarize_week.py --repair-news-history-ranking`；该命令只在 `news_ranking` 与当前排序规则不一致时写回文件。

资讯源 key：`3dmgame` / `youxia` / `gamersky` / `gamelook` / `gameres`。
GameLook 与游资网没有评测文件。

## 数据源与采集约定

各采集脚本互相独立，一个源一个脚本，但共用同一套写文件约定：

- **优先走站点接口，没有接口才解析 HTML。** 已确认可用的接口：
  TapTap 榜单 `webapiv2/app-top/v2/hits`、
  TapTap 新游日历 `webapiv2/calendar/v1/upcoming`（需 `X-UA` 头，`type=1`、`limit≤10`）、
  游民星空 `db2.gamersky.com/LabelJsonpAjax.aspx`（JSONP，同页可切换到官方 `db5` 镜像）、
  GameLook WordPress REST API `wp-json/wp/v2/posts`、
  游资网资讯 `gameres.com/api/v1/portal/articles`（cursor 翻页，`page_size` 上限 50）、
  游资网新游 `gameres.com/api/public/v1/gamecenter/test_game`（与 16p.com 同一后端）、
  腾讯内容中心 `apps.game.qq.com/cmc/cross`、
  米哈游官网 CMS `content_v2_user/getContentList`。
  好游快爆、九游、3DMGame、游侠网走服务端渲染 HTML + BeautifulSoup，
  全项目不引入 playwright。
- **滚动窗口而非全量覆盖。** 资讯类：新闻 10 天、评测 15 天（评测出稿频率低，窗口更长）；
  热门游戏动态与好游快爆排期：7 天。九游读取官网开测表列出的首发排期，包含跨月、跨年日期；游资网新游是 `[today, today+6]` 朝未来 7 天。
  每次运行先读旧文件，翻页抓新数据，某一页所有条目都早于窗口起点就停止翻页，
  然后按 `url` 去重合并（同 url 以最新抓到的为准），只保留“窗口起点 ≤ 发布日 ≤ 北京采集日”的条目，
  过滤掉出窗或未来日期后按发布时间降序写回。每日资讯快照和前端列表也有同样的未来日期兜底，
  因站点误填日期造成的异常未来日期会在下一次采集/快照时自动清除。
- **0 条拒绝写。** 网络失败或解析出 0 条时不用空结果覆盖旧文件，保留上一次的数据，
  宁可数据不更新也不丢数据。
- **编码要显式指定。** 好游快爆、游侠网、3DMGame 等站点响应头不带 charset，
  requests 会误判 ISO-8859-1；梦幻西游官网是 gb18030；GameLook 接口带 UTF-8 BOM，
  必须 `json.loads(resp.content.decode("utf-8-sig"))`。这些都是实测坑，改动时别删。
- **游戏名统一从标题的书名号提取**（`scripts/game_name.py`），来源自带的标签只做兜底：
  实测 3DMGame 的标签有相当比例是频道名/平台名（「游戏新闻」「Steam」），直接当游戏名会污染统计。
  游资网 tags 是频道分类而不是游戏名，不做兜底。

单源的具体坑都写在各脚本头部 docstring 里，改脚本前先读。几条容易踩的：

- 游侠网游戏频道滞后约 1 天，当天内容由全站资讯补齐，可能夹带少量非游戏资讯。
- 游民星空手游频道自 2026-07-31 起停更，10 天窗口内为 0 条，不是抓取错误。
- 游民星空按频道逐页切换官方接口。两个接口均不可用时，只在官网列表首屏已覆盖整个采集窗口时采用该页。新闻和评测分别写入；某一类别缺页时保留该类别上次的完整文件。
- 九游兼容旧版及带构建哈希的日期分组和详情页样式，仅收录标记为“首发”的游戏。日期按北京时间解析。
- 游资网资讯只收「推荐 / 原创 / 产品 / 厂商 / 市场」五类（按 `tid` 白名单，
  「市场」父类 tid=13 不会出现在条目 tags 里，必须展开成子标签）。
- 游资网新游必须传 `type_range=2`（国内游戏），且 `testtype` 精确等于「上线」
  （`startswith` 会把「上线试玩」带进来）；不要再用 `game.area == "CN"` 二次筛。
- TapTap 新游接口必须带 `X-UA` 头（不带直接 400 INVALID_XUA）、`type=1` 才有数据、
  `limit` 上限 10、`day` 为北京时区当日 0 点的 unix 秒。
- TapTap 详情页需逐个请求补预约量级。

## LLM 总结与热度榜

`summarize_news.py` 给五个资讯源各生成「每日一段综述 + Top 15 游戏各自一段动态」，
`summarize_week.py` 生成上周综述与跨源热度榜。两者共用同一套模型调用约定：

- 主用 + 备用两组环境变量，每组三个齐了才算可用；一组都没配就完整走规则生成，不报错：

  ```
  DIGEST_LLM_BASE_URL / DIGEST_LLM_API_KEY / DIGEST_LLM_MODEL
  DIGEST_LLM_FALLBACK_BASE_URL / DIGEST_LLM_FALLBACK_API_KEY / DIGEST_LLM_FALLBACK_MODEL
  ```

  `BASE_URL` 形如 `https://xxx/v1`，不含 `/chat/completions`。CI 里主用智谱
  GLM-4.7-Flash（永久免费，并发 1），备用讯飞星火 Lite（官方标注「支持免费使用」，
  OpenAI 兼容接口 `https://spark-api-open.xf-yun.com/v1`，模型名 `lite`）。
  千帆 3.5 / Speed / Lite / Tiny 已退役，`ernie-4.5-turbo-128k` 只是新用户试用；
  混元-lite 已从现行价目下架。key 走仓库 secrets（`DIGEST_LLM_API_KEY` /
  `DIGEST_LLM_FALLBACK_API_KEY`，必须是控制台 **Lite 版本页** 的 APIPassword，
  不是 APPID / APIKey，也不能拿 Pro/Ultra 的密码打 `lite`，否则会 11200
  AppIdNoAuthError）。secret 里如果整段贴了 `Bearer xxx`，脚本会剥掉前缀，避免变成
  `Bearer Bearer xxx`。
- 智谱免费档并发 1、共享算力高峰会连着 429。同一条请求停在原地等窗口，比立刻换备用
  更划算：429 固定等 15 秒再打同一条，最多 4 次（含首次）；响应头或 body 带
  `Retry-After` 时优先听服务端的，但下限仍是 15 秒。成功回包后也隔 15 秒才发下一条。
  仍失败才换备用；两家都不行就走规则文本。星火 Lite 不支持 system 角色，指令并进 user。
- 模型输出要过 `verify_digest` 数字校验：任一数字/日期在输入里找不到就换下一家，
  全失败退回规则文本——编造具体数字是这类摘要任务最主要的翻车方式。
  日期允许只差前导零（素材里的 `08` 与模型写的 `8` 视为同一个数）。
  综述经常被模型拆成两三行，解析时从「综述：」起笔一直拼到第一条「游戏名｜动态」为止，
  避免只收第一行被字数下限误杀。`content` 为空时才回退 `reasoning_content`，
  有正文时绝不拿推理草稿凑数。
- 按日期维度用 `input_hash` 复用旧结果，只对新增/变化的日期调模型。
  综述短于 90 字的旧条目不进缓存，改了字数口径后会被冲掉。
  命令行可传来源 key 只跑一部分，例如 `python scripts/summarize_news.py youxia`，
  不传则五个都跑。
- 热度公式（写在 `weekly_digest.json` 的 `heat_formula` 字段里，随数据一起展示）：
  资讯量 30% + 跨源覆盖 15% + 预约量 18% + 社区（周内新增关注/评价/讨论）15% +
  TapTap 榜单名次 12% + 官方动态 7% + 评测讨论 3%；各项先对数归一（资讯满格 200 条），
  缺测维度计 0、不倒扣，满分 100。窗口是北京时间「上一个自然周的周一到周日」。
  社区维度必须有窗口开始前的快照才能做差，刚上线只有一周数据时该维记 0，
  不会把历史存量当成本周增量。

## 展示层

Vue 3.4 + Vite 5，无状态管理库、无 UI 框架，组件直接 `fetch` 对应 JSON；浏览器本地生成兼容 Excel 的 SpreadsheetML 多工作表 `.xls` 报告，无额外导出依赖。

- 数据路径统一为 `${import.meta.env.BASE_URL}data/xxx.json`。`web/vite.config.js` 里的
  自定义 `repo-data` 插件负责让这条路径在两种环境都成立：dev 时拦截 `/data/*.json`
  从仓库根目录 `data/` 读盘，build 时在 `closeBundle` 把 `data/` 整个拷进 `dist/data/`。
  所以采集脚本只管往仓库根 `data/` 写，不用关心 `web/` 结构。
- 各数据源 `Promise.allSettled` 独立加载，一个文件挂掉只影响它自己那个 Tab。
- 看板使用 `Vision Cursor White` 的 32px PNG 光标：普通区域为箭头、可点击控件和链接为手型、文本输入为 I 型。资源位于 `web/src/assets/cursors/`，由 Vite 在构建时一并处理；CSS 同时保留系统光标回退。
- 「更新」按钮（`RefreshButton.vue`）**不触发采集**，只从 GitHub raw 拉 main 分支上已有的
  `data/*.json`（最多重试 3 次，空数组/空对象视为异常不覆盖页面）。成功后 2 小时冷却、
  失败 30 分钟冷却，状态存在 localStorage 的 `refresh:<storageKey>` 下。
  真正重新抓取要去 Actions 手动跑一次 workflow，再点按钮取结果。
- 组件分工：`NewGamesPanel`（四个新游来源 + 按日期分组）、`GameCard`（单张新游卡片）、
  `HotGamesPanel`（发行商 Tab + 动态类型子 Tab）、`GameNewsPanel`（资讯源通用面板，
  日期区间筛选 + 当日热点 + 评分徽章 + 每日总结）、`WeeklyDigestPanel`（综述 + 热度榜）、
  `useStickyTabs`（吸顶 Tab 高度实测与锚点）。

## 本地开发

采集脚本使用 Python 3.11+，CI 使用 3.11。本地使用 `retry_crawl.py` 运行单个抓取脚本，可获得与 CI 相同的重试行为。

```bash
pip install -r scripts/requirements.txt
python scripts/retry_crawl.py scripts/crawl_taptap.py  # 单独跑 TapTap 新游
python scripts/retry_crawl.py scripts/crawl_16p.py     # 游资网新游
python scripts/summarize_news.py youxia   # 只给一个来源生成总结，不传参则五个都跑
python scripts/snapshot_daily_news_counts.py # 固化各资讯站每日新增条数
python scripts/summarize_week.py          # 上周热度榜与综述
```

单测用标准库 unittest，不需要 pytest，也不走网络：

```bash
python -m unittest discover -s scripts -p "test_*.py" -v
```

测试文件里的中文一律写成 `\uXXXX` 转义，是为了避免 Windows 控制台代码页把源码搞坏，
新增用例请沿用这个写法。

展示层：

```bash
cd web
npm install
npm run dev      # 开发（数据从仓库根 data/ 实时读盘）
npm run build    # 产物在 web/dist，含拷贝进去的 data/
```

## CI 工作流

`.github/workflows/crawl.yml`，每天 UTC 22:00（北京时间次日 06:00）定时触发，也可手动 `workflow_dispatch`。
两个 job：`crawl`（采集 + 提交）→ `deploy`（构建 + 部署 Pages）。几个关键设计：

- 每个网站抓取步骤独立运行。脚本以非零状态退出后等待 30 秒再重跑当前脚本，
  初次运行之外最多重试 3 次。任一次成功即结束该步骤，耗尽重试后才报告该步骤失败。
- 每个采集步骤都是 `continue-on-error: true` 并带 `id`，避免"一个源改版导致当天全都不更新"。
  判定失败必须用 `steps.<id>.outcome`（`continue-on-error` 会把 `conclusion` 改写成 success）。
- 失败信息先由一个"哨兵"步骤逐个打成 `::error::` 注解，然后先提交推送已成功的数据，
  最后才 `exit 1` 让整个 run 变红——顺序颠倒会导致数据推不上去。
- 采集部分失败时仍会部署成功采集的数据。工作流取消或采集任务跳过时，部署也会停止或跳过。
- Pages 发布失败后等待 30 秒再试，最多额外重试 3 次。每次都使用本轮已上传的同一份构建产物，无需重新采集或构建。任一次发布成功即结束重试，环境链接指向成功发布的页面。连续 4 次发布失败后，`deploy` 任务标记为失败。
- `pages-deploy` 并发组让部署串行执行。手动重新运行部署任务时，产物名称包含本次运行的尝试编号，便于发布步骤选中本轮构建的版本。
- `deploy` 的 checkout 必须显式 `ref: ${{ github.ref_name }}`，否则拿到的是采集推送前的
  commit，页面永远落后一次采集。
- `.gitattributes` 声明 `data/*.json merge=keep-crawled`，workflow 里显式注册
  `merge.keep-crawled.driver 'cp %B %A'`，让数据文件冲突时以本次采集结果为准；
  rebase 兜底用 `git checkout --theirs`（rebase 语义下 `--theirs` 才是正在重放的本次采集）。
- 仓库需要配置两个 secrets：`DIGEST_LLM_API_KEY`（智谱）和
  `DIGEST_LLM_FALLBACK_API_KEY`（讯飞星火 Lite 的 APIPassword）。没配也能跑，
  摘要会完整走规则生成。

采集顺序：各源爬虫（含游资网资讯 / 新游）→ 每日资讯新增快照 → 每日 digest → TapTap 榜单 → 上周总结 → 提交 `data/*.json`。
每日资讯新增快照会把五个来源按文章发布日期聚合，并持续写入 `daily_news_history.json`；原始新闻文件滚动清理后，已记录日期的曲线数据仍会保留。
快照按每站本批次实际写入新闻的时间和滚动窗口更新。采集失败或文件过期时保留已有计数，缺少可信读数的日期显示断点。成功覆盖的日期可以记录真实的 0；已经收录过文章的日期不会因一次空结果清零。新闻与评测共用一步时，已成功写入的新闻仍可参与统计。
页面优先使用历史快照。快照不可用时才按各站新闻文件自身的覆盖日期计算临时趋势，缺失值也会在总量和均线上显示为断点。
页面各板块标题及内容分区标题会在滚动时吸顶显示，离开当前分区后自动释放。
「上周总结」每天都会随流程跑，但同一自然周只在每周结束后的第一次运行（周一）成稿并冻结：
热度历史榜随这次成功成稿更新一次；历史游戏资讯榜则在每次日常运行中独立增量更新，之后新闻窗口
继续回填也不会重写该周总览，等下一自然周才生成新一期。

## 已知限制

- HTML 解析类爬虫（好游快爆、九游、3DMGame、游侠网）的选择器绑定当前页面
  DOM 结构，站点前端改版会导致解析失败；此时脚本会拒绝写空数据，页面停留在旧数据，
  需要用浏览器开发者工具核对真实 DOM 后调整选择器。
- TapTap 新游列表页 2026-09 改版为 Nuxt SPA，旧 SSR 容器（`app-upcoming__list`）已移除；
  `crawl_taptap.py` 已改用 webapiv2 日历接口（需 `X-UA` 头，`type=1`、`limit≤10`），
  接口字段本身仍可能随站点改版变化，失效表现与处理方式同 HTML 解析类一致。
- TapTap 新游的预约量级只在详情页出现，脚本会对每个游戏 ID 额外发一次请求，
  请求量随新游数量线性增长，注意抓取频率。
- TapTap 榜单接口只认 `type_name=hot/reserve/sell/new`（`played`/`download` 返回 400），
  且硬限 `limit=10`，名次靠 `from` 翻页拼出来。接口返回里没有 app_id 的节点（榜单标题等）
  必须丢掉，否则会把真实名次整体后移。
- 米哈游官网 CMS 的 `appSn` / `iChanId` 是官网前端 JS 里的硬编码值，官网改版即失效，
  失效时降级回米哈游公告接口。
- 页面的「更新」按钮只能拉到 GitHub 上已有的数据，无法在浏览器里触发采集；
  想立刻刷新数据要去 Actions 手动跑一次 workflow。
- 智谱免费档 RPM / 并发都很紧，CI 里靠 15 秒间隔硬扛；高峰时仍可能整批 429 后降级到
  星火或规则文本，页面永远有内容，只是文案会从模型综述变成规则拼接。


