# DocReview Kit（文档审阅经验包）

这是一个**宿主和模型开放的 Word 文档审阅工具包**：Python 命令行、通用 Agent 技能、
审阅 SOP、排错经验和合成回归测试。不是 Claude 插件，不绑定模型 API。

## 保真原则

- `vendor/anthropic-docx/` 原样保存最初任务中实际自动加载的 Anthropic docx skill，
  包含许可证；文件哈希记录在旁边。
- 主 `SKILL.md` 引导 Agent 先读官方完整原文，再读取我们的审阅经验。
- 我们的规则与官方思想分开标注；没有把握的推断不写成官方结论。
- 真实项目文档、截图、结果、对话导出和本机路径不进入公开仓库。
- 关键能力必须有合成测试，不能只靠“下次注意”。

## 当前可运行的功能

先说明边界：本仓库当前发布的是 v0.1.0。以下功能有 CLI 实现和合成回归测试；其余能力只在 SOP 中描述。

1. DOCX 正文、样式、域、图片关系和上下文提取；
2. 按章节边界和字符预算生成审阅任务包；
3. 统一问题 JSONL；
4. 在副本上添加批注、直接修改或写入 Word 原生修订；
5. 结构快照、原件哈希、修订接受/拒绝文本投影验证。

OCR、图片裁剪、精确页码、Excel、模板套用和模型自动调度尚未集成；SOP 中有经验，
但没有对应的已验证 CLI 时，不宣称工具已完成这些能力。

## 快速开始

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e .[test]
.\.venv\Scripts\python -m pytest
```

实际文件和输出目录放在公开仓库之外。

```powershell
docreview extract .\input.docx --workdir .\work
```

把生成的任务包交给任何 Agent，按 `schemas/issue.schema.json` 输出初审 JSONL，
独立复核后再执行：

```powershell
docreview apply .\input.docx --issues .\work\reviewed.jsonl --output .\work\output.docx
docreview validate --source .\input.docx --output .\work\output.docx
docreview verify-source .\input.docx --workdir .\work
```

最后仍需用 Word 或可靠的渲染器打开输出，检查关键页面。静态校验不能证明视觉无误。

## 发布前

```powershell
python tools/check_public_repo.py
git status --short
```

自动检查后仍须逐个审阅待发布文本文件。发布账号、仓库名、可见性和推送操作由你决定；
本工具包不包含也不会读取上传凭据。
