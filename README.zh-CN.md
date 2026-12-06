# x-account-audit

[English](README.md) · **中文**

一个用于审计品牌 X（Twitter）账号的 Claude skill。它会产出一份咨询公司风格、可以直接交给客户的报告：带封面、目录、编号图表、原帖链接和 90 天行动方案的 HTML 文档，并可导出为带页码的 A4 PDF。

![示例报告：封面、执行摘要与增长章节](examples/images/preview-1.jpg)
![示例报告：互动质量、内容分析与行动方案](examples/images/preview-2.jpg)

**完整示例：** [中文 PDF](examples/sample-report.pdf)（16 页）· [中文 HTML](examples/sample-report.html) · [英文 PDF](examples/sample-report.en.pdf) · [英文 HTML](examples/sample-report.en.html)。示例中的品牌、账号和所有数字均为虚构。

## 报告包含什么

- **结论先行。** 每章先用一句话给出结论，再给图表，最后说明该怎么做。
- **付费与自然流量对比。** 找出疑似推广帖，衡量推广实际带来了什么：每千次曝光的点击和新关注。
- **互动真实性检查。** 标出点赞数接近曝光数的帖子，并把点赞用户画像和目标市场对比。
- **内容诊断。** 素材类型、标签数量、文案长度与点击和关注的关系；表现最好的帖子；执行问题（错别字、标签堆砌、重复提醒），每一条都附原帖链接。
- **对标、评分与方案。** 八个维度的健康度评分、竞品对比、影响 × 投入矩阵、90 天路线图、KPI 目标和测试计划。
- **中英文两套模板。** 版式和图表相同；中文模板的标题按词组换行，不会把一个词拆到两行。
- **可直接打印。** A4 分页、页码、满版封面。

## 一分钟试用

仓库里附带一套虚构品牌的 X Analytics 导出文件，没有账号后台权限也能直接跑分析：

```bash
git clone https://github.com/CCCat404/x-account-audit && cd x-account-audit
python3 scripts/analyze_x_analytics.py \
  --account examples/data/sample_account_overview.csv \
  --content examples/data/sample_content.csv \
  --video examples/data/sample_video_overview.csv \
  --since 2026-06-01 --out summary.md
```

`summary.md` 会列出每月增长、近 28 天对比、推广帖与自然帖的转化、标签数和文案长度分析、点赞异常和视频数据。示例数据里特意设计了一次推广、两条点赞异常帖和标签堆砌，方便看到 skill 会找出哪些问题。

## 需要的数据

| 数据 | 来源 | 用途 |
| --- | --- | --- |
| 公开数据 | 已登录 X 的浏览器 | 粉丝数、帖子浏览、回复、竞品对标 |
| 账号概览 CSV | X Analytics → Overview → Export | 每日曝光、互动、新关注、取关 |
| 帖子明细 CSV | X Analytics → Content → Export | 单帖曝光、点击、新关注、点赞 |
| 视频 CSV | X Analytics → Video → Export | 观看时长、完播率 |
| 受众截图 | X Analytics → Audience | 国家、性别、年龄、设备、粉丝占比 |

只有公开数据也能做，但有后台导出时报告会更有说服力。

## 安装

把文件夹放进 Claude 的 skills 目录，例如：

```bash
git clone https://github.com/CCCat404/x-account-audit ~/.claude/skills/x-account-audit
```

然后对 Claude 说，例如：「帮我审计 @brand 的 X 账号，对标 @competitor1 和 @competitor2」，并附上你有的 X Analytics 导出文件。

## 单独运行分析脚本

```bash
python3 scripts/analyze_x_analytics.py \
  --account account_overview.csv \
  --content account_analytics_content.csv \
  --video video_overview.csv \
  --since 2026-06-01 --out summary.md --json summary.json
```

只需要 Python 3 标准库。脚本会输出每月增长、近 28 天对比、高曝光帖与其他帖子的转化、素材类型、标签数和文案长度分析、表现最好的帖子、点赞异常和视频数据。

## 注意

- X 对未登录用户只显示少量帖子，所以采集公开数据需要已登录的浏览器。采集脚本只读取页面，不会点赞、关注或发帖。
- 「疑似付费推广」和「疑似非真实互动」都是推断，报告会如实标注，并建议用 X Ads 投放记录核实。
- 不要把客户的导出文件提交到仓库。`.gitignore` 已排除 CSV 和 JSON 文件。

## 许可

MIT
