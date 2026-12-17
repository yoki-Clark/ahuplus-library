# -*- coding: utf-8 -*-
"""根据 catalog/catalog.json 生成分门别类的小仓库（repos/<repo-name>/）。

用法:
    python -I scripts/build_repos.py            # 只生成文件夹、README、NOTICE、manifest
    python -I scripts/build_repos.py --git      # 额外对每个小仓 git init + 首次提交
    python -I scripts/build_repos.py --clean    # 清空 repos/ 后重建（默认会覆盖同名仓）

约定:
    - 每个小仓的正文文件从 raw/ 硬链接而来（同盘不额外占空间），不修改原始快照。
    - 每个小仓控制在 MAX_BYTES 以内；超出则自动拆成 -1、-2 … 多个小仓。
    - 每个小仓带 README.md、NOTICE.md、manifest.json；含 GPL 来源的仓额外复制 LICENSE 到 LICENSES/。
    - 权利标记（no_license / copyright_review_book / privacy_review 等）写入 manifest 与 NOTICE，
      不是法律结论，公开推送前仍需人工确认。
"""
import os
import sys
import json
import shutil
import argparse
import datetime
import collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_BYTES = 3 * 1024 * 1024 * 1024   # 每个小仓正文上限 3 GiB
CONTACT_EMAIL = 'ahuplus@ahuplus.online'
MAIN_REPO_URL = 'https://github.com/yoki-Clark/ahuplus-library'
REPO_URL_BASE = 'https://github.com/yoki-Clark/'

# 逻辑分组：每行一个分类组；组内按课程/子目录贪心拆成 <= MAX_BYTES 的小仓
PACK_GROUPS = [
    ('public', '公共课（高等数学、线性代数与概率论、大学物理、英语思政通识、程序设计）', [
        '公共课/高等数学', '公共课/线性代数', '公共课/概率论与数理统计',
        '公共课/大学物理', '公共课/大学英语与四六级', '公共课/思政与军事理论',
        '公共课/通识选修', '公共课/程序设计基础']),
    ('foundation', '学科基础（数据结构、离散数学、操作系统、网络、电路模电数电、计组微机、信号复变制图）', [
        '学科基础/数据结构', '学科基础/离散数学', '学科基础/操作系统', '学科基础/计算机网络',
        '学科基础/电路与模电数电', '学科基础/信号与系统', '学科基础/复变函数与数理方程',
        '学科基础/工程制图', '学科基础/计算机组成与微机原理']),
    ('major-engineering', '学院专业 · 工学（计算机与人工智能 / 电子信息与集成电路 / 互联网与网络空间安全）', [
        '学院专业课/工学/计算机与人工智能', '学院专业课/工学/电子信息与集成电路',
        '学院专业课/工学/互联网与网络空间安全']),
    ('major-science', '学院专业 · 理学（数学与统计 / 物理与光电）', [
        '学院专业课/理学/数学与统计', '学院专业课/理学/物理与光电']),
    ('major-wendian', '学院专业 · 文典学院（单独）', ['学院专业课/文典学院']),
    ('major-sbi', '学院专业 · 石溪学院（单独）', ['学院专业课/石溪学院']),
    ('career', '升学与发展（保研、考研、竞赛、转专业、飞跃手册与经验攻略）', [
        '升学与发展/保研', '升学与发展/考研', '升学与发展/竞赛',
        '升学与发展/转专业', '升学与发展/飞跃手册与经验攻略']),
    ('tools', '工具与模板（模板、脚本、学生手册与培养方案）', [
        '工具与模板/实验报告与课程设计模板', '工具与模板/论文模板',
        '工具与模板/学习脚本与软件', '工具与模板/学生手册与培养方案']),
    ('textbooks-review', '教材与电子书', ['版权待确认/教材与电子书']),
]
OTHER_GROUP = ('other', '其他 / 未分类', [])


def human(n):
    if n >= 1024 ** 3:
        return f'{n/1024**3:.2f} GB'
    if n >= 1024 ** 2:
        return f'{n/1024**2:.1f} MB'
    if n >= 1024:
        return f'{n/1024:.1f} KB'
    return f'{n} B'


def split_list_by_max(items, size_of, max_bytes):
    """把 items 顺序切成每块 <= max_bytes 的若干块。"""
    chunks, cur, cur_sz = [], [], 0
    for it in items:
        s = size_of(it)
        if cur and cur_sz + s > max_bytes:
            chunks.append(cur)
            cur, cur_sz = [], 0
        cur.append(it)
        cur_sz += s
    if cur:
        chunks.append(cur)
    return chunks


def pack_group(materials, max_bytes):
    """组内按课程/子目录分成若干 <= max_bytes 的桶，返回 [ [material,...], ... ]。"""
    by_course = collections.defaultdict(list)
    for m in materials:
        by_course[m['course']].append(m)

    # 先把「课程 > max」拆成子块（按 relpath 第一段再分组，仍有超大单目录再按文件切）
    units = []   # (label, [materials], bytes)
    for course, ms in sorted(by_course.items()):
        total = sum(m['size'] for m in ms)
        if total <= max_bytes:
            units.append((course, sorted(ms, key=lambda x: x['relpath']), total))
            continue
        sub = collections.defaultdict(list)
        for m in ms:
            seg = m['relpath'].split('/')
            key = seg[0] if len(seg) > 1 else '(root)'
            sub[key].append(m)
        for subname, sms in sorted(sub.items()):
            stotal = sum(m['size'] for m in sms)
            sms_sorted = sorted(sms, key=lambda x: (x['relpath'], x['sha256']))
            if stotal <= max_bytes:
                units.append((f'{course}/{subname}', sms_sorted, stotal))
            else:
                for i, chunk in enumerate(split_list_by_max(sms_sorted, lambda x: x['size'], max_bytes), 1):
                    units.append((f'{course}/{subname} #{i}', chunk, sum(x['size'] for x in chunk)))

    # 贪心装箱（按体积从大到小，放入当前最小的可容纳桶）
    units.sort(key=lambda u: (-u[2], u[0]))
    bins = []  # {'items': [...], 'bytes': n, 'units': [names]}
    for name, ms, sz in units:
        placed = False
        for b in bins:
            if b['bytes'] + sz <= max_bytes:
                b['items'].extend(ms)
                b['bytes'] += sz
                b['units'].append(name)
                placed = True
                break
        if not placed:
            bins.append({'items': list(ms), 'bytes': sz, 'units': [name]})
    # 让 part 顺序更稳定：按该桶内第一个分类/课程名排序
    bins.sort(key=lambda b: (min((m['category'], m['course'], m['relpath']) for m in b['items'])))
    return [b['items'] for b in bins]


def build_readme(name, title, mats, categories_in_repo, src_ids, sources_map):
    L = [f'# 安大+学习资料库 · {title}', '']
    L.append(f'> 小仓：`{name}`')
    L.append('')
    L.append('> **免责声明（请先阅读）**')
    L.append('> 本仓是学生自发收集、分类与整理的学习资料合集，**不是安徽大学、各学院或任课教师的官方资料库**，'
             '与学校无隶属或授权关系。所有资料的版权归原作者、任课教师及上游仓库贡献者所有；'
             '本仓仅作学习交流与索引整理，不主张对原始内容的版权，也不用于商业用途。资料仅供个人学习参考，'
             '请遵守学术诚信，勿用于售卖、代写、抄袭等用途。'
             f'**若你是作者或权利人，不希望资料被收录或转载，请联系 `{CONTACT_EMAIL}`（或提交 GitHub Issue），'
             '注明文件名或路径，核实后会尽快删除相关内容（侵删）。**')
    L.append('')
    L.append('## 面向读者')
    L.append('')
    L.append('- **找资料的同学**：可按下方目录直接查找；建议优先访问上游原仓获取并给原作者 Star，'
             '留意课程年份与适用版本。资料仅供复习参考，请遵守学校学术诚信规定。')
    L.append('- **原作者 / 上游维护者**：本仓仅整理公开仓库中已有的资料，并在 `NOTICE.md` 与 `manifest.json` '
             '中保留上游链接、快照 commit 与原路径；如不希望被收录，请按上方方式联系删除或调整。')
    L.append('- **其他访问者**：本仓不是官方渠道，不对资料的准确性、完整性与时效性作保证。')
    L.append('')
    L.append('## 包含内容')
    L.append('')
    L.append(f'- 去重后资料：**{len(mats)}** 个，共 **{human(sum(m["size"] for m in mats))}**')
    L.append(f'- 包含分类：{"、".join(categories_in_repo)}')
    courses = collections.Counter()
    cbytes = collections.Counter()
    for m in mats:
        courses[m['course']] += 1
        cbytes[m['course']] += m['size']
    L.append('- 课程/子目录概况（体积前 20）：')
    L.append('')
    L.append('| 课程/子目录 | 文件数 | 大小 |')
    L.append('|---|---:|---:|')
    for c, n in sorted(courses.items(), key=lambda kv: -cbytes[kv[0]])[:20]:
        L.append(f'| {c} | {n} | {human(cbytes[c])} |')
    if len(courses) > 20:
        L.append(f'| … 其余 {len(courses)-20} 个 | | |')
    L.append('')
    L.append('## 上游来源与致谢')
    L.append('')
    L.append('本仓内容整理自以下公开 GitHub 仓库，感谢各位维护者与贡献者的分享'
             '（快照 commit、完整原仓声明与联系方式见 `NOTICE.md`）：')
    L.append('')
    for sid in sorted(src_ids):
        src = sources_map.get(sid)
        if not src:
            continue
        L.append(f'- **`{sid}` · [{src["owner"]}/{src["repo"]}]({src["url"]})**（{src["name"]}）')
        L.append(f'  - 许可：{src["license"]}')
        L.append(f'  - 原仓说明：{src["usage_notice"]}')
    L.append('')
    L.append('## 版权与免责声明（侵删）')
    L.append('')
    L.append('1. 本仓为个人 / 学习项目整理收集的资料合集，**非官方发布**，不代表安徽大学、各学院、'
             '任课教师或任何上游仓库的立场。')
    L.append('2. 所有资料版权归原作者、任课教师及上游仓库贡献者所有；本仓不主张版权或所有权。')
    L.append('3. 资料仅供个人学习与复习交流，禁止用于商业售卖、代写、抄袭、冒充官方或其他不当用途。')
    L.append('4. 请尊重上游仓库声明（完整内容见 `NOTICE.md`）；如原仓声明与本仓做法冲突，'
             '请以原仓声明为准并联系我们处理。')
    L.append(f'5. **侵权处理（侵删）**：若你是作者或权利人，认为本仓收录的内容侵犯了你的权益或你不希望被转载，'
             f'请发送邮件至 `{CONTACT_EMAIL}` 或在本仓提交 GitHub Issue，提供文件路径 / 名称、原始链接与联系方式；'
             '核实后会尽快删除对应内容或调整展示。')
    L.append('6. 本仓资料来自网络与公开仓库，可能不完整、有错漏或已过时，不构成任何保证。')
    L.append('')
    L.append('## 目录结构与整理方式')
    L.append('')
    L.append('```text')
    L.append(f'{name}/')
    L.append('├─ README.md        # 本文件')
    L.append('├─ NOTICE.md        # 上游来源声明、许可 / 使用限制与整理标记说明')
    L.append('├─ manifest.json    # 逐文件清单（sha256、类型/册别/期次、原路径、上游 commit 与链接）')
    L.append('└─ <分类>/<课程>/<类型目录>/[册别]/[期中期末模拟]/[子目录]/<文件名>')
    L.append('   类型目录：01_教材与参考书 02_课件 03_笔记与复习 04_习题与答案 05_试卷 06_答案与解析')
    L.append('           07_作业与实验 08_代码与项目 09_文书与模板 10_经验与攻略 99_其他')
    L.append('```')
    L.append('')
    L.append('- 按内容 SHA-256 去重：同一内容在多个上游仓库出现时只保留一份，完整来源列表见 `manifest.json` 的 `sources`。')
    L.append('- 目录与文件名做了统一整理；原始路径、上游 commit 与 GitHub 链接记录在 `manifest.json` 中，便于溯源。')
    L.append('- `manifest.json` 中的 `flags` 是整理时按路径 / 文件名等生成的提示（如疑似教材、可能含个人信息、'
             '原仓限制传播等），仅用于排查，不代表授权状态或法律结论；说明见 `NOTICE.md`。')
    L.append('')
    L.append('## 相关')
    L.append('')
    L.append(f'- 本仓是 [安大+学习资料库]({MAIN_REPO_URL}) 的 9 个内容分仓之一；'
             f'总索引、统计与上游清单见主仓的 [catalog/]({MAIN_REPO_URL}/tree/main/catalog) 与 '
             f'[sources.json]({MAIN_REPO_URL}/blob/main/sources.json)。')
    L.append('- 「安大+」App 的资料库页面按课程浏览与搜索这些整理结果。')
    L.append('')
    return '\n'.join(L) + '\n'


def build_notice(src_ids, sources_map, flags_counter, extra_licenses):
    L = ['# 来源声明与致谢（NOTICE）', '']
    L.append('本仓是「安大+学习资料库」的整理分仓，由学生自发收集、分类与去重整理，'
             '**不是安徽大学官方项目**，与学校及各学院无隶属或授权关系。')
    L.append('以下为仓内资料涉及的上游 GitHub 仓库及其原仓声明；原始版权归各仓作者 / 贡献者及其引用的原作者所有。')
    L.append('')
    L.append(f'> 本仓不主张对原始内容的版权，仅作学习交流与索引整理。'
             f'如你是作者或权利人且不希望资料被收录或传播，请联系 `{CONTACT_EMAIL}`（或提交 GitHub Issue），'
             '注明文件名 / 路径，核实后会尽快删除相关内容（侵删）。')
    L.append('')
    for sid in sorted(src_ids):
        src = sources_map.get(sid)
        if not src:
            continue
        L.append(f'## {sid} · {src["name"]} — {src["owner"]}/{src["repo"]}')
        L.append('')
        L.append(f'- 仓库：{src["url"]}')
        L.append(f'- 快照 commit：`{src["commit"]}`（{src["commit_date"]}）')
        L.append(f'- 许可：{src["license"]}')
        L.append(f'- 原仓说明 / 使用限制：{src["usage_notice"]}')
        L.append(f'- 署名：{src["attribution"]}')
        if src.get('contact'):
            L.append(f'- 联系方式（原仓 README）：{src["contact"]}')
        L.append('')
    L.append('## 整理标记说明')
    L.append('')
    L.append('以下标记由整理脚本按路径、文件名与体积等规则生成，只是整理与排查提示，不构成法律意见，'
             '也不代表已获授权或已完成权利清理：')
    L.append('')
    flag_desc = {
        'no_license': '上游未声明统一开源许可（不代表允许或禁止转发）',
        'license_GPL-3.0': '上游仓库声明 GPL-3.0（其他部分版权归各自作者）',
        'copyright_review_book': '疑似教材 / 电子书 / 教辅类资料',
        'privacy_review': '文件名可能涉及个人材料（简历 / 陈述 / 推荐信 / 学号等）；如涉及本人信息请告知删除',
        'teacher_slides_review': '原仓或目录提示为老师课件，请尊重原说明',
        'source_restricted_no_bulk_copy': '石溪学院仓说明不要批量搬运',
        'source_restricted_no_improper_dissemination': '互联网学院仓说明请勿不当传播',
        'source_no_selling_teacher_ppt': '集成电路学院仓禁止出售 / 不接受老师 PPT',
        'source_do_not_redistribute': '物理与光电仓说明请不要广泛外传',
        'path_notice': '路径 / 文件名自带传播限制提示',
        'large_pdf_review': '单个 PDF 体积 ≥ 30 MB（体积提示）',
    }
    for k, v in sorted(flags_counter.items(), key=lambda kv: (-kv[1], kv[0])):
        L.append(f'- `{k}`（{v}）：{flag_desc.get(k, "其他整理标记")}')
    L.append('')
    if extra_licenses:
        L.append('## 许可证原文')
        L.append('')
        for sid, rel in extra_licenses:
            L.append(f'- `{sid}`：见 `{rel}`')
        L.append('')
    L.append('## 侵权处理（侵删）')
    L.append('')
    L.append('如你是作者或权利人，认为本仓内容侵犯了你的权益或你不希望其被转载：')
    L.append('')
    L.append(f'1. 发送邮件至 `{CONTACT_EMAIL}`，或在本仓提交 GitHub Issue；')
    L.append('2. 请注明仓库名、文件路径或名称、原始链接以及身份 / 联系方式；')
    L.append('3. 我们核实后会尽快删除对应文件或整条记录，并在后续整理中排除。')
    L.append('')
    return '\n'.join(L) + '\n'


def build_repos_md(repos_meta, catalog):
    L = ['# 内容分仓清单（REPOS）', '']
    snapshot = str(catalog.get('generated_at') or '')[:10]
    L.append(f'> 整理快照：{snapshot}；每个小仓 ≤ {human(MAX_BYTES)}（正文，按 SHA-256 去重），位于 `repos/<name>/`。')
    L.append('')
    L.append(f'- 小仓数量：**{len(repos_meta)}**')
    L.append(f'- 正文合计：**{human(sum(r["content_bytes"] for r in repos_meta))}**')
    L.append('')
    L.append('| 小仓 | 内容 | 文件数 | 大小 | 分类 |')
    L.append('|---|---|---:|---:|---|')
    for r in repos_meta:
        L.append(f'| [`{r["name"]}`]({REPO_URL_BASE}{r["name"]}) | {r["title"]} | {r["file_count"]} | {human(r["content_bytes"])} | {"、".join(c.split("/")[-1] for c in r["categories"])} |')
    L.append('')
    L.append('## 说明')
    L.append('')
    L.append('- 每个小仓的 `README.md` 说明内容、面向读者与免责声明；`NOTICE.md` 列出上游来源声明与整理标记；`manifest.json` 逐文件带 `flags`。')
    L.append('- 本资料库是学生自发整理收集，不是安徽大学官方资料库；版权归原作者所有，如权利人希望撤下资料，请联系 `ahuplus@ahuplus.online`（侵删）。')
    L.append('- GPL 来源（文典学院、电院实验报告模板）已在各仓 `LICENSES/` 保留许可原文。')
    return '\n'.join(L) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--git', action='store_true', help='对每个小仓执行 git init + 首次提交')
    ap.add_argument('--clean', action='store_true', help='清空 repos/ 后重建')
    ap.add_argument('--docs-only', action='store_true', help='只重新生成各小仓 README/NOTICE 与 catalog/REPOS.md，不改动资料文件')
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')

    catalog = json.load(open(os.path.join(ROOT, 'catalog', 'catalog.json'), encoding='utf-8'))
    sources_doc = json.load(open(os.path.join(ROOT, 'sources.json'), encoding='utf-8'))
    inv = json.load(open(os.path.join(ROOT, 'reports', 'inventory.json'), encoding='utf-8'))
    dir_by_id = {r['id']: r['dir'] for r in inv['repositories']}
    commit_by_id = {r['id']: r['commit'] for r in inv['repositories']}
    sources_map = {}
    for r in sources_doc['repositories']:
        rr = dict(r)
        rr['commit'] = commit_by_id.get(r['id'], '')
        rr['commit_date'] = next((x.get('commit_date') for x in inv['repositories'] if x['id'] == r['id']), '')
        sources_map[r['id']] = rr

    if args.docs_only:
        repos_root = os.path.join(ROOT, 'repos')
        recon = []
        for name in sorted(os.listdir(repos_root)):
            rdir = os.path.join(repos_root, name)
            mpath = os.path.join(rdir, 'manifest.json')
            if not os.path.isfile(mpath):
                continue
            manifest = json.load(open(mpath, encoding='utf-8'))
            mats = manifest['materials']
            src_ids = set(manifest.get('sources') or [])
            for m in mats:
                for src in m.get('sources') or []:
                    src_ids.add(src['repo'])
            flags_counter = collections.Counter(manifest.get('flags') or {})
            extra_licenses = []
            for sid, licfile in [('wendian', 'LICENSE'), ('report_tpl', 'LICENSE')]:
                lrel = f'LICENSES/{sid}-{licfile}.txt'
                if sid in src_ids and os.path.exists(os.path.join(rdir, lrel.replace('/', os.sep))):
                    extra_licenses.append((sid, lrel))
            with open(os.path.join(rdir, 'README.md'), 'w', encoding='utf-8', newline='\n') as f:
                f.write(build_readme(name, manifest['title'], mats, manifest['categories'], src_ids, sources_map))
            with open(os.path.join(rdir, 'NOTICE.md'), 'w', encoding='utf-8', newline='\n') as f:
                f.write(build_notice(src_ids, sources_map, flags_counter, extra_licenses))
            recon.append({
                'name': name,
                'title': manifest['title'],
                'path': f'repos/{name}',
                'categories': manifest['categories'],
                'file_count': manifest['file_count'],
                'content_bytes': manifest['content_bytes'],
                'flags': manifest.get('flags') or {},
                'sources': sorted(src_ids),
                'git_commit': None,
            })
            print(f'docs updated: {name}')
        repos_json_path = os.path.join(ROOT, 'catalog', 'repos.json')
        old_commits = {}
        if os.path.isfile(repos_json_path):
            try:
                old = json.load(open(repos_json_path, encoding='utf-8'))
                old_commits = {r.get('name'): r.get('git_commit') for r in old.get('repos', [])}
            except Exception:
                pass
        for r in recon:
            r['git_commit'] = old_commits.get(r['name'])
        with open(repos_json_path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump({'schema_version': 1,
                       'generated_at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
                       'max_bytes_per_repo': MAX_BYTES,
                       'count': len(recon), 'repos': recon},
                      f, ensure_ascii=False, indent=1)
        with open(os.path.join(ROOT, 'catalog', 'REPOS.md'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(build_repos_md(recon, catalog))
        print(f'TOTAL repos={len(recon)} bytes={sum(r["content_bytes"] for r in recon)}')
        return
    repos_root = os.path.join(ROOT, 'repos')
    if args.clean and os.path.isdir(repos_root):
        shutil.rmtree(repos_root)
    os.makedirs(repos_root, exist_ok=True)

    # 按分组分配分类
    assigned = set()
    group_cats = []
    for slug, title, cats in PACK_GROUPS:
        group_cats.append((slug, title, set(cats)))
        assigned.update(cats)
    leftover = sorted({m['category'] for m in catalog['materials']} - assigned)
    if leftover:
        group_cats.append((OTHER_GROUP[0], OTHER_GROUP[1], set(leftover)))

    repos_meta = []
    for slug, title, cats in group_cats:
        mats = [m for m in catalog['materials'] if m['category'] in cats]
        if not mats:
            continue
        parts = pack_group(mats, MAX_BYTES)
        total = len(parts)
        for idx, part_mats in enumerate(parts, 1):
            name = f'ahu-materials-{slug}' if total == 1 else f'ahu-materials-{slug}-{idx}'
            rdir = os.path.join(repos_root, name)
            if os.path.isdir(rdir):
                shutil.rmtree(rdir)
            os.makedirs(rdir, exist_ok=True)
            used = set()
            out_entries = []
            src_ids = set()
            flags_counter = collections.Counter()
            categories_in_repo = sorted({m['category'] for m in part_mats})
            for m in sorted(part_mats, key=lambda x: (x['category'], x['course'], x.get('out_path', ''), x['sha256'])):
                cat = m['category']
                course = m['course']
                rel = m['relpath']
                out_rel = m.get('out_path')
                if not out_rel:
                    if cat.split('/')[-1] == course:
                        out_rel = f'{cat}/{rel}'
                    else:
                        out_rel = f'{cat}/{course}/{rel}'
                if out_rel in used:
                    stem, ext = os.path.splitext(out_rel)
                    i = 2
                    while f'{stem}__{i}{ext}' in used:
                        i += 1
                    out_rel = f'{stem}__{i}{ext}'
                used.add(out_rel)

                prim = m.get('primary_source') or m['sources'][0]
                src_id = prim['repo']
                src_ids.add(src_id)
                src_file = os.path.join(ROOT, 'raw', dir_by_id[src_id], prim['path'].replace('/', os.sep))
                dst_file = os.path.join(rdir, out_rel.replace('/', os.sep))
                os.makedirs(os.path.dirname(dst_file), exist_ok=True)
                if not os.path.exists(src_file):
                    raise FileNotFoundError(src_file)
                try:
                    os.link(src_file, dst_file)
                except OSError:
                    shutil.copy2(src_file, dst_file)
                for f in m['flags']:
                    flags_counter[f] += 1
                for s in m['sources']:
                    src_ids.add(s['repo'])
                ent = {
                    'id': m['id'],
                    'title': m['title'],
                    'category': cat,
                    'course': course,
                    'path': out_rel,
                    'type': m.get('type', ''),
                    'volume': m.get('volume', ''),
                    'period': m.get('period', ''),
                    'year': m.get('year', ''),
                    'dedupe_key': m.get('dedupe_key', ''),
                    'size': m['size'],
                    'sha256': m['sha256'],
                    'ext': m['ext'],
                    'flags': m['flags'],
                    'sources': m['sources'],
                    'primary_source': prim,
                }
                out_entries.append(ent)

            # 许可证原文件（GPL 来源）
            extra_licenses = []
            for sid, licfile in [('wendian', 'LICENSE'), ('report_tpl', 'LICENSE')]:
                if sid in src_ids:
                    p = os.path.join(ROOT, 'raw', dir_by_id[sid], licfile)
                    if os.path.exists(p):
                        lrel = f'LICENSES/{sid}-{licfile}.txt'
                        lpath = os.path.join(rdir, lrel.replace('/', os.sep))
                        os.makedirs(os.path.dirname(lpath), exist_ok=True)
                        shutil.copy2(p, lpath)
                        extra_licenses.append((sid, lrel))

            manifest = {
                'schema_version': 1,
                'repo_name': name,
                'title': title + (f'（第 {idx}/{total} 部分）' if total > 1 else ''),
                'generated_at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
                'content_bytes': sum(m['size'] for m in part_mats),
                'file_count': len(part_mats),
                'categories': categories_in_repo,
                'flags': dict(sorted(flags_counter.items())),
                'sources': sorted(src_ids),
                'materials': out_entries,
            }
            with open(os.path.join(rdir, 'manifest.json'), 'w', encoding='utf-8') as f:
                json.dump(manifest, f, ensure_ascii=False, indent=1)
            full_title = title + (f'（第 {idx}/{total} 部分）' if total > 1 else '')
            with open(os.path.join(rdir, 'README.md'), 'w', encoding='utf-8', newline='\n') as f:
                f.write(build_readme(name, full_title, part_mats, categories_in_repo, src_ids, sources_map))
            with open(os.path.join(rdir, 'NOTICE.md'), 'w', encoding='utf-8', newline='\n') as f:
                f.write(build_notice(src_ids, sources_map, flags_counter, extra_licenses))

            repo_info = {
                'name': name,
                'title': title + (f'（第 {idx}/{total} 部分）' if total > 1 else ''),
                'path': f'repos/{name}',
                'categories': categories_in_repo,
                'file_count': len(part_mats),
                'content_bytes': manifest['content_bytes'],
                'flags': manifest['flags'],
                'sources': sorted(src_ids),
                'git_commit': None,
            }
            repos_meta.append(repo_info)
            print(f'{name}: {len(part_mats)} files, {human(manifest["content_bytes"])}, '
                  f'sources={sorted(src_ids)} flags={dict(flags_counter)}')

    # 全局 repos.json / REPOS.md
    if args.git:
        sys.path.insert(0, os.path.join(ROOT, 'scripts'))
        for r in repos_meta:
            rdir = os.path.join(ROOT, 'repos', r['name'])
            subprocess = __import__('subprocess')
            env = dict(os.environ)
            def g(*a, check=True):
                p = subprocess.run(['git', '-C', rdir, *a], text=True, encoding='utf-8',
                                   errors='replace', stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
                if check and p.returncode != 0:
                    raise RuntimeError(f'git {" ".join(a)} failed in {rdir}: {p.stdout}')
                return p.stdout
            if not os.path.isdir(os.path.join(rdir, '.git')):
                g('init', '-b', 'main')
            g('config', 'core.longpaths', 'true')
            g('config', 'core.autocrlf', 'false')
            g('config', 'core.eol', 'lf')
            g('add', '-A')
            head = subprocess.run(['git', '-C', rdir, 'rev-parse', '--verify', 'HEAD'],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if head.returncode != 0:
                g('commit', '-m', f'docs: 整理 {r["title"]} 学习资料')
            r['git_commit'] = g('rev-parse', 'HEAD').strip()

    with open(os.path.join(ROOT, 'catalog', 'repos.json'), 'w', encoding='utf-8') as f:
        json.dump({'schema_version': 1,
                   'generated_at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
                   'max_bytes_per_repo': MAX_BYTES,
                   'count': len(repos_meta), 'repos': repos_meta},
                  f, ensure_ascii=False, indent=1)
    # REPOS.md
    with open(os.path.join(ROOT, 'catalog', 'REPOS.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(build_repos_md(repos_meta, catalog))
    print(f'TOTAL repos={len(repos_meta)} bytes={sum(r["content_bytes"] for r in repos_meta)}')


if __name__ == '__main__':
    main()
