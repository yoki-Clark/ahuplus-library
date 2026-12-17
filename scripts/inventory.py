# -*- coding: utf-8 -*-
"""扫描 raw/ 下的上游资料仓，生成文件级清单、调查摘要与来源声明（只读，不改动原文）。

用法:
    python -I scripts/inventory.py [raw目录] [输出JSON]

输出:
    reports/inventory.json  —— 每个文件的 repo/path/size/sha256/ext/top_dir 等
    reports/SURVEY.md       —— 中文调查摘要

注意:
    - 统计基于 raw/ 当前工作树；.git 目录不参与。
    - 文件大小与 SHA-256 基于当前 raw/ 文件字节计算。
"""
import sys
import os
import json
import hashlib
import collections
import datetime
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PII_PATTERNS = [
    ("简历", "保研/求职简历材料"),
    ("个人陈述", "保研文书模板/范文"),
    ("推荐信", "保研推荐信模板/范文"),
    ("报名表", "报名模板"),
    ("成绩单", "成绩证明模板"),
    ("成绩证明", "成绩证明模板"),
    ("名单", "名单文件（可能含姓名）"),
    ("学号", "文件名含学号占位或实际学号"),
    ("身份证", "可能含身份证号"),
    ("手机号", "可能含手机号"),
    ("护照", "可能含证件号"),
]
NOTICE_PATTERN = re.compile(r'(请勿|不要肆意传播|禁止传播|不得传播|谢谢合作)')
DOC_EXTS = {'.pdf', '.doc', '.docx', '.ppt', '.pptx', '.xls', '.xlsx', '.md', '.txt'}
MAGIC = {
    '.pdf': [b'%PDF'],
    '.docx': [b'PK\x03\x04'], '.pptx': [b'PK\x03\x04'], '.xlsx': [b'PK\x03\x04'], '.zip': [b'PK\x03\x04'],
    '.doc': [b'\xd0\xcf\x11\xe0', b'{\\rtf'],
    '.ppt': [b'\xd0\xcf\x11\xe0'], '.xls': [b'\xd0\xcf\x11\xe0'],
    '.png': [b'\x89PNG'], '.jpg': [b'\xff\xd8'], '.jpeg': [b'\xff\xd8'],
    '.rar': [b'Rar!'], '.7z': [b'7z\xbc\xaf'], '.gz': [b'\x1f\x8b'],
}
COMMON_COURSE_PATTERNS = [
    ('高等数学', r'^高等数学|高数'),
    ('线性代数', r'^线性代数|线代'),
    ('概率论与数理统计', r'概率论|概率统计'),
    ('大学物理', r'大学物理|大物'),
    ('大学英语/四六级', r'大学英语|英语|四六级|CET'),
    ('思政（马原/毛概/习概/史纲/思修）', r'毛概|习概|习思想|马原|史纲|思修|政治|形势与政策|形式与政策'),
    ('军事理论', r'军事理论'),
    ('程序设计/C语言/Python', r'高级语言程序设计|C语言|程序设计基础|Python'),
    ('数据结构', r'数据结构'),
    ('离散数学', r'离散数学'),
    ('电路/模电/数电', r'^电路|模电|数电|数字电路|数字逻辑|线性电子线路|模拟电子'),
    ('操作系统/UNIX', r'操作系统|UNIX'),
    ('计算机网络/网络原理', r'计算机网络|网络原理'),
    ('计算机组成/微机原理/汇编', r'计算机组成|微机原理|汇编|计算机接口技术'),
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            b = f.read(1024 * 1024)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def human(n):
    if n >= 1024 ** 3:
        return f"{n / 1024 ** 3:.2f} GB"
    if n >= 1024 ** 2:
        return f"{n / 1024 ** 2:.1f} MB"
    if n >= 1024:
        return f"{n / 1024:.1f} KB"
    return f"{n} B"


def load_sources():
    p = os.path.join(ROOT, 'sources.json')
    if os.path.exists(p):
        return json.load(open(p, encoding='utf-8'))
    return {"repositories": [], "candidate_repositories_not_pulled": []}


def load_state():
    p = os.path.join(ROOT, 'upstream_state.json')
    if os.path.exists(p):
        try:
            return json.load(open(p, encoding='utf-8'))
        except Exception:
            return {}
    return {}


def main():
    raw_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'raw')
    out_json = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'reports', 'inventory.json')
    out_md = os.path.join(os.path.dirname(out_json), 'SURVEY.md')
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    os.makedirs(os.path.join(ROOT, 'docs'), exist_ok=True)
    sys.stdout.reconfigure(encoding='utf-8')

    sources = load_sources()
    meta_by_dir = {r['dir']: r for r in sources.get('repositories', [])}

    repos = []
    files = []
    quality = {"zero_size": [], "magic_mismatch": [], "lock_files": []}
    warnings = []
    for name in sorted(os.listdir(raw_dir)):
        rdir = os.path.join(raw_dir, name)
        if not os.path.isdir(rdir) or name.startswith('.'):
            continue
        meta = meta_by_dir.get(name, {
            "id": name, "dir": name, "name": name, "owner": "?", "repo": name,
            "branch": "?", "url": "", "license": "未知", "license_status": "unknown",
            "usage_notice": "", "attribution": ""
        })
        # 优先用 upstream_state.json 记录的提交哈希（清理 raw/*/.git 后仍可用）；
        # 没有状态记录时再尝试浅克隆 .git。
        st = (load_state().get('repos') or {}).get(meta.get('id'))
        commit = st.get('commit') if st else None
        commit_date = st.get('commit_date') if st else None
        if not commit:
            try:
                import subprocess
                commit = subprocess.check_output(['git', '-C', rdir, 'rev-parse', 'HEAD'], text=True).strip()
                commit_date = subprocess.check_output(
                    ['git', '-C', rdir, 'log', '-1', '--format=%ad', '--date=iso-strict'], text=True).strip()
            except Exception as e:
                warnings.append(f"{name}: 未在 upstream_state.json 找到提交且读取 git 失败: {e}")
        repo_info = {
            "id": meta["id"], "dir": name, "name": meta["name"], "owner": meta["owner"],
            "repo": meta["repo"], "branch": meta["branch"], "url": meta.get("url", ""),
            "license": meta.get("license", ""), "license_status": meta.get("license_status", ""),
            "usage_notice": meta.get("usage_notice", ""), "attribution": meta.get("attribution", ""),
            "contact": meta.get("contact", ""), "lfs": bool(meta.get("lfs")),
            "commit": commit, "commit_date": commit_date,
        }
        repos.append(repo_info)

        for root, dirs, fnames in os.walk(rdir):
            dirs[:] = [d for d in dirs if d != '.git']
            for fn in fnames:
                full = os.path.join(root, fn)
                rel = os.path.relpath(full, rdir).replace(os.sep, '/')
                size = os.path.getsize(full)
                h = sha256_file(full)
                is_lfs_pointer = False
                if size < 512:
                    try:
                        with open(full, 'rb') as f:
                            head = f.read(64)
                        if head.startswith(b'version https://git-lfs.github.com/spec/v1'):
                            is_lfs_pointer = True
                    except Exception:
                        pass
                ext = os.path.splitext(fn)[1].lower() or '(none)'
                top = rel.split('/')[0] if '/' in rel else '(root)'
                flags = []
                for pat, label in PII_PATTERNS:
                    if pat in rel:
                        flags.append(label)
                if NOTICE_PATTERN.search(rel):
                    flags.append('路径含传播限制提示')
                files.append({
                    "repo": meta["id"], "repo_dir": name, "path": rel, "name": fn,
                    "size": size, "sha256": h, "ext": ext, "top_dir": top,
                    "depth": rel.count('/'), "lfs_pointer": is_lfs_pointer,
                    "is_doc": ext in DOC_EXTS,
                    "flags": sorted(set(flags)),
                })
                if size == 0:
                    quality["zero_size"].append({"repo": meta["id"], "path": rel})
                if fn.startswith('~$'):
                    quality["lock_files"].append({"repo": meta["id"], "path": rel, "size": size})
                if size > 0 and ext in MAGIC:
                    try:
                        with open(full, 'rb') as fh:
                            head = fh.read(8)
                        if not any(head.startswith(m) for m in MAGIC[ext]):
                            quality["magic_mismatch"].append({
                                "repo": meta["id"], "path": rel, "ext": ext, "size": size,
                                "head_hex": head.hex(),
                            })
                    except Exception as e:
                        quality["magic_mismatch"].append({
                            "repo": meta["id"], "path": rel, "ext": ext, "size": size,
                            "head_hex": f"ERR {e}",
                        })

    total = len(files)
    total_size = sum(f['size'] for f in files)
    lfs_ptr = [f for f in files if f['lfs_pointer']]
    doc = [f for f in files if f['is_doc']]
    nondoc = [f for f in files if not f['is_doc']]
    by_repo = {}
    for r in repos:
        rf = [f for f in files if f['repo'] == r['id']]
        by_repo[r['id']] = {
            "name": r['name'], "files": len(rf), "bytes": sum(f['size'] for f in rf),
            "doc_files": sum(1 for f in rf if f['is_doc']),
            "doc_bytes": sum(f['size'] for f in rf if f['is_doc']),
            "nondoc_files": sum(1 for f in rf if not f['is_doc']),
            "nondoc_bytes": sum(f['size'] for f in rf if not f['is_doc']),
            "lfs_pointer_files": sum(1 for f in rf if f['lfs_pointer']),
        }
    by_ext_n = collections.Counter(f['ext'] for f in files)
    by_ext_sz = collections.Counter()
    for f in files:
        by_ext_sz[f['ext']] += f['size']
    by_hash = collections.defaultdict(list)
    for f in files:
        by_hash[f['sha256']].append(f)
    doc_by_hash = collections.defaultdict(list)
    for f in doc:
        doc_by_hash[f['sha256']].append(f)
    dup_groups = [v for v in by_hash.values() if len(v) > 1]
    unique_bytes = sum(v[0]['size'] for v in by_hash.values())
    waste_bytes = total_size - unique_bytes
    doc_unique_bytes = sum(v[0]['size'] for v in doc_by_hash.values())
    doc_waste_bytes = sum(f['size'] for f in doc) - doc_unique_bytes
    cross_repo_groups = [v for v in dup_groups if len({x['repo'] for x in v}) > 1]
    dup_top = sorted(dup_groups, key=lambda v: -(len(v) - 1) * v[0]['size'])[:25]
    flagged = [f for f in files if f['flags']]
    largest = sorted(files, key=lambda f: -f['size'])[:20]
    common_courses = []
    for cname, pat in COMMON_COURSE_PATTERNS:
        hits = [f for f in doc if re.search(pat, f['top_dir'], re.I)]
        common_courses.append({
            "name": cname, "files": len(hits), "bytes": sum(f['size'] for f in hits),
            "repos": sorted({f['repo'] for f in hits}),
        })

    inv = {
        "generated_at": datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
        "raw_dir": raw_dir,
        "repositories": repos,
        "summary": {
            "total_files": total, "total_bytes": total_size,
            "doc_files": len(doc), "doc_bytes": sum(f['size'] for f in doc),
            "nondoc_files": len(nondoc), "nondoc_bytes": sum(f['size'] for f in nondoc),
            "unique_content_bytes": unique_bytes, "duplicate_waste_bytes": waste_bytes,
            "duplicate_groups": len(dup_groups), "files_in_duplicate_groups": sum(len(v) for v in dup_groups),
            "doc_unique_bytes": doc_unique_bytes, "doc_duplicate_waste_bytes": doc_waste_bytes,
            "doc_unique_files": len(doc_by_hash),
            "cross_repo_duplicate_groups": len(cross_repo_groups),
            "lfs_pointer_files": len(lfs_ptr),
            "flagged_files": len(flagged),
        },
        "by_repo": by_repo,
        "by_ext": [{"ext": e, "files": n, "bytes": by_ext_sz[e]} for e, n in by_ext_n.most_common()],
        "duplicate_top": [
            {"size": v[0]['size'], "count": len(v), "sha256": v[0]['sha256'],
             "files": [{"repo": x['repo'], "path": x['path']} for x in v[:10]]}
            for v in dup_top
        ],
        "flagged": [{"repo": f['repo'], "path": f['path'], "flags": f['flags'], "size": f['size']} for f in flagged],
        "largest": [{"repo": f['repo'], "path": f['path'], "size": f['size'], "ext": f['ext']} for f in largest],
        "common_courses": common_courses,
        "quality": quality,
        "warnings": warnings,
        "files": files,
    }
    with open(out_json, 'w', encoding='utf-8') as f:
        json.dump(inv, f, ensure_ascii=False, indent=1)

    # ---------- 生成 SURVEY.md ----------
    L = []
    A = L.append
    A("# 资料库原始数据调查（SURVEY）")
    A("")
    A(f"> 自动生成：{inv['generated_at']}；生成脚本：`scripts/inventory.py`。")
    A("> 本文件只描述 `raw/` 下已拉取的上游快照，不代表最终分类或发布结论。")
    A("")
    A("## 1. 快照总览")
    A("")
    A(f"- 上游仓库：**{len(repos)}** 个；文件总数：**{total}**；总大小：**{human(total_size)}**（{total_size} 字节）。")
    A(f"- 文档类（pdf/doc/docx/ppt/pptx/xls/xlsx/md/txt）：**{len(doc)}** 个、**{human(sum(f['size'] for f in doc))}**；其余（图片/代码/压缩包/数据集等）：**{len(nondoc)}** 个、**{human(sum(f['size'] for f in nondoc))}**。")
    A(f"- 全部文件按 SHA-256 去重后：**{len(by_hash)} 个唯一内容**，合计 **{human(unique_bytes)}**；重复冗余 **{human(waste_bytes)}**（{len(dup_groups)} 组，涉及 {sum(len(v) for v in dup_groups)} 个文件，其中跨仓重复 {len(cross_repo_groups)} 组）。")
    A(f"- 仅文档类去重：**{len(doc_by_hash)} 个唯一内容**，合计 **{human(doc_unique_bytes)}**；重复冗余 **{human(doc_waste_bytes)}**。")
    A(f"- 未拉取的 LFS 指针文件：**{len(lfs_ptr)}** 个（应为 0；ic 仓已执行 `git lfs pull`）。")
    A(f"- 路径命中敏感/提示规则的文件：**{len(flagged)}** 个（仅按文件名匹配，不等于内容一定含个人信息，需人工复核）。")
    A("")
    A("| 仓 | 学院 | GitHub | 分支 | 快照 commit | commit 日期 | 文件数 | 大小 | 文档数 | 文档大小 |")
    A("|---|---|---|---|---|---|---|---:|---:|---:|")
    for r in repos:
        s = by_repo[r['id']]
        A(f"| {r['id']} | {r['name']} | [{r['owner']}/{r['repo']}]({r['url']}) | {r['branch']} | `{r['commit']}` | {r['commit_date']} | {s['files']} | {human(s['bytes'])} | {s['doc_files']} | {human(s['doc_bytes'])} |")
    A("")
    A("## 2. 文件类型分布（前 20）")
    A("")
    A("| 扩展名 | 文件数 | 大小 |")
    A("|---|---:|---:|")
    for row in inv['by_ext'][:20]:
        A(f"| `{row['ext']}` | {row['files']} | {human(row['bytes'])} |")
    A("")
    A("## 3. 各仓顶层目录分布")
    A("")
    for r in repos:
        rows = collections.Counter()
        sz = collections.Counter()
        for f in files:
            if f['repo'] == r['id']:
                rows[f['top_dir']] += 1
                sz[f['top_dir']] += f['size']
        A(f"### [{r['id']}] {r['name']}（{r['owner']}/{r['repo']}）")
        A("")
        A("| 顶层目录/文件 | 文件数 | 大小 |")
        A("|---|---:|---:|")
        for k, n in rows.most_common():
            A(f"| {k} | {n} | {human(sz[k])} |")
        A("")
    A("## 4. 跨仓高频公共课程（按顶层目录名粗匹配，仅文档类）")
    A("")
    A("> 粗匹配只用于判断「哪些课是全校共享、需要合并去重」；最终归属以课程别名表为准。")
    A("")
    A("| 课程 | 文件数 | 大小 | 出现的仓 |")
    A("|---|---:|---:|---|")
    for c in inv['common_courses']:
        A(f"| {c['name']} | {c['files']} | {human(c['bytes'])} | {', '.join(c['repos'])} |")
    A("")
    A("## 5. 体积最大的 20 个文件")
    A("")
    A("| 大小 | 仓 | 路径 |")
    A("|---:|---|---|")
    for f in largest:
        A(f"| {human(f['size'])} | {f['repo']} | {f['path']} |")
    A("")
    A("## 6. 重复内容（按 SHA-256，冗余空间最大的 25 组）")
    A("")
    A("| 份数 | 单份大小 | 冗余大小 | 文件（最多显示 10 份） |")
    A("|---:|---:|---:|---|")
    for g in inv['duplicate_top']:
        names = "<br>".join(f"[{x['repo']}] {x['path']}" for x in g['files'])
        A(f"| {g['count']} | {human(g['size'])} | {human(g['size'] * (g['count'] - 1))} | {names} |")
    A("")
    A("## 7. 敏感路径 / 传播限制提示（按文件名）")
    A("")
    flag_counter = collections.Counter()
    for f in flagged:
        for x in f['flags']:
            flag_counter[x] += 1
    A("| 命中类型 | 文件数 |")
    A("|---|---:|")
    for k, n in flag_counter.most_common():
        A(f"| {k} | {n} |")
    A("")
    A("示例（前 30 条）：")
    A("")
    for f in flagged[:30]:
        A(f"- `[{f['repo']}] {f['path']}` — {'、'.join(f['flags'])}")
    A("")
    A("> ⚠️ 以上只是文件名扫描；文档/表格/PDF 内部可能还含姓名、学号、电话等个人信息，需要进一步人工抽样或内容扫描后才能确定。")
    A("")
    A("## 8. 数据质量初检")
    A("")
    A(f"- 0 字节文件：**{len(quality['zero_size'])}** 个")
    A(f"- Office 锁文件（`~$*`）：**{len(quality['lock_files'])}** 个")
    A(f"- 文件头与扩展名不匹配：**{len(quality['magic_mismatch'])}** 个（含扩展名写错、实际是 RTF/ZIP/OLE 的文档，以及 2 字节的占位 PDF）")
    A("")
    if quality['magic_mismatch']:
        A("| 扩展名 | 仓 | 路径 | 大小 | 文件头 hex |")
        A("|---|---|---|---:|---|")
        for x in quality['magic_mismatch']:
            A(f"| `{x['ext']}` | {x['repo']} | {x['path']} | {x['size']} | `{x['head_hex']}` |")
        A("")
    A("## 9. 来源声明与更新入口")
    A("")
    A("- 每个仓的地址、许可状态、使用限制见根目录 `sources.json` 与各分仓 `NOTICE.md`。")
    A("- 更新上游：`python -I scripts/update_upstream.py`；随后重新运行本脚本刷新调查。")
    A("")
    with open(out_md, 'w', encoding='utf-8') as f:
        f.write("\n".join(L) + "\n")

    print(f"files={total} total={human(total_size)} unique={human(unique_bytes)} dup_groups={len(dup_groups)} "
          f"lfs_ptr={len(lfs_ptr)} flagged={len(flagged)} zero={len(quality['zero_size'])} "
          f"magic_mismatch={len(quality['magic_mismatch'])}")
    print(f"wrote {out_json}, {out_md}")


if __name__ == '__main__':
    main()
