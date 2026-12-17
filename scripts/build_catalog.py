# -*- coding: utf-8 -*-
"""把 reports/inventory.json 整理成去重后的资料目录（catalog）。

用法:
    python -I scripts/build_catalog.py

输入:
    reports/inventory.json（先运行 scripts/inventory.py）
    sources.json
输出:
    catalog/catalog.json        —— 去重后的全部资料条目（含分类、来源列表、权利标记）
    catalog/excluded.json       —— 被清洗掉的垃圾/缓存/非资料文件
    catalog/category_stats.md   —— 各分类/课程的数量与体积（用于决定小仓拆分）
    catalog/course_aliases.json —— 分类与课程别名规则（由本脚本导出，便于核对）
"""
import os
import re
import sys
import json
import datetime
import collections
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------- 分类规则（可直接修改本文件，改完重新运行） ----------

PUBLIC = '公共课'
FOUND = '学科基础'
MAJOR = '学院专业课'
CAREER = '升学与发展'
TOOLS = '工具与模板'
RIGHTS = '版权待确认'
OTHER = '其他'

CAT_MATH = f'{PUBLIC}/高等数学'
CAT_LINEAR = f'{PUBLIC}/线性代数'
CAT_PROB = f'{PUBLIC}/概率论与数理统计'
CAT_PHYSICS = f'{PUBLIC}/大学物理'
CAT_ENGLISH = f'{PUBLIC}/大学英语与四六级'
CAT_POLITICS = f'{PUBLIC}/思政与军事理论'
CAT_PROG = f'{PUBLIC}/程序设计基础'
CAT_ELECTIVE = f'{PUBLIC}/通识选修'

CAT_DS = f'{FOUND}/数据结构'
CAT_DM = f'{FOUND}/离散数学'
CAT_CIRCUIT = f'{FOUND}/电路与模电数电'
CAT_COMPUTER_ORG = f'{FOUND}/计算机组成与微机原理'
CAT_OS = f'{FOUND}/操作系统'
CAT_NET = f'{FOUND}/计算机网络'
CAT_SIGNAL = f'{FOUND}/信号与系统'
CAT_COMPLEX = f'{FOUND}/复变函数与数理方程'
CAT_DRAWING = f'{FOUND}/工程制图'

CAT_CSAI = f'{MAJOR}/工学/计算机与人工智能'
CAT_ELEC = f'{MAJOR}/工学/电子信息与集成电路'
CAT_NETSEC = f'{MAJOR}/工学/互联网与网络空间安全'
CAT_SBI = f'{MAJOR}/石溪学院'
CAT_MATH_MAJOR = f'{MAJOR}/理学/数学与统计'
CAT_PHYS_MAJOR = f'{MAJOR}/理学/物理与光电'
CAT_WENDIAN = f'{MAJOR}/文典学院'
CAT_OTHER_DEPT = f'{MAJOR}/其他院系课程'

CAT_BAOYAN = f'{CAREER}/保研'
CAT_KAOYAN = f'{CAREER}/考研'
CAT_COMPETITION = f'{CAREER}/竞赛'
CAT_TRANSFER = f'{CAREER}/转专业'
CAT_LEAP = f'{CAREER}/飞跃手册与经验攻略'

CAT_TPL_REPORT = f'{TOOLS}/实验报告与课程设计模板'
CAT_TPL_THESIS = f'{TOOLS}/论文模板'
CAT_SCRIPT = f'{TOOLS}/学习脚本与软件'
CAT_HANDBOOK = f'{TOOLS}/学生手册与培养方案'

CAT_TEXTBOOK = f'{RIGHTS}/教材与电子书'
CAT_MISC = f'{OTHER}/零散资料'

# 垃圾/缓存/IDE/构建产物排除规则（glob 片段）
EXCLUDE_PATH_SUBSTRINGS = [
    '/.metadata/', '/.settings/', '/.idea/', '/.vscode/', '/.plugins/', '/.ipynb_checkpoints/',
    '/__pycache__/', '/node_modules/', '/.svn/', '/.hg/', '/.git/',
    '/Debug/', '/Release/', '/bin/', '/obj/', '/build/', '/target/',
    '/.metadata', '/.classpath', '/.project',
]
EXCLUDE_EXTS = {
    '.class', '.o', '.obj', '.pdb', '.ilk', '.tlog', '.log', '.prefs', '.index', '.cache',
    '.pyc', '.pyo', '.aux', '.bbl', '.blg', '.fls', '.fdb_latexmk', '.synctex.gz', '.tmp',
    '.DS_Store', '.lock', '.url',
}
EXCLUDE_NAMES = {'Thumbs.db', '.DS_Store'}
EXCLUDE_REPO_SPECIFIC = [
    ('ai', 'image/'),                        # README gif
    ('internet', "You don't need to read this directory 0w0/"),
    ('kaoyan', 'v2ray/'),
]
ROOT_SKIP_NAMES = {
    'README.md', 'LICENSE', 'LICENCE', 'COPYING', 'CONTRIBUTING.md',
    '.gitignore', '.gitattributes', 'FigureBest_licence.md', '使用说明.md', '关于项目撞车.md',
}
SBI_INFRA_PREFIXES = ('scripts/', 'site/', 'data/', '.github/', 'curricula/')
SBI_PUBLIC_CODES = {
    'YJ40203': (CAT_DS, '数据结构'),
    'ZJ40205': (CAT_DM, '离散数学'),
    'ZH40202': (CAT_OS, '操作系统'),
    'ZH40207': (CAT_COMPUTER_ORG, '计算机组成原理'),
    'YJ40208': (CAT_NET, '计算机网络'),
    'ZJ40311': (CAT_PHYSICS, '大学物理A'),
    'ZJ40313': (CAT_PHYSICS, '大学物理实验A'),
    'ZJ40202': (CAT_CIRCUIT, '数字逻辑'),
    'YJ40112': (CAT_PROB, '概率论与数理统计'),
    'YJ40201': (CAT_PROG, '程序设计基础'),
    'YJ40204': (CAT_PROG, '高级语言程序设计'),
    'YJ40205': (CAT_PROG, '信息技术基础'),
    'GG61015': (CAT_POLITICS, '马克思主义基本原理'),
    'GG61115': (CAT_POLITICS, '毛泽东思想和中国特色社会主义理论体系概论'),
    'GG61116': (CAT_POLITICS, '习近平新时代中国特色社会主义思想概论（上）'),
    'GG61117': (CAT_POLITICS, '习近平新时代中国特色社会主义思想概论（下）'),
    'GG61112': (CAT_POLITICS, '中国近现代史纲要'),
    'GG64001': (CAT_POLITICS, '军事理论'),
}
SBI_ELECTIVES = {
    'TX48402-大学艺术': '大学艺术',
    'TX43405-社会心理学导论': '社会心理学导论',
    'TX41401-中文写作': '中文写作',
    'TX42403-世界中世纪史': '世界中世纪史',
}
SBI_ELECTIVE_NAMES = {'大学艺术', '社会心理学导论', '中文写作', '世界中世纪史'}


def strip_note(s):
    """去掉顶层目录结尾的括注，如 '物理光学（必修 大二下）' -> '物理光学'。"""
    return re.sub(r'[（(][^（()）]*[）)]\s*$', '', s).strip()


def rest_of(path):
    parts = path.split('/')
    return '/'.join(parts[1:]) if len(parts) > 1 else parts[0]


def classify(repo, path):
    """返回 (category, course, relpath) 或 None（表示非资料/应排除）。"""
    parts = path.split('/')
    top = parts[0]
    rest = '/'.join(parts[1:]) if len(parts) > 1 else parts[-1]
    filename = parts[-1]

    # 统一的脏文件排除
    if filename in EXCLUDE_NAMES or filename.startswith('~$'):
        return None
    ext = os.path.splitext(filename)[1].lower()
    if ext in EXCLUDE_EXTS or filename.lower().endswith('.synctex.gz'):
        return None
    lowpath = '/' + path + '/'
    if any(x in lowpath for x in EXCLUDE_PATH_SUBSTRINGS):
        return None
    for rid, prefix in EXCLUDE_REPO_SPECIFIC:
        if repo == rid and path.startswith(prefix):
            return None

    def M(cat, course, rel=None):
        return (cat, course, rel if rel is not None else rest)

    # ---------- cs (TenMoons) ----------
    if repo == 'cs':
        if len(parts) == 1:
            return None  # README.md
        if top == '夏令营&预推免材料':
            return M(CAT_BAOYAN, '保研材料')
        if top == '考研 408真题 2009-2021':
            return M(CAT_KAOYAN, '408 真题')
        if top == '各级培养方案（参考）':
            return M(CAT_HANDBOOK, '培养方案')
        if top == '政治':
            return M(CAT_POLITICS, '思政综合', '政治/' + rest)
        if top == '军事理论':
            return M(CAT_POLITICS, '军事理论')
        if top == '大学英语':
            return M(CAT_ENGLISH, '大学英语')
        if top == 'MATLAB':
            return M(CAT_SCRIPT, 'MATLAB')
        if top == '操作系统实验':
            return M(CAT_OS, '操作系统', '操作系统实验/' + rest)
        if top == '操作系统':
            return M(CAT_OS, '操作系统')
        if top == '计算机接口技术（微机原理）':
            return M(CAT_COMPUTER_ORG, '微机原理')
        if top == '汇编语言程序设计':
            return M(CAT_COMPUTER_ORG, '汇编语言')
        if top == '计算机组成原理':
            return M(CAT_COMPUTER_ORG, '计算机组成原理')
        if top == '数字逻辑':
            return M(CAT_CIRCUIT, '数字逻辑')
        if top == '高级语言程序设计':
            return M(CAT_PROG, '高级语言程序设计')
        if top == '面向对象程序设计':
            return M(CAT_PROG, '面向对象程序设计')
        if top == '离散数学':
            return M(CAT_DM, '离散数学')
        if top == '数据结构':
            return M(CAT_DS, '数据结构')
        if top == '概率论与数理统计':
            return M(CAT_PROB, '概率论与数理统计')
        if top == '高等数学':
            return M(CAT_MATH, '高等数学')
        if top == '大学物理':
            return M(CAT_PHYSICS, '大学物理')
        if top == '线性代数':
            return M(CAT_LINEAR, '线性代数')
        if top == '网络原理':
            return M(CAT_NET, '计算机网络')
        if top == '数字图像处理':
            return M(CAT_CSAI, '数字图像处理')
        if top == '人工智能':
            return M(CAT_CSAI, '人工智能')
        if top == '程序设计与算法综合训练':
            return M(CAT_CSAI, '程序设计与算法综合训练')
        if top in ('软件设计与体系结构', '编译原理', '大数据技术实践', '离散时间序列分析',
                   '深度学习', '计算机视觉', '计算机图形学', '数据库原理',
                   '系统硬件综合训练', '人机交互的软件工程方法', '软件工程综合实践',
                   '软件工程', '软件需求分析', '软件构造'):
            return M(CAT_CSAI, top)
        return M(CAT_CSAI, top)

    # ---------- ai ----------
    if repo == 'ai':
        if len(parts) == 1:
            return None
        if top == '高等数学':
            return M(CAT_MATH, '高等数学')
        if top == '大学物理':
            return M(CAT_PHYSICS, '大学物理')
        if top == '概率论':
            return M(CAT_PROB, '概率论与数理统计')
        if top == '线性代数':
            return M(CAT_LINEAR, '线性代数')
        if top == 'C语言':
            return M(CAT_PROG, 'C语言')
        if top == '毛概 习概 马原':
            return M(CAT_POLITICS, '思政综合', '毛概 习概 马原/' + rest)
        if top == '军事理论':
            return M(CAT_POLITICS, '军事理论')
        if top == '离散数学':
            return M(CAT_DM, '离散数学')
        if top == '数据结构':
            return M(CAT_DS, '数据结构')
        if top == '操作系统':
            return M(CAT_OS, '操作系统')
        if top == '计算机网络':
            return M(CAT_NET, '计算机网络')
        if top == '计算机组成原理':
            return M(CAT_COMPUTER_ORG, '计算机组成原理')
        if top == '微机原理':
            return M(CAT_COMPUTER_ORG, '微机原理')
        if top == '微机原理与嵌入式系统课程设计':
            return M(CAT_COMPUTER_ORG, '微机原理', '微机原理与嵌入式系统课程设计/' + rest)
        if top == '数字电路':
            return M(CAT_CIRCUIT, '数字电子技术')
        if top == '电路与模电':
            return M(CAT_CIRCUIT, '电路与模拟电子技术')
        if top == '汇编语言':
            return M(CAT_COMPUTER_ORG, '汇编语言')
        if top == '复变函数':
            return M(CAT_COMPLEX, '复变函数')
        if top == '工程制图':
            return M(CAT_DRAWING, '工程制图')
        if top == '信号与系统':
            return M(CAT_SIGNAL, '信号与系统')
        if top == '学生手册':
            return M(CAT_HANDBOOK, '学生手册')
        if top == '杂项':
            if rest.startswith('人工智能学院实验报告模板'):
                return M(CAT_TPL_REPORT, '实验报告模板', '人工智能学院/' + rest)
            if '毕业论文' in rest:
                return M(CAT_TPL_THESIS, '本科毕业论文模板', '人工智能学院/' + rest)
            if '学生生存手册' in rest:
                return M(CAT_LEAP, '经验分享', rest)
            return M(CAT_SCRIPT, '学习工具与教程', rest)
        if top == '专业选修课':
            if len(parts) < 3:
                return None  # 专业选修课/README.md
            sub = parts[1]
            sub_rest = '/'.join(parts[2:])
            if sub == 'NNDL(神经网络与深度学习)':
                sub = '神经网络与深度学习'
            return (CAT_CSAI, sub, sub_rest)
        if top == '数字图像处理':
            return M(CAT_CSAI, '数字图像处理')
        # 其余 AI 学院课程
        return M(CAT_CSAI, top)

    # ---------- ic ----------
    if repo == 'ic':
        if len(parts) == 1:
            if filename in ('佳课宝典.pdf', '小猪想逃离内卷.pdf'):
                return M(CAT_ELEC, '集成电路学院资料', filename)
            if filename == '找电子书.md':
                return M(CAT_SCRIPT, '学习工具与教程', filename)
            return None
        if top == '安大课本电子书':
            return M(CAT_TEXTBOOK, '安大课本电子书', rest)
        if top == '模电四大圣经':
            return M(CAT_TEXTBOOK, '模电四大圣经', rest)
        if top == 'SEU-ic考研资料':
            return M(CAT_KAOYAN, 'SEU-ic考研资料', rest)
        if top == '数学建模':
            return M(CAT_COMPETITION, '数学建模', rest)
        if top == '2024数维杯国际赛':
            return M(CAT_COMPETITION, '数维杯', rest)
        if top == '美赛':
            return M(CAT_COMPETITION, '美赛', rest)
        if top == '转专业资料':
            return M(CAT_TRANSFER, '转专业资料', rest)
        if top == '学生手册':
            return M(CAT_HANDBOOK, '学生手册', rest)
        if top in ('利用python获取平时分', '利用Python脚本计算安大教务系统GPA', '将PPT转成PDF脚本'):
            return M(CAT_SCRIPT, top, rest)
        if top in ('高等数学',):
            return M(CAT_MATH, '高等数学')
        if top == '大学物理':
            return M(CAT_PHYSICS, '大学物理')
        if top == '概率论与数理统计':
            return M(CAT_PROB, '概率论与数理统计')
        if top == '线性代数':
            return M(CAT_LINEAR, '线性代数')
        if top == '大学英语':
            return M(CAT_ENGLISH, '大学英语')
        if top == '高级语言程序设计':
            return M(CAT_PROG, '高级语言程序设计')
        if top == '离散数学':
            return M(CAT_DM, '离散数学')
        if top in ('毛概习概', '习思想', '毛概', '形式与政策'):
            return M(CAT_POLITICS, '思政综合', top + '/' + rest)
        if top in ('知识产权法', '绘画赏析与启智疗愈', '音乐鉴赏', '民歌鉴赏'):
            return M(CAT_ELECTIVE, top)
        if top == '电路':
            return M(CAT_CIRCUIT, '电路')
        if top == '模电':
            return M(CAT_CIRCUIT, '模拟电子技术')
        if top == '数电':
            return M(CAT_CIRCUIT, '数字电子技术')
        if top == '电路-模电-大物实验':
            return M(CAT_CIRCUIT, '电路模电大物实验')
        if top == '复变函数与数理方程':
            return M(CAT_COMPLEX, '复变函数与数理方程')
        if top == '信号与系统':
            return M(CAT_SIGNAL, '信号与系统')
        if top == '算法分析与设计':
            return M(CAT_CSAI, '算法分析与设计')
        if top in ('半导体器件物理', '半导体物理', '半导体制造工艺', '半导体器件课设',
                   '晶体学基础', '单片机原理', '硬件描述语言与FPGA应用', '线性电子线路',
                   '通信电子线路', '电磁场与电磁波'):
            return M(CAT_ELEC, top)
        if top == '专业英语':
            return M(CAT_ELEC, '专业英语')
        return M(CAT_ELEC, top)

    # ---------- ee ----------
    if repo == 'ee':
        if len(parts) == 1:
            return None
        if top == '高等数学':
            return M(CAT_MATH, '高等数学')
        if top == '大学物理':
            return M(CAT_PHYSICS, '大学物理')
        if top == '概率论':
            return M(CAT_PROB, '概率论与数理统计')
        if top == '线性代数':
            return M(CAT_LINEAR, '线性代数')
        if top == '习概':
            return M(CAT_POLITICS, '思政综合', '习概/' + rest)
        if top == '毛概':
            return M(CAT_POLITICS, '思政综合', '毛概/' + rest)
        if top == '离散数学':
            return M(CAT_DM, '离散数学')
        if top == '微机原理':
            return M(CAT_COMPUTER_ORG, '微机原理')
        if top == '工程制图':
            return M(CAT_DRAWING, '工程制图')
        if top == '电路':
            return M(CAT_CIRCUIT, '电路')
        if top == '数电':
            return M(CAT_CIRCUIT, '数字电子技术')
        if top == '复变函数':
            return M(CAT_COMPLEX, '复变函数')
        if top == '信号与系统':
            return M(CAT_SIGNAL, '信号与系统')
        if top == '数字图像处理':
            return M(CAT_CSAI, '数字图像处理')
        if top in ('通信原理', 'DSP实验', 'DSP', '电磁场与电磁波', '线性电子线路',
                   '电子线路实验', 'FPGA', '通信电子线路', '通信原理', '信息论',
                   '微波技术', '专业英语'):
            return M(CAT_ELEC, top)
        return M(CAT_ELEC, top)

    # ---------- internet ----------
    if repo == 'internet':
        if len(parts) == 1:
            return None
        if top.startswith('高等数学A'):
            return M(CAT_MATH, '高等数学', top + '/' + rest)
        if top == '线性代数':
            return M(CAT_LINEAR, '线性代数')
        if top == '概率论和数理统计':
            return M(CAT_PROB, '概率论与数理统计')
        if top.startswith('大学物理'):
            return M(CAT_PHYSICS, '大学物理', top + '/' + rest)
        if top == '军事理论':
            return M(CAT_POLITICS, '军事理论')
        if top.startswith('高级语言程序设计'):
            return M(CAT_PROG, '高级语言程序设计')
        if top == 'Python课件':
            return M(CAT_PROG, 'Python', 'Python课件/' + rest)
        if top == '互联网学院Python选修课教材':
            return M(CAT_TEXTBOOK, 'Python选修课教材', rest)
        if top == '离散数学':
            return M(CAT_DM, '离散数学')
        if top == '数据结构':
            return M(CAT_DS, '数据结构')
        if top.startswith('计算机组成原理'):
            return M(CAT_COMPUTER_ORG, '计算机组成原理')
        if top == '计算机网络':
            return M(CAT_NET, '计算机网络')
        if top == '计算机网络实验':
            return M(CAT_NET, '计算机网络', '计算机网络实验/' + rest)
        if top.startswith('数字逻辑'):
            return M(CAT_CIRCUIT, '数字逻辑')
        if top in ('电路与模拟电子技术', '电路·模拟电子技术实验'):
            return M(CAT_CIRCUIT, '电路与模拟电子技术', top + '/' + rest)
        if top in ('《软件工程》', '人工智能', '自然语言处理'):
            course = top.strip('《》')
            return M(CAT_CSAI, course)
        if top.startswith('信息安全数学基础'):
            return M(CAT_NETSEC, '信息安全数学基础')
        if top.startswith('Web程序设计'):
            return M(CAT_NETSEC, 'Web程序设计')
        if top.startswith('UNIX网络编程'):
            return M(CAT_NETSEC, 'UNIX网络编程')
        if top in ('可信计算理论', '网络安全技术', 'Linux'):
            return M(CAT_NETSEC, top)
        if top == '学校文件':
            return M(CAT_HANDBOOK, '学校文件', rest)
        if top == '毕业论文':
            return M(CAT_TPL_THESIS, '本科毕业论文模板', rest)
        return M(CAT_NETSEC, strip_note(top))

    # ---------- sbi ----------
    if repo == 'sbi':
        if len(parts) == 1:
            if filename == '2021版学生手册.pdf':
                return M(CAT_HANDBOOK, '学生手册', filename)
            return None
        if path.startswith(SBI_INFRA_PREFIXES):
            return None
        if top == 'docs':
            return M(CAT_SBI, '说明与课程评价', path)
        if top == 'curricula':
            return M(CAT_SBI, '课表索引', path)
        if top == '课程资料':
            if len(parts) == 2:
                return None  # 课程资料根文件
            folder = parts[1]
            sub = '/'.join(parts[2:])
            m = re.match(r'^([A-Z]{2,3}\d{5})-(.+)$', folder)
            if m:
                code, name = m.group(1), m.group(2)
                if code in SBI_PUBLIC_CODES:
                    cat, course = SBI_PUBLIC_CODES[code]
                    return (cat, course, sub)
                if code == 'GG61116':
                    return (CAT_POLITICS, '习近平新时代中国特色社会主义思想概论（上）', sub)
                if code == 'GG61117':
                    return (CAT_POLITICS, '习近平新时代中国特色社会主义思想概论（下）', sub)
                if code in ('GG61015', 'GG61115', 'GG61112', 'GG64001'):
                    return SBI_PUBLIC_CODES[code] + (sub,)
                if code == 'TX':
                    name = name.strip()
                    return (CAT_ELECTIVE, name, sub)
                return (CAT_SBI, folder, sub)
            if folder.startswith('TX'):
                name = folder.split('-', 1)[1] if '-' in folder else folder
                return (CAT_ELECTIVE, name, sub)
            if folder == 'ENG':
                return (CAT_ENGLISH, '大学英语', sub)
            if folder in SBI_ELECTIVES or folder in SBI_ELECTIVE_NAMES:
                return (CAT_ELECTIVE, SBI_ELECTIVES.get(folder, folder), sub)
            if folder == 'Python':
                return (CAT_PROG, 'Python', sub)
            return (CAT_SBI, folder, sub)
        return None

    # ---------- cs_extra ----------
    if repo == 'cs_extra':
        if len(parts) == 1:
            return None
        if top == '概率论':
            return M(CAT_PROB, '概率论与数理统计')
        if top == '离散数学':
            return M(CAT_DM, '离散数学')
        if top == '计组实验':
            return M(CAT_COMPUTER_ORG, '计算机组成原理', '计组实验/' + rest)
        if top == '面向对象程序设计实验':
            return M(CAT_PROG, '面向对象程序设计', '实验/' + rest)
        if top == '系统环境编程':
            return M(CAT_CSAI, '系统环境编程')
        if top == '可信计算实验':
            return M(CAT_NETSEC, '可信计算实验')
        return M(CAT_CSAI, top)

    # ---------- math ----------
    if repo == 'math':
        if len(parts) == 1:
            return None
        if top == 'Cpp':
            return M(CAT_SCRIPT, 'Cpp')
        return M(CAT_MATH_MAJOR, top)

    # ---------- physics ----------
    if repo == 'physics':
        if len(parts) == 1:
            return None
        base = strip_note(top)
        if base == '高等数学A':
            return (CAT_MATH, '高等数学A', rest)
        if base == '概率论A':
            return (CAT_PROB, '概率论A', rest)
        if base == '复变函数':
            return (CAT_COMPLEX, '复变函数', rest)
        if base == '大学物理':
            return (CAT_PHYSICS, '大学物理', rest)
        if base == '数字电子技术':
            return (CAT_CIRCUIT, '数字电子技术', rest)
        if base == '微机原理':
            return (CAT_COMPUTER_ORG, '微机原理', rest)
        if base == '数字图像处理':
            return (CAT_CSAI, '数字图像处理', rest)
        if base == '电磁场与电磁波':
            return (CAT_ELEC, '电磁场与电磁波', rest)
        if base in ('物理光学', '电磁学', '光学', '数理方程', '原子物理学', '传感器原理与技术',
                    '光电检测技术课程设计', '光电信息技术课程设计', '光学信息处理技术', '导波光学'):
            return (CAT_PHYS_MAJOR, base, rest)
        return (CAT_PHYS_MAJOR, base, rest)

    # ---------- wendian ----------
    if repo == 'wendian':
        if len(parts) == 1:
            return None
        if top == '培养方案':
            return M(CAT_HANDBOOK, '培养方案', rest)
        if top == '课程资源' and len(parts) >= 2:
            folder = parts[1]
            sub = '/'.join(parts[2:])
            base = folder.replace('（非本院课程）', '').strip()
            if base == '高等数学':
                return (CAT_MATH, '高等数学', sub)
            if base == '大学物理':
                return (CAT_PHYSICS, '大学物理', sub)
            if base == '大学化学':
                return (CAT_ELECTIVE, '大学化学', sub)
            if base == '高级语言程序设计':
                return (CAT_PROG, '高级语言程序设计', sub)
            if base == '概率论':
                return (CAT_WENDIAN, '概率论', sub)
            if base in ('毛概', '近代史纲要', '军事理论'):
                return (CAT_POLITICS, '思政综合', base + '/' + sub)
            if base == '综合英语':
                return (CAT_ENGLISH, '综合英语', sub)
            if base in ('模拟电子技术', '数字电子技术'):
                return (CAT_CIRCUIT, base, sub)
            if base == '复变函数':
                return (CAT_COMPLEX, '复变函数', sub)
            return (CAT_WENDIAN, base, sub)
        return None

    # ---------- leap ----------
    if repo == 'leap':
        if path.startswith('docs/'):
            return (CAT_LEAP, '安徽大学飞跃手册', path[len('docs/'):])
        return None

    # ---------- security ----------
    if repo == 'security':
        if len(parts) == 1:
            if filename == 'README.md':
                return (CAT_LEAP, '信息安全专业攻略', 'README.md')
            return None
        if top == '研究生复试资料':
            return M(CAT_KAOYAN, '考研复试资料', rest)
        return M(CAT_NETSEC, top)

    # ---------- report_tpl ----------
    if repo == 'report_tpl':
        if filename in ('README.md', 'LICENSE'):
            return None
        return (CAT_TPL_REPORT, '电院实验报告 LaTeX 模板', path)

    # ---------- elec_exp ----------
    if repo == 'elec_exp':
        if filename == 'README.md':
            return None
        return (CAT_ELEC, '电子线路实验', path)

    # ---------- thesis ----------
    if repo == 'thesis':
        if filename in ('ReadMe.md', 'README.md', 'LICENSE'):
            return None
        return (CAT_TPL_THESIS, '硕士学位论文 LaTeX 模板', path)

    # ---------- kaoyan ----------
    if repo == 'kaoyan':
        if len(parts) == 1:
            return None
        return (CAT_KAOYAN, '安大计算机考研（2019）', path)

    return (OTHER + '/未分类', repo, path)


# 权利/风险标记（只做索引提示，不代表法律判断）
def rights_flags(repo, path, inventory_flags, ext, size):
    flags = set()
    rid = repo
    if rid == 'physics':
        flags.add('source_do_not_redistribute')   # README：请不要广泛外传
    if rid == 'internet':
        flags.add('source_restricted_no_improper_dissemination')
    if rid == 'sbi':
        flags.add('source_restricted_no_bulk_copy')
    if rid == 'ic':
        flags.add('source_no_selling_teacher_ppt')
    if rid in ('wendian', 'report_tpl'):
        flags.add('license_GPL-3.0')
    else:
        flags.add('no_license')

    p = path
    if any(k in p for k in ('安大课本电子书', '模电四大圣经', 'SEU-ic考研资料',
                            '互联网学院Python选修课教材', '/教材/', '电子书', '参考书')):
        flags.add('copyright_review_book')
    if re.search(r'(第[一二三四五六七八九十0-9]+版|读本|习题精选|Z-Library|Solutions\s*Manual|专著)', p, re.I):
        flags.add('copyright_review_book')
    if ext == '.pdf' and size >= 30 * 1024 * 1024:
        flags.add('large_pdf_review')
    if rid == 'security' and ext == '.pdf':
        flags.add('copyright_review_book')
    if 'Python课件' in p:
        flags.add('teacher_slides_review')
    if '教材' in p or '课本' in p:
        flags.add('copyright_review_book')
    inv_priv = [x for x in inventory_flags if x not in ('路径含传播限制提示',)]
    if inv_priv:
        flags.add('privacy_review')
    if any('传播限制' in x for x in inventory_flags):
        flags.add('path_notice')
    return sorted(flags)


def github_urls(src_owner, src_repo, commit, path, is_lfs):
    q = urllib.parse.quote(path, safe='/')
    page = f'https://github.com/{src_owner}/{src_repo}/blob/{commit}/{q}'
    if is_lfs:
        raw = f'https://media.githubusercontent.com/media/{src_owner}/{src_repo}/{commit}/{q}'
    else:
        raw = f'https://raw.githubusercontent.com/{src_owner}/{src_repo}/{commit}/{q}'
    return page, raw


# ---------- 精细化整理（normalization）----------

TYPE_DIRS = {
    '教材': '01_教材与参考书',
    '课件': '02_课件',
    '笔记与复习': '03_笔记与复习',
    '习题与答案': '04_习题与答案',
    '试卷': '05_试卷',
    '答案与解析': '06_答案与解析',
    '作业与实验': '07_作业与实验',
    '代码与项目': '08_代码与项目',
    '文书与模板': '09_文书与模板',
    '经验与攻略': '10_经验与攻略',
    '其他': '99_其他',
}
SAFE_SEG_RE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def clean_seg(s, fallback=''):
    s = SAFE_SEG_RE.sub('_', str(s or '')).strip().strip('.').strip()
    s = re.sub(r'\s+', ' ', s)
    return s or fallback


def clean_filename(name, ext):
    name = SAFE_SEG_RE.sub('_', str(name or '')).strip().strip('.').strip()
    if not name:
        return None
    if ext and ext != '(none)':
        want = ext.lower()
        root, cur = os.path.splitext(name)
        if cur.lower() != want:
            name = (root if cur else name) + want
    return name


def guess_type(m):
    text = (m.get('out_path', '') + ' ' + m.get('relpath', '') + ' ' + m.get('title', '')).lower()
    ext = (m.get('ext') or '').lower()
    if any(k in text for k in ('答案', '解析', '解答', '题解', '详解')) and not any(k in text for k in ('试卷', '试题', '真题')):
        return '答案与解析'
    if any(k in text for k in ('试卷', '试题', '真题', '期中', '期末', '模拟', '测验', '考试', 'a卷', 'b卷')):
        return '试卷'
    if ext in ('.ppt', '.pptx') or any(k in text for k in ('课件', '讲义', 'slides', 'ppt')):
        return '课件'
    if any(k in text for k in ('教材', '课本', '电子书', '参考书', '读本', '全解指南', '出版社', '第7版', '第七版', '第6版', '第六版')):
        return '教材'
    if any(k in text for k in ('笔记', '复习', '重点', '提纲', '知识点', '思维导图', '考点', '公式', '总结')):
        return '笔记与复习'
    if any(k in text for k in ('习题', '练习册', '题库', '自测', '例题', '作业题', 'practice', 'quiz')):
        return '习题与答案'
    if any(k in text for k in ('实验', '课设', '课程设计', '大作业')):
        return '作业与实验'
    code_exts = {'.c', '.cpp', '.h', '.java', '.py', '.m', '.ipynb', '.slx', '.pro', '.ino', '.asm', '.hex', '.circ', '.js', '.ts', '.html', '.css', '.sh', '.m'}
    if ext in code_exts or any(k in text for k in ('代码', '源码', '项目')):
        return '代码与项目'
    if any(k in text for k in ('简历', '个人陈述', '推荐信', '申请表', '文书')):
        return '文书与模板'
    if any(k in text for k in ('飞跃手册', '攻略', '经验', '课程评价')):
        return '经验与攻略'
    return '其他'


def load_normalization():
    base = os.path.join(ROOT, 'normalization', 'batches')
    norm_map = {}
    course_map = {}
    if os.path.isdir(base):
        for fn in sorted(os.listdir(base)):
            if not fn.endswith('.json'):
                continue
            try:
                d = json.load(open(os.path.join(base, fn), encoding='utf-8'))
            except Exception as e:
                print(f'WARN: 读取 normalization/{fn} 失败: {e}', file=sys.stderr)
                continue
            for k, v in (d.get('course_map') or {}).items():
                course_map[k] = v
            for mid, ov in (d.get('materials') or {}).items():
                norm_map[mid] = ov
    return norm_map, course_map


def apply_normalization(materials):
    """应用 normalization/batches/*.json 的课程映射、类型/册别/文件名与 duplicate_of。"""
    norm_map, course_map = load_normalization()
    warnings = []
    by_id = {m['id']: m for m in materials.values()}
    for m in materials.values():
        key = f"{m['category']}|{m['course']}"
        if key in course_map:
            nc = clean_seg(course_map[key], m['course'])
            if nc:
                m['course'] = nc

    active = []
    merged = []
    for m in materials.values():
        ov = norm_map.get(m['id']) or {}
        dup = str(ov.get('duplicate_of') or '').strip()
        if dup:
            if dup != m['id'] and dup in by_id and not (norm_map.get(dup) or {}).get('duplicate_of'):
                m['merged_into'] = dup
                merged.append(m)
                continue
            warnings.append(f"{m['id']}: duplicate_of 无效（{dup}）")
        t = ov.get('type')
        if t not in TYPE_DIRS:
            if ov:
                warnings.append(f"{m['id']}: 未知 type {t!r}，改用自动判断")
            t = guess_type(m)
        volume = clean_seg(ov.get('volume') or '')
        period = clean_seg(ov.get('period') or '')
        sub_raw = str(ov.get('subdir') or '').replace('\\', '/').strip('/')
        sub_parts = []
        for p in sub_raw.split('/'):
            p = p.strip()
            if not p or p == '.':
                continue
            if p == '..':
                sub_parts = []
                break
            cp = clean_seg(p)
            if cp:
                sub_parts.append(cp)
        subdir = '/'.join(sub_parts)
        year = str(ov.get('year') or '').strip()
        dkey = str(ov.get('dedupe_key') or '').strip()
        raw_name = ov.get('name') or (m['title'] + ('' if m['ext'] == '(none)' else m['ext']))
        name = clean_filename(raw_name, m['ext'])
        if not name:
            name = clean_filename(m['title'], m['ext']) or (m['id'] + ('' if m['ext'] == '(none)' else m['ext']))
        m['type'] = t
        m['volume'] = volume
        m['period'] = period
        m['year'] = year
        m['dedupe_key'] = dkey
        m['subdir'] = subdir
        m['filename'] = name
        m['normalized'] = {
            'type': t, 'volume': volume, 'period': period, 'year': year,
            'subdir': subdir, 'name': name, 'dedupe_key': dkey,
            'source': 'override' if ov else 'auto',
        }
        active.append(m)

    for m in merged:
        target = by_id.get(m['merged_into'])
        if target is not None:
            target.setdefault('merged_from', []).append({
                'id': m['id'], 'sha256': m['sha256'], 'size': m['size'],
                'sources': m['sources'], 'flags': sorted(m['flags']),
            })
    return active, merged, warnings


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    inv_path = os.path.join(ROOT, 'reports', 'inventory.json')
    inv = json.load(open(inv_path, encoding='utf-8'))
    sources_doc = json.load(open(os.path.join(ROOT, 'sources.json'), encoding='utf-8'))
    src_by_id = {r['id']: r for r in sources_doc['repositories']}
    repos_info = {r['id']: r for r in inv['repositories']}
    out_dir = os.path.join(ROOT, 'catalog')
    os.makedirs(out_dir, exist_ok=True)

    repo_priority = {rid: i for i, rid in enumerate([
        'cs', 'ai', 'ic', 'ee', 'internet', 'sbi', 'math', 'physics', 'wendian',
        'cs_extra', 'leap', 'security', 'report_tpl', 'elec_exp', 'thesis', 'kaoyan'
    ])}

    excluded = []
    materials = {}   # sha -> dict
    for f in inv['files']:
        rid = f['repo']
        path = f['path']
        if f['size'] == 0:
            excluded.append({'repo': rid, 'path': path, 'size': 0, 'reason': 'zero_size'})
            continue
        c = classify(rid, path)
        if c is None:
            excluded.append({'repo': rid, 'path': path, 'size': f['size'], 'reason': 'non_material_or_repo_meta'})
            continue
        cat, course, rel = c
        rel = rel.replace('\\', '/').strip('/')
        if not rel:
            rel = f['name']
        flags = rights_flags(rid, path, f.get('flags', []), f['ext'], f['size'])
        sha = f['sha256']
        repo_meta = repos_info[rid]
        is_lfs = bool(rid == 'ic' and f['ext'] == '.pdf')
        page, raw = github_urls(repo_meta['owner'], repo_meta['repo'], repo_meta['commit'], path, is_lfs)
        src = {
            'repo': rid,
            'path': path,
            'commit': repo_meta['commit'],
            'github_page_url': page,
            'raw_url': raw,
            'lfs': is_lfs,
        }
        pr = (repo_priority.get(rid, 99), len(path))
        if sha not in materials:
            materials[sha] = {
                'id': 'm_' + sha[:16],
                'sha256': sha,
                'size': f['size'],
                'ext': f['ext'],
                'title': os.path.splitext(f['name'])[0],
                'category': cat,
                'course': course,
                'relpath': rel,
                'flags': set(flags),
                'sources': [src],
                'primary_source': src,
                '_priority': pr,
            }
        else:
            m = materials[sha]
            m['sources'].append(src)
            m['flags'].update(flags)
            if pr < m['_priority']:
                # 以更优先的来源做展示路径
                m.update({
                    'title': os.path.splitext(f['name'])[0],
                    'category': cat,
                    'course': course,
                    'relpath': rel,
                    'primary_source': src,
                    '_priority': pr,
                })

    # 精细化整理：应用 normalization/batches/*.json（无覆盖的条目走自动规则）
    active_materials, merged_materials, norm_warnings = apply_normalization(materials)
    for w in norm_warnings[:50]:
        print('WARN:', w)

    # 整理输出：路径 = 分类/课程/类型目录/[册别]/[期次]/[子目录]/文件名，并确保唯一
    used_paths = {}
    mats = sorted(active_materials, key=lambda x: (x['category'], x['course'], x['type'], x.get('volume', ''),
                                                    x.get('period', ''), x.get('subdir', ''), x['filename'], x['sha256']))
    for m in mats:
        cat_parts = m['category'].split('/')
        if cat_parts[-1] == m['course']:
            parts = [m['category'], TYPE_DIRS[m['type']]]
        else:
            parts = [m['category'], m['course'], TYPE_DIRS[m['type']]]
        if m.get('volume'):
            parts.append(m['volume'])
        if m.get('period'):
            parts.append(m['period'])
        if m.get('subdir'):
            parts.extend(m['subdir'].split('/'))
        name = m['filename']
        out_rel = '/'.join(parts + [name])
        if out_rel in used_paths:
            stem, ext = os.path.splitext(name)
            i = 2
            while True:
                cand_name = f'{stem}_版本{i}{ext}'
                cand = '/'.join(parts + [cand_name])
                if cand not in used_paths:
                    name = cand_name
                    m['filename'] = name
                    m['normalized']['name'] = name
                    out_rel = cand
                    break
                i += 1
        used_paths[out_rel] = m['sha256']
        m['out_path'] = out_rel
        m['title'] = os.path.splitext(name)[0]
        m['flags'] = sorted(m['flags'])
        del m['_priority']
        m['source_count'] = len(m['sources'])

    stats = {
        'total_materials': len(mats),
        'total_bytes': sum(m['size'] for m in mats),
        'total_source_occurrences': sum(len(m['sources']) for m in mats),
        'excluded_files': len(excluded),
        'excluded_bytes': sum(x['size'] for x in excluded),
        'by_category': {},
        'by_repo': {},
    }
    cat_stat = collections.defaultdict(lambda: {'files': 0, 'bytes': 0, 'courses': collections.Counter(), 'course_bytes': collections.Counter()})
    for m in mats:
        cs = cat_stat[m['category']]
        cs['files'] += 1
        cs['bytes'] += m['size']
        cs['courses'][m['course']] += 1
        cs['course_bytes'][m['course']] += m['size']
    for cat, cs in sorted(cat_stat.items()):
        stats['by_category'][cat] = {'files': cs['files'], 'bytes': cs['bytes'],
                                     'courses': [{'course': c, 'files': cs['courses'][c],
                                                  'bytes': cs['course_bytes'][c]}
                                                 for c in sorted(cs['courses'])]}
    stats['excluded_by_reason'] = dict(collections.Counter(x['reason'] for x in excluded))
    stats['flag_counts'] = dict(collections.Counter(fl for m in mats for fl in m['flags']))
    stats['unique_course_count'] = len({(m['category'], m['course']) for m in mats})
    stats['type_counts'] = dict(collections.Counter(m['type'] for m in mats))
    stats['merged_duplicate_count'] = len(merged_materials)
    stats['normalized_override_count'] = sum(1 for m in mats if m.get('normalized', {}).get('source') == 'override')

    catalog = {
        'schema_version': 1,
        'generated_at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
        'stats': stats,
        'repositories': [{
            'id': r['id'], 'name': r['name'], 'owner': r['owner'], 'repo': r['repo'],
            'branch': r['branch'], 'url': r['url'], 'commit': r['commit'],
            'license': r['license'], 'license_status': r['license_status'],
            'usage_notice': r['usage_notice'], 'attribution': r['attribution'],
        } for r in inv['repositories']],
        'normalization': {
            'warnings': norm_warnings,
            'merged_duplicates': [{
                'id': m['id'], 'merged_into': m['merged_into'], 'sha256': m['sha256'],
                'size': m['size'], 'sources': m['sources'],
            } for m in merged_materials],
        },
        'materials': mats,
    }
    with open(os.path.join(out_dir, 'catalog.json'), 'w', encoding='utf-8') as f:
        json.dump(catalog, f, ensure_ascii=False, indent=1)
    with open(os.path.join(out_dir, 'excluded.json'), 'w', encoding='utf-8') as f:
        json.dump({'count': len(excluded), 'bytes': sum(x['size'] for x in excluded),
                   'by_reason': stats['excluded_by_reason'], 'files': excluded},
                  f, ensure_ascii=False, indent=1)

    # 导出分类别名规则说明（供人工核对/维护）
    aliases = {
        'schema_version': 1,
        'note': '规则实现见 scripts/build_catalog.py 的 classify()；本文件为分类维度摘要。',
        'categories': sorted(cat_stat.keys()),
        'public_courses': [CAT_MATH, CAT_LINEAR, CAT_PROB, CAT_PHYSICS, CAT_ENGLISH,
                           CAT_POLITICS, CAT_PROG, CAT_ELECTIVE],
        'foundation_courses': [CAT_DS, CAT_DM, CAT_CIRCUIT, CAT_COMPUTER_ORG, CAT_OS,
                               CAT_NET, CAT_SIGNAL, CAT_COMPLEX, CAT_DRAWING],
        'major_colleges': [CAT_CSAI, CAT_ELEC, CAT_NETSEC, CAT_SBI, CAT_MATH_MAJOR,
                           CAT_PHYS_MAJOR, CAT_WENDIAN, CAT_OTHER_DEPT],
        'career': [CAT_BAOYAN, CAT_KAOYAN, CAT_COMPETITION, CAT_TRANSFER, CAT_LEAP],
        'tools': [CAT_TPL_REPORT, CAT_TPL_THESIS, CAT_SCRIPT, CAT_HANDBOOK],
        'rights_pending': [CAT_TEXTBOOK],
    }
    with open(os.path.join(out_dir, 'course_aliases.json'), 'w', encoding='utf-8') as f:
        json.dump(aliases, f, ensure_ascii=False, indent=2)

    # 统计报告
    R = []
    A = R.append
    A('# 分类统计（category_stats）')
    A('')
    A(f'> 生成：{catalog["generated_at"]}；来源：`catalog/catalog.json`。')
    A('')
    A(f"- 去重后资料条目：**{stats['total_materials']}**；合计 **{stats['total_bytes']/1024**3:.2f} GB**；")
    A(f"- 来源出现次数（含重复）：{stats['total_source_occurrences']}；被排除文件：{stats['excluded_files']} 个 / {stats['excluded_bytes']/1024**2:.1f} MB。")
    A('')
    A('| 分类 | 文件数 | 大小 | 课程/子目录数 |')
    A('|---|---:|---:|---:|')
    for cat, s in sorted(stats['by_category'].items()):
        A(f"| {cat} | {s['files']} | {s['bytes']/1024**2:.1f} MB | {len(s['courses'])} |")
    A('')
    A('## 各大类下的课程/子目录明细（大于 150 MB 或文件数 > 30 的）')
    A('')
    for cat, s in sorted(stats['by_category'].items()):
        A(f'### {cat}（{s["files"]} 个 / {s["bytes"]/1024**2:.1f} MB）')
        A('')
        A('| 课程/子目录 | 文件数 | 大小 |')
        A('|---|---:|---:|')
        for c in s['courses']:
            if c['bytes'] >= 150 * 1024 * 1024 or c['files'] > 30:
                A(f"| {c['course']} | {c['files']} | {c['bytes']/1024**2:.1f} MB |")
        A('')
    A('## 权利/风险标记统计')
    A('')
    for k, v in sorted(stats['flag_counts'].items(), key=lambda x: -x[1]):
        A(f'- `{k}`：{v}')
    A('')
    with open(os.path.join(out_dir, 'category_stats.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(R) + '\n')

    print(json.dumps({'materials': stats['total_materials'],
                      'bytes': stats['total_bytes'],
                      'excluded': stats['excluded_files'],
                      'excluded_bytes': stats['excluded_bytes'],
                      'categories': len(stats['by_category'])},
                     ensure_ascii=False))


if __name__ == '__main__':
    main()
