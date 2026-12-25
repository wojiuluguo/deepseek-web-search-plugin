# -*- coding: utf-8 -*-
"""许可证与公开品牌元数据回归（v1.25.5 起，v1.25.6 扩充）——MITNC-1.0、Anthropic 排除条款、文档同步。

离线检查，不发网络请求：
  ① 根 LICENSE 与上游冻结的 MITNC-1.0 逐字一致，只替换版权行；
  ② 许可正文保留对 Anthropic, PBC 的明确排除及训练等用途禁令；
  ③ package.json / SKILL.md / 双语 README / 双语 CHANGELOG / ARTICLE / RELEASE 元数据一致。
  ④ 双语 README 与 SKILL.md 的可见名称使用 DSH；机器兼容标识仍为 deepseek-web-search。
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 官方 https://github.com/the-shop/mitnc 的 versions/MITNC-1.0/LICENSE（仅版权行替换前的原文）
UPSTREAM_V1_SHA256 = "2090f6c6012b88de074e5c60de0a0fcd54bccae4b6250be747ebe0e90c9dfb71"
# 本项目 LICENSE：上游原文仅把 "The Shop" 换成 "wojiuluguo" 后的字节
PROJECT_LICENSE_SHA256 = "be890cebc0bd4b8d8e3fe0b50fd8091c5f12fe9bf508c55808834c35633a2c15"
UPSTREAM_COPYRIGHT = "Copyright (c) 2026 The Shop"
PROJECT_COPYRIGHT = "Copyright (c) 2026 wojiuluguo"

passed = failed = 0


def check(name, cond, detail=""):
    global passed, failed
    if cond:
        passed += 1
        print(f"  PASS {name}")
    else:
        failed += 1
        print(f"  FAIL {name}  {detail}")


def parse_frontmatter(text):
    lines = text.splitlines()
    check("SKILL.md 以 YAML frontmatter 开头", bool(lines) and lines[0].strip() == "---")
    out = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return out
        if not line.strip() or line[:1].isspace() or ":" not in line:
            continue
        key, value = line.split(":", 1)
        out[key.strip()] = value.strip()
    raise AssertionError("SKILL.md frontmatter 未闭合")


print("== ① LICENSE 原文与版权行 ==")
lic_bytes = (ROOT / "LICENSE").read_bytes()
check("LICENSE 为 UTF-8 且以 LF 换行", b"\r\n" not in lic_bytes and lic_bytes.endswith(b"\n"))
lic = lic_bytes.decode("utf-8")
check("标题为 MIT + NO CLAUDE License (MITNC-1.0)",
      lic.startswith("MIT + NO CLAUDE License (MITNC-1.0)\n"))
check("SPDX 标识为 LicenseRef-MITNC-1.0",
      "SPDX-License-Identifier: LicenseRef-MITNC-1.0" in [line.strip() for line in lic.splitlines()[:3]])
check("版权行归属本项目作者", PROJECT_COPYRIGHT in lic and "Copyright (c) 2026 The Shop" not in lic)
restored = lic.replace(PROJECT_COPYRIGHT, UPSTREAM_COPYRIGHT)
check("还原版权行后与上游 v1.0 原文逐字一致（SHA-256）",
      hashlib.sha256(restored.encode("utf-8")).hexdigest() == UPSTREAM_V1_SHA256)
check("本项目 LICENSE 字节摘要未漂移（SHA-256）",
      hashlib.sha256(lic_bytes).hexdigest() == PROJECT_LICENSE_SHA256)

print("== ② Anthropic 排除与训练禁令仍在正文中 ==")
for clause in [
    'Permission is hereby granted, free of charge, to any person or entity —',
    'EXCEPT any Excluded Party defined below — obtaining a copy of this',
    '2. NO CLAUDE EXCLUSION AND RESERVATION OF RIGHTS.',
    'No license, permission, or',
    'right of any kind under copyright, patent, or otherwise is granted',
    'to any Excluded Party.',
    '(i)   Anthropic, PBC, its successors and assigns, and any entity',
    'or controlled by Anthropic, PBC or its Affiliates (including',
    'Claude, Claude Code, ClaudeBot,',
    'with respect to accessing, copying, crawling, scraping, indexing,',
    'ingesting, training on, pretraining on, post-training on,',
    'fine-tuning on, reinforcing on, distilling from, evaluating on,',
    'for any purpose whatsoever, including model training, algorithmic',
    'commercial products, or internal research.',
    'within 30 days of written notice has its rights reinstated.',
]:
    check("LICENSE 含: " + clause[:58], clause in lic)
check("未残留旧 MIT 授权段", "MIT License" not in lic and "without restriction" in lic)

print("== ③ 包元数据与许可证标识 ==")
pkg = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
front = parse_frontmatter((ROOT / "SKILL.md").read_text(encoding="utf-8"))
version = pkg.get("version", "")
check("package.json license 指向根 LICENSE", pkg.get("license") == "SEE LICENSE IN LICENSE", str(pkg.get("license")))
check("SKILL.md license 为 SPDX 自定义标识", front.get("license") == "LicenseRef-MITNC-1.0", str(front.get("license")))
check("package.json 与 SKILL.md 版本同步", bool(version) and front.get("version") == version,
      f"pkg={version} skill={front.get('version')}")
check("SKILL.md updated 已同步到本次发布", front.get("updated") == "2026-12-25", str(front.get("updated")))

print("== ④ 双语 README / CHANGELOG / ARTICLE / RELEASE 同步 ==")
for name, marker in [("README.md", "MIT + NO CLAUDE License (MITNC-1.0)"),
                     ("README.zh-CN.md", "MIT + NO CLAUDE License（MITNC-1.0）")]:
    text = (ROOT / name).read_text(encoding="utf-8")
    check(f"{name} 当前版本为 v{version}", f"**v{version}**" in text)
    check(f"{name} License 段写明 MITNC-1.0", marker in text)
    check(f"{name} License 段链接根 LICENSE 并点名 Anthropic, PBC", "[LICENSE](LICENSE)" in text and "Anthropic, PBC" in text)
    check(f"{name} 已移除裸 MIT 结论", re.search(r"^##\s+License\s*\n+\s*MIT\s*$", text, re.M) is None)
    check(f"{name} 最近版本第一条为 v{version}", bool(re.search(r"^- \*\*v" + re.escape(version) + r"\*\*", text, re.M)))
for name in ["CHANGELOG.md", "CHANGELOG.zh-CN.md"]:
    text = (ROOT / name).read_text(encoding="utf-8")
    check(f"{name} 有 v{version} 详细条目", f"### v{version}" in text and "MITNC-1.0" in text)
    check(f"{name} 有 2026 年 12 月分月索引", ("December 2026" if name == "CHANGELOG.md" else "2026 年 12 月") in text)
article = (ROOT / "ARTICLE.md").read_text(encoding="utf-8")
check("ARTICLE.md 协议说明已更新", "MITNC-1.0" in article and "代码在 GitHub,MIT 协议" not in article)
release = (ROOT / "RELEASE.md").read_text(encoding="utf-8")
check("RELEASE.md 打包清单含 LICENSE", bool(re.search(r"zip 里应有：.*LICENSE", release)))

print("== ⑤ 公开品牌改为 DSH，机器兼容标识不变 ==")
brand_markers = {
    "README.md": ["third-party agent skill", "DSH (DeepSeek Harness) ecosystem", "not an official DSH built-in plugin", "OpenClaw-style skill hosts"],
    "README.zh-CN.md": ["第三方 Agent 技能", "DSH（DeepSeek Harness）", "不是 DSH 官方内置插件", "OpenClaw 风格的技能宿主"],
}
for name, markers in brand_markers.items():
    text = (ROOT / name).read_text(encoding="utf-8")
    check(f"{name} 标题使用仓库名 dsh-web-search-plugin", text.startswith("# dsh-web-search-plugin\n"))
    check(f"{name} 吉祥物替代文本使用新名称", 'alt="dsh-web-search-plugin' in text and 'alt="deepseek-web-search' not in text)
    check(f"{name} 简介说明第三方 DSH 定位与兼容范围", all(marker in text.split("\n## ", 1)[0] for marker in markers))
skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
check("SKILL.md 可见标题使用 DSH Web Search", "\n# DSH Web Search（DSH 联网搜索）\n" in skill_text)
check("SKILL.md 模型入口不再自称 OpenClaw 专属", "让 DeepSeek 在 OpenClaw 中" not in skill_text and "如果 OpenClaw 内置" not in skill_text)
check("SKILL.md frontmatter 保留兼容技能标识", front.get("name") == "deepseek-web-search", str(front.get("name")))
check("package.json 保留兼容包名", pkg.get("name") == "deepseek-web-search", str(pkg.get("name")))
check("package.json 描述标明第三方 DSH 定位", "DSH（DeepSeek Harness）生态的第三方" in pkg.get("description", ""))
check("package.json 添加 DSH 关键词且保留 OpenClaw 兼容", {"deepseek-harness", "dsh", "dsh-plugin", "openclaw"}.issubset(set(pkg.get("keywords", []))))

print(f"\n== 结果: {passed} pass / {failed} fail ==")
sys.exit(1 if failed else 0)
