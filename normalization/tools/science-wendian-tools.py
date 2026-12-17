#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 science-wendian-tools 批次的精细化整理映射。

只读取 normalization/batches_input/science-wendian-tools.json，
写入 normalization/batches/science-wendian-tools.json。
"""
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IN_PATH = os.path.join(ROOT, 'normalization', 'batches_input', 'science-wendian-tools.json')
OUT_PATH = os.path.join(ROOT, 'normalization', 'batches', 'science-wendian-tools.json')

with open(IN_PATH, encoding='utf-8') as f:
    INP = json.load(f)
MS = INP['materials']
BY_ID = {m['id']: m for m in MS}
OUT = {}
USED = {}
ERRORS = []


def items(cat, course):
    return [m for m in MS if m['category'] == cat and m['course'] == course]


def ext_of(m):
    return '' if m['ext'] in ('', '(none)') else m['ext'].lower()


def clean_name(name):
    name = name.strip()
    name = re.sub(r'\s+', '_', name)
    name = re.sub(r'[<>:"/\\|?*]', '_', name)
    name = re.sub(r'_+', '_', name)
    name = name.strip('._')
    return name


def unique_name(cat, course, typ, volume, period, subdir, name, duplicate_of):
    if duplicate_of:
        return name
    key = (cat, course, typ, volume, period, subdir, name.lower())
    n = USED.get(key, 0) + 1
    USED[key] = n
    if n == 1:
        return name
    stem, ext = os.path.splitext(name)
    return f'{stem}_版本{n}{ext}'


def put(mid, typ, name, volume='', period='', year='', subdir='', dedupe_key='', duplicate_of=''):
    if mid not in BY_ID:
        ERRORS.append(f'unknown id {mid}')
        return
    if mid in OUT:
        ERRORS.append(f'duplicate assignment {mid}')
        return
    m = BY_ID[mid]
    ext = ext_of(m)
    if ext:
        if not name.lower().endswith(ext):
            name = name + ext
        else:
            name = name[:-len(ext)] + ext
    name = clean_name(name)
    if not name:
        ERRORS.append(f'empty name {mid}')
        return
    subdir = '/'.join(p.strip() for p in str(subdir).replace('\\', '/').split('/') if p.strip())
    name = unique_name(m['category'], m['course'], typ, volume, period, subdir, name, duplicate_of)
    OUT[mid] = {
        'type': typ,
        'volume': volume,
        'period': period,
        'year': year,
        'subdir': subdir,
        'name': name,
        'dedupe_key': dedupe_key,
        'duplicate_of': duplicate_of,
    }


def add_exam(mid, year='', term='', period='', paper='', kind='试卷', label=None,
             cname=None, extra='', subdir='', volume='', typ=None, dk=None, suffix=''):
    m = BY_ID[mid]
    p_label = label if label is not None else period
    c = cname or m['course']
    parts = []
    if year:
        if re.fullmatch(r'\d{4}-\d{4}', year):
            parts.append(year + '学年')
        elif re.fullmatch(r'\d{4}级', year):
            parts.append(year)
        elif re.fullmatch(r'\d{4}', year):
            parts.append(year + '年')
        else:
            parts.append(year)
        if term:
            parts.append(term)
        if p_label:
            parts.append(p_label)
        parts.append(c)
    else:
        parts.append(c)
        if term:
            parts.append(term)
        if p_label:
            parts.append(p_label)
    if paper:
        parts.append(paper)
    if extra:
        parts.append(extra)
    if kind:
        parts.append(kind)
    if suffix:
        parts.append(suffix.strip('_'))
    name = '_'.join(parts) + ext_of(m)
    if typ is None:
        if ('答案' in kind or '评分' in kind) and '试卷及答案' not in kind:
            typ = '答案与解析'
        else:
            typ = '试卷'
    if dk is None:
        if typ in ('试卷', '答案与解析'):
            kp = paper
            if extra:
                kp = f'{kp}_{extra}' if kp else extra
            if not kp:
                kp = '试卷'
            dk = '|'.join([c, year, term, p_label, kp])
        else:
            dk = ''
    put(mid, typ, name, volume=volume, period=period, year=year, subdir=subdir, dedupe_key=dk)


def chinese_num(s):
    mp = {'一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9, '十': 10}
    return mp.get(s, None)


C_MATH = '学院专业课/数学与统计'
C_PHYS = '学院专业课/物理与光电'
C_WD = '学院专业课/文典学院'
C_SCRIPT = '工具与模板/学习脚本与软件'
C_HANDBOOK = '工具与模板/学生手册与培养方案'
C_REPORT = '工具与模板/实验报告与课程设计模板'
C_THESIS = '工具与模板/论文模板'
C_BOOK = '版权待确认/教材与电子书'

# ============================================================
# 学院专业课/数学与统计
# ============================================================

# ---- 复变函数 (13) ----
for m in items(C_MATH, '复变函数'):
    t, mid = m['title'], m['id']
    if t == '19级复变函数A卷答案':
        put(mid, '答案与解析', '2019级_复变函数_第二学期_期末_A卷_答案.doc', period='期末', year='2019',
            dedupe_key='复变函数|2019|第二学期|期末|A卷')
    elif t == '19级复变函数试题A':
        put(mid, '试卷', '2019级_复变函数_第二学期_期末_A卷_试卷.doc', period='期末', year='2019',
            dedupe_key='复变函数|2019|第二学期|期末|A卷')
    elif t == '20 13-2014复变A答案':
        add_exam(mid, year='2013-2014', term='第二学期', period='期末', paper='A卷', kind='答案')
    elif t in ('2012复变A', '2014复变A'):
        y = '2012' if '2012' in t else '2014'
        add_exam(mid, year=y, term='第二学期', period='期末', paper='A卷', kind='试卷')
    elif t == '2016-2017复变函数期末A':
        add_exam(mid, year='2016-2017', term='第二学期', period='期末', paper='A卷', kind='试卷')
    elif t == '2016-2017复变答案A':
        add_exam(mid, year='2016-2017', term='第二学期', period='期末', paper='A卷', kind='答案')
    elif t in ('2018-2019复变A答案', '2018-2019复变B答案'):
        paper = 'A卷' if 'A答案' in t else 'B卷'
        add_exam(mid, year='2018-2019', term='第二学期', period='期末', paper=paper, kind='答案')
    elif t == '2018-2019第二学期复变函数期末A':
        add_exam(mid, year='2018-2019', term='第二学期', period='期末', paper='A卷', kind='试卷')
    elif t == '2018-2019第二学期复变函数期末B':
        add_exam(mid, year='2018-2019', term='第二学期', period='期末', paper='B卷', kind='试卷')
    elif t == '复变函数主要内容':
        put(mid, '笔记与复习', '复变函数_主要内容.pdf')
    elif t == '复变函数章节':
        put(mid, '笔记与复习', '复变函数_章节.pdf')
    else:
        ERRORS.append(f'unhandled fubian {mid} {t}')

# ---- 实变函数 (23) ----
for m in items(C_MATH, '实变函数'):
    t, mid = m['title'], m['id']
    if t.startswith('2025年实变函数'):
        paper = 'A卷' if 'A卷' in t else 'B卷'
        kind = '答案' if '参考答案' in t else '试卷'
        add_exam(mid, year='2024-2025', term='第二学期', period='期末', paper=paper, kind=kind)
    elif t.startswith('安徽大学 《实变函数》'):
        mm = re.search(r'(\d{4}-\d{4})学年第二学期期末考试试卷', t)
        add_exam(mid, year=mm.group(1), term='第二学期', period='期末', kind='试卷')
    elif t == '1_1_实变函数期中考试-基础数学':
        put(mid, '试卷', '实变函数_期中_基础数学_试卷.pdf', period='期中',
            dedupe_key='实变函数|||期中|基础数学', duplicate_of='m_7a580382b2b4272c')
    elif t == '实变函数期中考试-基础数学':
        put(mid, '试卷', '实变函数_期中_基础数学_试卷.pdf', period='期中',
            dedupe_key='实变函数|||期中|基础数学')
    elif t == '21基地实变期末':
        put(mid, '试卷', '21基地_实变函数_期末_试卷.pdf', period='期末',
            dedupe_key='实变函数|||期末|21基地')
    elif t == '4.1可测函数及其性质':
        put(mid, '课件', '4.1_可测函数及其性质_课件.pdf')
    elif t == '实变函数-期末复习':
        put(mid, '笔记与复习', '实变函数_期末复习.pdf')
    elif t == '实变函数期中考试(中)':
        put(mid, '试卷', '实变函数_期中考试_中_试卷.pdf', period='期中',
            dedupe_key='实变函数|||期中|中')
    elif t in ('测验', '试题1', '试题2'):
        nm = {'测验': '实变函数_测验_试卷.pdf', '试题1': '实变函数_试题1_试卷.pdf', '试题2': '实变函数_试题2_试卷.pdf'}[t]
        put(mid, '试卷', nm, period='其他', dedupe_key='实变函数|||其他|' + t)
    elif re.fullmatch(r'第[一二三四]章复习', t):
        ch = t[1]
        put(mid, '笔记与复习', f'实变函数_第{ch}章_复习.pdf')
    elif t == '陈昌昊+实变函数':
        add_exam(mid, year='2021-2022', period='期末', kind='试卷')
    else:
        ERRORS.append(f'unhandled shibian {mid} {t}')

# ---- 常微分方程 (8) ----
for m in items(C_MATH, '常微分方程'):
    t, mid = m['title'], m['id']
    if t == '2024-2025-常微分方程期中考试':
        add_exam(mid, year='2024-2025', term='第一学期', period='期中', paper='A卷', kind='试卷')
    elif t == '2024-2025-常微分方程考试试卷':
        add_exam(mid, year='2024-2025', term='第一学期', period='期末', paper='A卷', kind='试卷')
    elif t.startswith('常微分方程教程'):
        put(mid, '教材', '常微分方程教程_第三版_丁同仁_李承治.pdf')
    elif t.startswith('常微分方程辅导及习题精解'):
        put(mid, '教材', '常微分方程辅导及习题精解_王高雄第3版_张天德.pdf')
    elif t.startswith('王高雄《常微分方程》'):
        put(mid, '教材', '常微分方程_第4版_王高雄_习题详解.pdf')
    elif re.match(r'常微分第[三四五]章单元测试', t):
        ch = re.search(r'第([三四五])章', t).group(1)
        put(mid, '试卷', f'常微分方程_第{ch}章_单元测试_试卷.pdf', period='其他',
            dedupe_key=f'常微分方程|||其他|第{ch}章单元测试')
    else:
        ERRORS.append(f'unhandled changweifen {mid} {t}')

# ---- 数值分析 (数学与统计 12) ----
for m in items(C_MATH, '数值分析'):
    t, mid = m['title'], m['id']
    if t == '2024-2025数值分析期末试卷':
        add_exam(mid, year='2024-2025', period='期末', kind='试卷')
    elif t == '20级数值分析A卷参考答案':
        add_exam(mid, year='2021-2022', term='第二学期', period='期末', paper='A卷', kind='答案')
    elif t == '20级数值分析期末':
        add_exam(mid, year='2021-2022', term='第二学期', period='期末', paper='A卷', kind='试卷')
    elif t == '21级数值分析期末 参考答案':
        add_exam(mid, year='2022-2023', term='第二学期', period='期末', paper='A卷', kind='答案')
    elif t == '21级数值分析期末':
        add_exam(mid, year='2022-2023', term='第二学期', period='期末', paper='A卷', kind='试卷')
    elif t == '22级信计 数值分析期末 A卷':
        put(mid, '试卷', '2023-2024学年_第二学期_期末_数值分析_A卷_试卷_信计.docx',
            period='期末', year='2023-2024', dedupe_key='数值分析|2023-2024|第二学期|期末|A卷_信计')
    elif t == '22级应数数值分析期末 A卷':
        put(mid, '试卷', '2023-2024学年_第二学期_期末_数值分析_A卷_试卷_应数.docx',
            period='期末', year='2023-2024', dedupe_key='数值分析|2023-2024|第二学期|期末|A卷_应数')
    elif t.startswith('数值分析('):
        put(mid, '教材', '数值分析_李庆扬_王能超_易大义.pdf')
    elif t == '数值分析复习':
        put(mid, '笔记与复习', '数值分析_复习.pdf')
    elif t == '数值分析期中 1':
        put(mid, '试卷', '数值分析_期中_试卷1.pdf', period='期中', dedupe_key='数值分析|||期中|试卷1')
    elif t == '数值分析期中2':
        put(mid, '试卷', '数值分析_期中_试卷2.pdf', period='期中', dedupe_key='数值分析|||期中|试卷2')
    elif t == '数值分析期中2024-2025':
        add_exam(mid, year='2024-2025', period='期中', kind='试卷')
    else:
        ERRORS.append(f'unhandled shuzhi {mid} {t}')

# ---- 数学分析 (62) ----
for m in items(C_MATH, '数学分析'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    if t == '中科大数分题集':
        put(mid, '习题与答案', '中科大数分题集.pdf')
        continue
    vol = {'数学分析上': '上册', '数学分析中': '中册', '数学分析下': '下册'}[rel.split('/')[0]]
    if t.startswith('复习试卷'):
        put(mid, '试卷', f'数学分析_{vol}_复习试卷.pdf', volume=vol, period='模拟',
            dedupe_key=f'数学分析_{vol}|||模拟|复习试卷')
        continue
    mm = re.match(r'^(?:(\d{2})-(\d{2})|(20\d{2}-20\d{2}))', t)
    if not mm:
        ERRORS.append(f'unhandled shufen {mid} {t}')
        continue
    if mm.group(1):
        year = f'20{mm.group(1)}-20{mm.group(2)}'
    else:
        year = mm.group(3)
    paper = 'A卷' if 'A' in t else ('B卷' if 'B' in t else '')
    kind = '答案' if '答案' in t else '试卷'
    add_exam(mid, year=year, period='期末', paper=paper, kind=kind,
             cname=f'数学分析_{vol}', volume=vol)

# ---- 数理统计 (数学与统计 3) ----
for m in items(C_MATH, '数理统计'):
    t, mid = m['title'], m['id']
    if t == '2023春期中':
        put(mid, '试卷', '2023年_第二学期_期中_数理统计_试卷.pdf', period='期中', year='2023',
            dedupe_key='数理统计|2023|第二学期|期中|试卷')
    elif t == '2024数理统计期中试卷':
        add_exam(mid, year='2024', period='期中', kind='试卷')
    elif t == '数理统计期末a卷-定稿':
        add_exam(mid, period='期末', paper='A卷', kind='试卷')
    else:
        ERRORS.append(f'unhandled shuli {mid} {t}')

# ---- 概率论 (数学与统计 7) ----
for m in items(C_MATH, '概率论'):
    t, mid = m['title'], m['id']
    if t == '2-概率论试题B卷':
        add_exam(mid, year='2020-2021', period='期末', paper='B卷', kind='试卷')
    elif t == '3-概率论试题B卷(1)':
        put(mid, '试卷', '概率论_期末_B卷_试卷.pdf', period='期末',
            dedupe_key='概率论|||期末|B卷')
    elif t == '4-概率论':
        add_exam(mid, year='2021-2022', period='期末', paper='B卷', kind='试卷')
    elif t == '5-概率论期末考试卷(B)':
        add_exam(mid, year='2024-2025', period='期末', paper='B卷', kind='试卷')
    elif t == '概率论期末考试卷一卷定稿':
        add_exam(mid, year='2023-2024', period='期末', paper='一卷', kind='试卷')
    elif t == '概率论测试二':
        put(mid, '试卷', '概率论_测试二_试卷.pdf', period='其他', dedupe_key='概率论|||其他|测试二')
    elif t == '概率论测试卷1':
        put(mid, '试卷', '概率论_测试卷1_试卷.pdf', period='其他', dedupe_key='概率论|||其他|测试卷1')
    else:
        ERRORS.append(f'unhandled gailv math {mid} {t}')

# ---- 解析几何 (3) ----
for m in items(C_MATH, '解析几何'):
    t, mid = m['title'], m['id']
    mm = re.match(r'^(\d{2})-(\d{2})解几期末([AB])$', t)
    if mm:
        add_exam(mid, year=f'20{mm.group(1)}-20{mm.group(2)}', period='期末',
                 paper=mm.group(3) + '卷', kind='试卷')
    else:
        ERRORS.append(f'unhandled jieji {mid} {t}')

# ---- 高等代数 (数学与统计 68) ----
GAODAI_OVERRIDES = {
    '高代下第一次课课件-2025-2-17': {'non_exam': True},
    '21-22高代下': {'volume': '下册', 'period': '期中', 'year': '2021-2022', 'paper': ''},
    '21-22高代上-答案': {'year': '2020-2021', 'paper': 'A卷'},
    '2024-2024-2高代下期中参考答案及评分标准': {'year': '2024-2025', 'period': '期中'},
    '高代(下)期中考试答案': {'year': '2023-2024'},
    '高代下-2023-A': {'year': '2022-2023'},
    '高代下-2023-A-参考答案': {'year': '2022-2023'},
    '高代下-2023-B-答案-new-副本': {'year': '2022-2023'},
    '高等代数（下）-B卷-20230821-副本': {'year': '2022-2023'},
    '21-22高代下期末A-答案': {'year': '2021-2022'},
    '21-22高代下期末A': {'year': '2021-2022'},
    '22-23高代下期末A-答案': {'year': '2022-2023'},
}


def gaodai_paper(title):
    t = title
    if re.search(r'(?:^|[^A-Za-z])B(?:卷|\+|答案|-|评分|\s*\(|$)', t) or 'B+答案' in t or 'B评分' in t:
        return 'B卷'
    if re.search(r'(?:^|[^A-Za-z])A(?:卷|\+|答案|-|评分|\s*\(|$)', t) or 'A+答案' in t:
        return 'A卷'
    return ''


for m in items(C_MATH, '高等代数'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    ov = GAODAI_OVERRIDES.get(t, {})
    if ov.get('non_exam'):
        put(mid, '课件', '高等代数_下册_第一次课_课件_2025-02-17.pdf', volume='下册')
        continue
    vol = ov.get('volume') or ('上册' if rel.startswith('高等代数上') else '下册')
    term = '第一学期' if vol == '上册' else '第二学期'
    folder_period = '期中' if '/期中' in rel else '期末'
    period = ov.get('period') or folder_period
    label = None
    if '模拟' in t:
        period = '模拟'
        label = '期中模拟' if '期中' in t else '期末模拟'
    if '期中' in t and period != '模拟':
        period = '期中'
    # year
    year = ov.get('year', '')
    if not year:
        fixed = t.replace('2024-2024', '2024-2025')
        mm = re.search(r'(20\d{2})-(20\d{2})', fixed)
        if mm:
            year = f'{mm.group(1)}-{mm.group(2)}'
        else:
            mm = re.search(r'(?<!\d)(\d{2})-(\d{2})(?!\d)', t)
            if mm:
                year = f'20{mm.group(1)}-20{mm.group(2)}'
            elif '2023' in t:
                year = '2022-2023'
    # kind
    if '+答案' in t:
        kind = '试卷及答案'
        typ = '试卷'
    elif any(k in t for k in ('答案', '评分标准', '评分细则')):
        kind = '答案及评分标准' if any(k in t for k in ('评分标准', '评分细则')) else '答案'
        typ = '答案与解析'
    else:
        kind = '试卷'
        typ = '试卷'
    paper = ov.get('paper')
    if paper is None:
        paper = gaodai_paper(t)
    suffix = ''
    if 'A (2)' in t:
        suffix = '版本2'
    add_exam(mid, year=year, term=term, period=period, label=label, paper=paper, kind=kind,
             cname=f'高等代数_{vol}', volume=vol, typ=typ, suffix=suffix)

# ============================================================
# 学院专业课/物理与光电
# ============================================================
for m in items(C_PHYS, '传感器原理与技术'):
    t, mid = m['title'], m['id']
    if t == '复习':
        put(mid, '课件', '复习_课件.ppt')
    else:
        mm = re.match(r'^第(\d+)章\s*(.*)$', t)
        if mm:
            put(mid, '课件', f'第{int(mm.group(1)):02d}章_{mm.group(2).strip().replace(" ", "")}_课件.pdf')
        else:
            ERRORS.append(f'unhandled sensor {mid} {t}')

for m in items(C_PHYS, '光学'):
    t, mid = m['title'], m['id']
    if '复习课' in t:
        put(mid, '课件', '光学_复习课_丁宗玲.pdf')
    elif '小结' in t:
        put(mid, '课件', '光学_小结_杨群.pptx')
    else:
        ERRORS.append(f'unhandled optics phys {mid} {t}')

for m in items(C_PHYS, '光学信息处理技术'):
    add_exam(m['id'], year='2023-2024', period='期中', kind='试卷')

for m in items(C_PHYS, '光电信息技术课程设计'):
    t, mid = m['title'], m['id']
    if t.startswith('PiCamera'):
        put(mid, '课件', 'PiCamera_V1.13_操作手册.pdf')
    elif t.startswith('基于树莓派'):
        put(mid, '作业与实验', '基于树莓派的单目图像识别测距_课程设计报告.docx')
    else:
        ERRORS.append(f'unhandled gdxx {mid} {t}')

for m in items(C_PHYS, '光电检测技术课程设计'):
    t, mid = m['title'], m['id']
    if t == '11-自混合干涉信号测量激光器腔体温度实验报告-模板':
        put(mid, '文书与模板', '11_自混合干涉信号测量激光器腔体温度_实验报告模板.pdf')
    elif t == '11-自混合干涉信号测量腔体温度-讲义-202508':
        put(mid, '课件', '11_自混合干涉信号测量腔体温度_讲义_202508.pdf')
    elif t.startswith('光电检测技术课程和设计'):
        put(mid, '课件', '光电检测技术课程和设计_周二Ⅰ_课件.pdf')
    elif t == '基础实验':
        put(mid, '课件', f'基础实验_激光多普勒测振_实验指导{ext_of(m)}')
    elif t == '拓展实验':
        put(mid, '课件', '拓展实验_指导.pdf', dedupe_key='光电检测技术课程设计|拓展实验')
    elif t == '拓展实验 (1)':
        put(mid, '课件', '拓展实验_指导_版本2.pdf', dedupe_key='光电检测技术课程设计|拓展实验')
    elif t == '拓展实验(OCR)':
        put(mid, '课件', '拓展实验_指导_版本2_OCR版.pdf', dedupe_key='光电检测技术课程设计|拓展实验')
    elif t.startswith('本文件夹内为'):
        put(mid, '其他', '课程设计说明.txt')
    else:
        ERRORS.append(f'unhandled gdjc {mid} {t}')

for m in items(C_PHYS, '原子物理学'):
    t, mid = m['title'], m['id']
    mm = re.search(r'第([一二三四五六])章\s*(.*)', t)
    if mm:
        num = chinese_num(mm.group(1))
        name_part = re.sub(r'\s*\(\d+\)|\s*\(\d+\)\(\d+\)|\s*\(1\)\s*\(1\)', '', mm.group(2)).strip()
        name_part = re.sub(r'\s+', '', name_part)
        put(mid, '课件', f'第{num:02d}章_{name_part}_课件.pdf')
    else:
        ERRORS.append(f'unhandled yuanzi {mid} {t}')

for m in items(C_PHYS, '导波光学'):
    put(m['id'], '教材', '导波光学_曹庄琪.pdf')

for m in items(C_PHYS, '数理方程'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    if rel.startswith('讲义'):
        if t.startswith('chapter'):
            n = int(re.search(r'chapter(\d+)', t).group(1))
            put(mid, '课件', f'第{n:02d}章_课件.pdf')
        elif t.startswith('charpt'):
            n = int(re.search(r'charpt(\d+)', t).group(1))
            put(mid, '课件', f'第{n:02d}章_课件.pdf')
        elif t == 'pde分类':
            put(mid, '课件', 'pde分类_课件.pdf')
        else:
            ERRORS.append(f'unhandled shuli eq courseware {mid} {t}')
    elif rel.startswith('试卷'):
        if t.startswith('19级2020-2021数理方程期末考试A卷'):
            if '参考答案' in t:
                add_exam(mid, year='2020-2021', period='期末', paper='A卷', kind='答案及评分标准',
                         suffix='光电材料', dk='数理方程|2020-2021||期末|A卷')
            else:
                add_exam(mid, year='2020-2021', period='期末', paper='A卷', kind='试卷')
        elif t.startswith('数理方程-2023'):
            put(mid, '试卷', '2023-2024学年_期末_数理方程_试卷.pdf', period='期末', year='2023-2024',
                dedupe_key='数理方程|2023-2024||期末|试卷')
        else:
            ERRORS.append(f'unhandled shuli eq exam {mid} {t}')
    else:
        ERRORS.append(f'unhandled shuli eq {mid} {t}')

for m in items(C_PHYS, '物理光学'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    if t == '关于衍射光栅':
        put(mid, '笔记与复习', '关于衍射光栅_笔记.md')
    elif t.startswith('工程光学复习指导'):
        put(mid, '教材', '工程光学复习指导与习题解答_第2版_蔡怀宇.pdf')
    elif '补考试卷' in t:
        add_exam(mid, year='2022-2023', period='期末', extra='补考', kind='试卷')
    elif '期中期末情况汇总' in t:
        put(mid, '笔记与复习', '2025-2026学年_物理光学_期中期末考点回忆.pdf')
    elif rel.startswith('PPT'):
        stem = t.strip()
        if stem == '12-1&2':
            stem2 = '12-1_12-2'
        elif re.match(r'^(\d+-\d+)\s*(.*)$', stem):
            mm = re.match(r'^(\d+-\d+)\s*(.*)$', stem)
            sec = mm.group(1)
            rest = re.sub(r'\s+', '_', mm.group(2).strip())
            stem2 = f'{sec}_{rest}' if rest else sec
        else:
            stem2 = re.sub(r'\s+', '_', stem)
        put(mid, '课件', f'{stem2}_课件{ext_of(m)}')
    else:
        ERRORS.append(f'unhandled wlguangxue {mid} {t}')

for m in items(C_PHYS, '电磁学'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    if t.startswith('2018-2019电磁学'):
        add_exam(mid, year='2018-2019', period='期末', paper='A卷', kind='试卷')
    elif t.startswith('2019-2020电磁学') and '参考答案' in t:
        add_exam(mid, year='2019-2020', period='期末', paper='A卷', kind='答案及评分标准')
    elif t.startswith('2019-2020电磁学'):
        add_exam(mid, year='2019-2020', period='期末', paper='A卷', kind='试卷')
    elif t.startswith('电磁学(赵凯华'):
        mm = re.search(r'第([一二三四五六])章', t)
        num = chinese_num(mm.group(1))
        put(mid, '习题与答案', f'电磁学_赵凯华_陈熙谋_第三版_第{num}章_习题及解答.pdf')
    elif re.match(r'第[一二三四五六八]章', t):
        mm = re.match(r'^(第[一二三四五六八]章)\s*(.*)$', t)
        ch, rest = mm.group(1), mm.group(2).strip()
        rest = rest.replace('小总', '小结')
        rest = re.sub(r'\s*\d+$', '', rest).strip()
        rest = re.sub(r'\s+', '_', rest)
        if ch == '第一章' and t == '第一章 小节与习题':
            rest = '小节与习题'
        put(mid, '习题与答案', f'电磁学_{ch}_{rest}.pdf')
    elif re.match(r'第[一二三四五六八]章', t) or t.startswith('第五章'):
        pass
    else:
        ERRORS.append(f'unhandled diancixue phys {mid} {t}')
# catch 第五章课后习题 if not matched above
for m in items(C_PHYS, '电磁学'):
    if m['id'] in OUT:
        continue
    t, mid = m['title'], m['id']
    mm = re.match(r'^(第[一二三四五六八]章)\s*(.*)$', t)
    if mm:
        ch, rest = mm.group(1), re.sub(r'\s+', '_', mm.group(2).strip())
        put(mid, '习题与答案', f'电磁学_{ch}_{rest}.pdf')
    else:
        ERRORS.append(f'unhandled diancixue phys2 {mid} {t}')

# ============================================================
# 学院专业课/文典学院
# ============================================================

# ---- 21世纪文学 下 (1) ----
for m in items(C_WD, '21世纪文学 下'):
    put(m['id'], '笔记与复习', '20世纪文学下_复习资料.docx')

# ---- 光学 (文典 42) ----
for m in items(C_WD, '光学'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    if rel.startswith('历年试卷'):
        if t == '光学A20-21期中':
            add_exam(mid, year='2020-2021', period='期中', paper='A卷', kind='试卷')
        elif t.startswith('安徽大学2020-2021学年第二学期光学期中考试试卷(A卷)'):
            add_exam(mid, year='2020-2021', term='第二学期', period='期中', paper='A卷', kind='试卷')
        elif t.startswith('安徽大学2020-2021学年第二学期光学期末考试试卷(A卷)(含答案)'):
            add_exam(mid, year='2020-2021', term='第二学期', period='期末', paper='A卷', kind='试卷及答案')
        elif t.startswith('安徽大学2020-2021学年第二学期光学期末考试试卷(A卷)'):
            add_exam(mid, year='2020-2021', term='第二学期', period='期末', paper='A卷', kind='试卷')
        else:
            mm = re.match(r'^光学A(\d{2})-(\d{2})(期末|期中)$', t)
            if mm:
                add_exam(mid, year=f'20{mm.group(1)}-20{mm.group(2)}', period=mm.group(3),
                         paper='A卷', kind='试卷')
            else:
                ERRORS.append(f'unhandled optics exam {mid} {t}')
    elif rel.startswith('课件与参考书/PPT'):
        stem = re.sub(r'^(\d+-\d+)\s*', r'\1_', t)
        stem = stem.replace('——', '_').replace(' ', '_')
        stem = re.sub(r'A$', '', stem)
        stem = re.sub(r'_+', '_', stem).strip('_')
        put(mid, '课件', f'{stem}_课件{ext_of(m)}')
    elif t == '光谱仪——题目':
        put(mid, '习题与答案', '光谱仪_习题.doc')
    elif t == '几何光学习题课A':
        put(mid, '课件', '几何光学习题课_课件.ppt')
    elif '赵凯华' in rel:
        n = os.path.splitext(os.path.basename(rel))[0]
        put(mid, '习题与答案', f'光学_赵凯华_课后习题答案_{n}.pdf')
    else:
        ERRORS.append(f'unhandled optics wd {mid} {t}')

# ---- 分析化学 (3) ----
for m in items(C_WD, '分析化学'):
    t, mid = m['title'], m['id']
    if t == '分析化学20-21期中':
        add_exam(mid, year='2020-2021', period='期中', kind='试卷')
    elif t == '分析化学20-21期末B卷':
        add_exam(mid, year='2020-2021', period='期末', paper='B卷', kind='试卷')
    elif '酸碱滴定' in t:
        put(mid, '课件', '第05章_酸碱滴定_第三讲_课件.ppt')
    else:
        ERRORS.append(f'unhandled fenxi {mid} {t}')

# ---- 力学与热学 (10) ----
for m in items(C_WD, '力学与热学'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    if t == '力学与热学2':
        put(mid, '试卷', '力学与热学_试卷2.pdf', period='其他', dedupe_key='力学与热学|||其他|试卷2')
    elif '模拟卷' in t:
        put(mid, '试卷', '力学与热学_模拟卷_试卷.pdf', period='模拟', dedupe_key='力学与热学|||模拟|模拟卷')
    elif rel.startswith('笔记'):
        put(mid, '笔记与复习', f'力学与热学_笔记_{t}.pdf')
    else:
        ERRORS.append(f'unhandled lixue {mid} {t}')

# ---- 原子物理 (文典 3) ----
for m in items(C_WD, '原子物理'):
    t, mid = m['title'], m['id']
    if t.startswith('原子物理14-15A卷'):
        add_exam(mid, year='2014-2015', period='期末', paper='A卷', kind='试卷')
    elif t.startswith('原子物理14-15B卷'):
        add_exam(mid, year='2014-2015', period='期末', paper='B卷', kind='试卷')
    elif t.startswith('原子物理16试卷'):
        add_exam(mid, year='2016', period='期末', suffix='材料物理专业', kind='试卷')
    else:
        ERRORS.append(f'unhandled yuanzi wd {mid} {t}')

# ---- 固体物理 (7) ----
for m in items(C_WD, '固体物理'):
    t, mid = m['title'], m['id']
    if '参考答案' in t and '试卷' in t:
        add_exam(mid, year='2011-2012', period='期末', paper='A卷', kind='答案及评分标准')
    elif t == '01_00':
        put(mid, '课件', '第01章_课件00.ppt')
    elif t == '01_01':
        put(mid, '课件', '第01章_课件01.ppt')
    elif t == '01_02':
        put(mid, '课件', '第01章_课件02.ppt')
    elif t == '01_03':
        put(mid, '课件', '第01章_课件03.ppt')
    elif t == 'MK_01_04':
        put(mid, '课件', '第01章_课件04.pdf')
    elif t.startswith('MK_黄昆'):
        put(mid, '课件', '黄昆固体物理学_教案.pdf')
    else:
        ERRORS.append(f'unhandled guti {mid} {t}')

# ---- 基础物理实验 (14) ----
for m in items(C_WD, '基础物理实验'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    if t == '物理实验大二上':
        put(mid, '笔记与复习', '物理实验_大二上_笔记.pdf')
    elif t.startswith('2010 '):
        put(mid, '教材', '一种快速调节分光计的方法_2010.pdf')
    elif t.startswith('2014 '):
        put(mid, '教材', '基于模块方案分光计调整教学实践_2014.pdf')
    elif t == '声 速 测 量':
        put(mid, '课件', '声速测量_实验指导.doc')
    else:
        mm = re.match(r'^实验(\d+)\s+(.*)$', t)
        if mm:
            num = int(mm.group(1))
            name_part = mm.group(2).strip()
            if name_part.endswith('改'):
                name_part = name_part[:-1].strip()
            put(mid, '课件', f'实验{num}_{name_part}_实验指导.doc')
        else:
            ERRORS.append(f'unhandled jichu shiyan {mid} {t}')

# ---- 微分几何 (14) ----
for m in items(C_WD, '微分几何'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    if t == '2017微分几何期中试卷':
        add_exam(mid, year='2017', period='期中', kind='试卷')
    elif t == '微分几何2018期末试卷':
        add_exam(mid, year='2018', period='期末', kind='试卷')
    elif t == '微分几何2018期末答案':
        add_exam(mid, year='2018', period='期末', kind='答案')
    elif t == '2019期中考试评分标准':
        add_exam(mid, year='2019', period='期中', kind='答案及评分标准')
    elif t == '微分几何2019试卷':
        put(mid, '试卷', '2019年_期末_微分几何_试卷.jpg', period='期末', year='2019',
            dedupe_key='微分几何|2019||期末|试卷')
    elif rel.startswith('历年试卷/2019微分几何及答案'):
        continue
    else:
        ERRORS.append(f'unhandled weifen {mid} {t}')

wf_imgs = sorted([x for x in items(C_WD, '微分几何')
                  if x['relpath'].startswith('历年试卷/2019微分几何及答案') and x['title'] != '微分几何2019试卷'],
                 key=lambda x: x['relpath'])
for idx, x in enumerate(wf_imgs, 1):
    put(x['id'], '试卷', f'2019年_期末_微分几何_试卷扫描页{idx:02d}.jpg', period='期末', year='2019',
        dedupe_key='微分几何|2019||期末|试卷')

# ---- 微积分2 (1) ----
for m in items(C_WD, '微积分2'):
    add_exam(m['id'], year='2019-2020', term='第二学期', period='期末', paper='A卷', kind='试卷')

# ---- 数值分析 (文典 5) ----
for m in items(C_WD, '数值分析'):
    t, mid = m['title'], m['id']
    if t.startswith('安徽大学2020-2021学年第二学期数值分析期末考试试卷(A卷)(英语)'):
        add_exam(mid, year='2020-2021', term='第二学期', period='期末', paper='A卷', kind='试卷', suffix='英语')
    elif t == '数值分析A卷08-09期末':
        add_exam(mid, year='2008-2009', term='第一学期', period='期末', paper='A卷', kind='答案及评分标准')
    elif t == '数值分析B卷07-08期末':
        add_exam(mid, year='2007-2008', term='第二学期', period='期末', paper='B卷', kind='答案及评分标准')
    elif t == '数值分析A卷12-13期末':
        add_exam(mid, year='2012-2013', period='期末', paper='A卷', kind='试卷')
    elif t == '数值分析A卷12-13期末答案':
        add_exam(mid, year='2012-2013', period='期末', paper='A卷', kind='答案')
    else:
        ERRORS.append(f'unhandled shuzhi wd {mid} {t}')

# ---- 数学物理方法 (1) ----
for m in items(C_WD, '数学物理方法'):
    put(m['id'], '教材', '数学物理方法_第4版_全程导学及习题全解_梁昆淼.pdf')

# ---- 数理统计 (文典 3) ----
for m in items(C_WD, '数理统计'):
    t, mid = m['title'], m['id']
    if t.startswith('安徽大学2020-2021学年第二学期数理统计期末考试试卷(A卷)'):
        add_exam(mid, year='2020-2021', term='第二学期', period='期末', paper='A卷', kind='试卷')
    elif t == '数理统计B卷11-12期末':
        add_exam(mid, year='2011-2012', term='第一学期', period='期末', paper='B卷', kind='试卷')
    elif t.startswith('数理统计（p9-p188'):
        put(mid, '教材', '数理统计_教材_p9-p188.pdf')
    else:
        ERRORS.append(f'unhandled shuli wd {mid} {t}')

# ---- 无机化学实验 (6) ----
for m in items(C_WD, '无机化学实验'):
    t, mid = m['title'], m['id']
    if t.endswith('.rm') or ext_of(m) == '.rm':
        put(mid, '课件', f'{t}_实验视频.rm')
    elif '硫酸亚铁铵' in t:
        put(mid, '课件', '2014_硫酸亚铁铵的制备_课件.ppt')
    elif t.startswith('video_'):
        put(mid, '课件', f'实验视频_{t.split("_")[-1]}.mp4')
    else:
        ERRORS.append(f'unhandled wuji {mid} {t}')

# ---- 有机化学 (34) ----
for m in items(C_WD, '有机化学'):
    t, mid = m['title'], m['id']
    s = t.replace('－', '-').replace('--', '-')
    mm = re.match(r'^(\d+)-(\d+)-?(.*)$', s)
    if mm:
        stem = f'{mm.group(1)}-{mm.group(2)}_{mm.group(3)}'
    else:
        stem = s
    stem = re.sub(r'\s+', '_', stem).strip('_')
    put(mid, '课件', f'{stem}_课件.pdf')

# ---- 概率论 (文典 34) ----
for m in items(C_WD, '概率论'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    if not rel.startswith('历年试卷/'):
        ERRORS.append(f'unhandled gailv wd3 {mid} {t}')
        continue
    parts = rel.split('/')
    folder = parts[1]
    ext = ext_of(m)
    if ext == '.xls':
        continue  # 交给 XLS_MAP 显式映射
    mm = re.match(r'^(\d{4})[－-](\d{4})(第一学期|第二学期)$', folder)
    if not mm:
        ERRORS.append(f'unhandled gailv folder {mid} {rel}')
        continue
    year = f'{mm.group(1)}-{mm.group(2)}'
    term = mm.group(3)
    if ext == '.rar':
        put(mid, '试卷', f'{year}学年_{term}_期末_概率论_试卷合集.rar',
            period='期末', year=year, dedupe_key=f'概率论|{year}|{term}|期末|合集')
    else:
        is_ans = '答案' in t
        paper = 'A卷' if 'A卷' in t else ('B卷' if 'B卷' in t else '')
        add_exam(mid, year=year, term=term, period='期末', paper=paper,
                 kind='答案' if is_ans else '试卷')

# fix xls mapping via explicit ids (in case folder regex ordering)
XLS_MAP = {
    'm_68bd1ca02a9e2caf': ('其他', '2010-2011学年_第二学期_概率论_试卷统计分析表.xls', '2010-2011'),
    'm_6eade0e356872eb3': ('其他', '2010-2011学年_第二学期_概率论_成绩登记表.xls', '2010-2011'),
    'm_235879e1b927d950': ('其他', '2011-2012学年_第二学期_概率论_成绩登记表.xls', '2011-2012'),
    'm_bf33e621538c4dfb': ('其他', '2011-2012学年_第二学期_概率论_试卷统计分析表.xls', '2011-2012'),
    'm_1b68cc69d7c2c78d': ('其他', '2011-2012学年_第二学期_概率论_补考成绩单.xls', '2011-2012'),
}
# Remove any already auto-assigned xls items to remap consistently
for mid in XLS_MAP:
    if mid in OUT:
        # only remove if it was assigned by the auto xls branch (avoid removing docs)
        if BY_ID[mid]['ext'] == '.xls':
            del OUT[mid]
for mid, (typ, name, year) in XLS_MAP.items():
    put(mid, typ, name, year=year)
    OUT[mid]['dedupe_key'] = ''
    OUT[mid]['period'] = ''

# ---- 泛函分析 (3) ----
for m in items(C_WD, '泛函分析'):
    t, mid = m['title'], m['id']
    if t == '泛函2018期中':
        add_exam(mid, year='2018', period='期中', kind='试卷')
    elif t == '泛函2018期末':
        add_exam(mid, year='2018', period='期末', kind='试卷')
    elif t == '泛函分析学习指南':
        put(mid, '教材', '泛函分析学习指南.pdf')
    else:
        ERRORS.append(f'unhandled fanhan {mid} {t}')

# ---- 热力学统计物理 (29) ----
THERMO_HW = {}
for m in items(C_WD, '热力学统计物理'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    if rel.startswith('PPT/'):
        put(mid, '课件', f'{t}_课件.pdf')
    elif rel.startswith('作业/'):
        if t == 'Greiner_43_51':
            put(mid, '习题与答案', 'Greiner_43-51_习题.pdf')
        else:
            mm = re.match(r'^(\d{8})(?:-?作业(\d+))?$', t)
            if mm:
                date, num = mm.group(1), mm.group(2)
                if num is None:
                    num_map = {'20210907': 1, '20210909': 2, '20210914': 3, '20210916': 4}
                    num = num_map[date]
                put(mid, '习题与答案', f'作业{int(num):02d}_{date}.pdf')
            else:
                ERRORS.append(f'unhandled thermo hw {mid} {t}')
    elif rel.startswith('参考书目/'):
        if t == 'Greiner_book':
            put(mid, '教材', 'Greiner_教材.pdf')
        elif '汪志诚' in t:
            put(mid, '教材', '热力学与统计物理_第六版_汪志诚.pdf')
        elif '课后答案' in t:
            put(mid, '习题与答案', '热力学与统计物理_第五版_课后答案.pdf')
        else:
            ERRORS.append(f'unhandled thermo ref {mid} {t}')
    else:
        ERRORS.append(f'unhandled thermo {mid} {t}')

# ---- 理论力学 (55) ----
for m in items(C_WD, '理论力学'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    if rel.startswith('历年试卷'):
        if t == '2021-理论力学-复习纲要':
            put(mid, '笔记与复习', '理论力学_复习纲要_2021.doc')
        elif t == '2021-简答题复习大纲':
            put(mid, '笔记与复习', '理论力学_简答题复习大纲_2021.doc')
        elif '期中试卷及答案' in t:
            add_exam(mid, year='2020-2021', period='期中', kind='试卷及答案')
        else:
            ERRORS.append(f'unhandled lilun exam {mid} {t}')
    elif rel.startswith('课件与参考书/物院版'):
        if '答案' in t:
            put(mid, '习题与答案', '理论力学_第一章_习题答案.pdf')
        elif '第一章' in t:
            put(mid, '课件', '理论力学_第一章_课件.pdf')
        elif '第三章' in t:
            put(mid, '课件', '理论力学_第三章_课件.pdf')
        elif '第二章' in t:
            put(mid, '课件', '理论力学_第二章_课件.pdf')
        else:
            ERRORS.append(f'unhandled lilun wuyuan {mid} {t}')
    elif rel.startswith('课件与参考书/第'):
        parts = rel.split('/')
        chdir = parts[1]  # 第1章 ...
        chnum = int(re.search(r'第(\d+)章', chdir).group(1))
        if re.search(r'第\s*([0-9一二三四五六七八九十]+)\s*节', t):
            sec_raw = re.search(r'第\s*([0-9一二三四五六七八九十]+)\s*节', t).group(1)
            sec = int(sec_raw) if sec_raw.isdigit() else chinese_num(sec_raw)
            put(mid, '课件', f'第{chnum:02d}章_第{sec}节_课件.ppt')
        else:
            rest = t
            if rest.startswith('第') and '章' in rest:
                rest = rest.split('章', 1)[1]
            rest = rest.lstrip('-').strip()
            rest = re.sub(r'^(习题要点|解题指导|习题指导|小结和解题指导|小结与解题指导)$', r'\1', rest)
            put(mid, '课件', f'第{chnum:02d}章_{rest}_课件.ppt')
    else:
        ERRORS.append(f'unhandled lilun {mid} {t}')

# ---- 电动力学 (8) ----
for m in items(C_WD, '电动力学'):
    t, mid = m['title'], m['id']
    if t == '08-09电动力学试卷':
        add_exam(mid, year='2008-2009', term='第一学期', period='期末', paper='A卷', kind='试卷')
    elif t.startswith('2012-2013学年第一学期电动力学期末试卷'):
        add_exam(mid, year='2012-2013', term='第一学期', period='期末', kind='试卷')
    elif t.startswith('MK_chapter'):
        n = int(re.search(r'chapter(\d+)', t).group(1))
        put(mid, '课件', f'电动力学_第{n:02d}章_课件.pdf')
    else:
        ERRORS.append(f'unhandled diandong {mid} {t}')

# ---- 电磁学 (文典 20) ----
WEEK_MAP = {'第一周': 1, '第二周': 2, '第三周': 3, '第四周': 4, '第五周': 5}
for m in items(C_WD, '电磁学'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    if rel.startswith('笔记/'):
        put(mid, '笔记与复习', f'第{WEEK_MAP[t]:02d}周_笔记.pdf')
    elif rel.startswith('课件与参考书'):
        s = t.replace('–', '-')
        mm = re.match(r'^(\d+)\s*[_\-]\s*(\d+)\s*(.*)$', s)
        if mm:
            sec = f'{mm.group(1)}-{mm.group(2)}'
            rest = mm.group(3).strip()
            rest = re.sub(r'\s+', '_', rest)
            stem = f'{sec}_{rest}' if rest else sec
        else:
            stem = re.sub(r'\s+', '_', s)
        put(mid, '课件', f'{stem}_课件{ext_of(m)}')
    else:
        ERRORS.append(f'unhandled dianci wd {mid} {t}')

# ---- 结构化学 (2) ----
for m in items(C_WD, '结构化学'):
    t = m['title']
    n = re.search(r'(\d+)$', t).group(1)
    put(m['id'], '课件', f'结构化学_课件{n}.ppt')

# ---- 近代物理实验 (23) ----
for m in items(C_WD, '近代物理实验'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    sub = rel.split('/')[0] if '/' in rel else ''
    if t == 'MTF-new':
        put(mid, '代码与项目', 'MTF-new.mcd', subdir='光学传递函数')
    elif t.endswith('.prn') or ext_of(m) == '.prn':
        put(mid, '作业与实验', t + '.prn', subdir='光学传递函数')
    elif t == '传递函数原始数据模板':
        put(mid, '作业与实验', '传递函数原始数据模板.doc', subdir='光学传递函数')
    elif t == '传递函数曲线图':
        put(mid, '作业与实验', '传递函数曲线图.xls', subdir='光学传递函数')
    elif t == '变温霍尔效应':
        put(mid, '作业与实验', '变温霍尔效应.xlsx', subdir='变温霍尔效应')
    elif t == '变温霍尔效应软件界面':
        put(mid, '作业与实验', '变温霍尔效应软件界面.jpg', subdir='变温霍尔效应')
    elif t == '实验图像':
        put(mid, '作业与实验', f'实验图像{ext_of(m)}', subdir='变温霍尔效应')
    elif t.startswith('电导数据') or t.startswith('霍尔数据'):
        put(mid, '作业与实验', t + '.txt', subdir='变温霍尔效应')
    elif t == '塞曼效应仪使用手册':
        put(mid, '课件', '塞曼效应仪使用手册.pdf', subdir='塞曼效应')
    elif rel.startswith('真空镀膜/'):
        n = re.search(r'(\d+)$', t).group(1)
        put(mid, '作业与实验', f'真空镀膜_实验图像{n}.jpg', subdir='真空镀膜')
    elif t == '课程安排':
        put(mid, '其他', '课程安排.jpg')
    else:
        ERRORS.append(f'unhandled jindai {mid} {t}')

# ---- 量子力学 (63) ----
for m in items(C_WD, '量子力学'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    if rel.startswith('作业/'):
        put(mid, '其他', t + ext_of(m))
    elif t == 'MK_20090708512507970[1]（状态和波函数）':
        put(mid, '课件', '量子力学_状态和波函数_课件.pdf')
    elif t == 'QM14-1':
        add_exam(mid, year='2014-2015', term='第一学期', period='期末', kind='试卷及答案')
    elif t == 'QM15-1':
        add_exam(mid, year='2015-2016', term='第一学期', period='期末', kind='试卷及答案')
    elif t == '量子力学习题':
        put(mid, '习题与答案', '量子力学_习题.doc')
    elif t == '量子力学复习及答案（88题）':
        put(mid, '习题与答案', '量子力学_复习题及答案_88题.pdf')
    elif t == '量子力学复习题及答案':
        put(mid, '习题与答案', '量子力学_复习题及答案.doc')
    elif rel.startswith('历年试卷/'):
        # old exams
        s = re.sub(r'\s+', '', t)
        ym = re.search(r'(20\d{2})[-—–]+(20\d{2})', s)
        if not ym:
            ERRORS.append(f'unhandled qm old exam {mid} {t}')
            continue
        year = f'{ym.group(1)}-{ym.group(2)}'
        if re.search(r'第二|二[AB（(]|2学期|第2|二$|²|2A|2B|）第2', s):
            term = '第二学期'
        elif re.search(r'第一|一[AB（(]|第1|1A|1B', s):
            term = '第一学期'
        else:
            term = ''
        pm = re.search(r'([AB])[）)]?$', s)
        if not pm:
            pm = re.search(r'[（(]([AB])[）)]$', s)
        paper = pm.group(1) + '卷' if pm else ''
        add_exam(mid, year=year, term=term, period='期末', paper=paper, kind='试卷')
    elif rel.startswith('课件与参考书/'):
        if t.startswith('Claude Cohen-Tannoudji'):
            yr = re.search(r'\((\d{4})\)', t).group(1)
            vol = '卷1' if 'QM1' in t else '卷2'
            put(mid, '教材', f'量子力学_Cohen-Tannoudji_{yr}_{vol}.pdf')
        elif t.startswith('Griffiths'):
            put(mid, '教材', '量子力学_Griffiths_第3版.pdf')
        elif t.startswith('张永德_量子力学'):
            put(mid, '教材', '量子力学_张永德_2017.pdf')
        elif t == '量子力学(钱伯初)':
            put(mid, '教材', '量子力学_钱伯初.pdf')
        elif t.startswith('量子力学.习题精选与剖析'):
            put(mid, '习题与答案', '量子力学习题精选与剖析_第三版_钱伯初_曾谨言_2008.pdf')
        elif rel.startswith('课件与参考书/量子力学2史守华/'):
            pass
        elif t.startswith('量子力学教程-曾谨言'):
            ed = '第一版' if '第一版' in t else '第三版'
            put(mid, '教材', f'量子力学教程_曾谨言_{ed}.pdf')
        elif t.startswith('量子力学讲义-季燕江'):
            put(mid, '课件', '量子力学_讲义_季燕江.pdf')
        elif rel.startswith('课件与参考书/量子力学讲义-田光善'):
            code = t  # QM0..QM10
            put(mid, '课件', f'量子力学_田光善讲义_{code}.pdf')
        else:
            ERRORS.append(f'unhandled qm ref {mid} {t}')
    else:
        ERRORS.append(f'unhandled qm {mid} {t}')

# 史守华 5 files ordered
shishouhua = sorted([m for m in items(C_WD, '量子力学') if m['relpath'].startswith('课件与参考书/量子力学2史守华/') and m['id'] not in OUT],
                    key=lambda x: x['relpath'])
for idx, m in enumerate(shishouhua, 1):
    put(m['id'], '课件', f'量子力学2_史守华_课件{idx}.pdf')

# ---- 随机过程 (10) ----
for m in items(C_WD, '随机过程'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    if t == '随机过程08-09期末':
        add_exam(mid, year='2008-2009', period='期末', kind='试卷')
    elif t == '随机过程11-12补考':
        add_exam(mid, year='2011-2012', period='期末', extra='补考', kind='试卷')
    elif t == '随机过程17-18期末':
        add_exam(mid, year='2017-2018', period='期末', kind='试卷')
    elif t == '随机过程试卷答案':
        put(mid, '答案与解析', '随机过程_试卷答案.pdf')
    elif rel.startswith('笔记/'):
        pass
    else:
        ERRORS.append(f'unhandled suiji {mid} {t}')

sj_imgs = sorted([m for m in items(C_WD, '随机过程') if m['relpath'].startswith('笔记/') and m['id'] not in OUT],
                 key=lambda x: x['relpath'])
for idx, m in enumerate(sj_imgs, 1):
    put(m['id'], '笔记与复习', f'随机过程_笔记_{idx:02d}.jpeg')

# ---- 高等代数 (文典 1) ----
for m in items(C_WD, '高等代数'):
    put(m['id'], '习题与答案', '高等代数_北大版_课后习题答案.pdf')

# ============================================================
# 工具与模板/学习脚本与软件
# ============================================================
CPP_EXP = {
    '实验1  C++简单程序设计': '实验1_C++简单程序设计.docx',
    '实验2  函数的应用': '实验2_函数的应用.docx',
    '实验3  类与对象': '实验3_类与对象.docx',
    '实验4  数据的共享与保护': '实验4_数据的共享与保护.docx',
    '实验5 数组与指针': '实验5_数组与指针.doc',
    '实验6 指针与字符串': '实验6_指针与字符串.doc',
    '实验7  继承和派生': '实验7_继承和派生.docx',
    '实验8  多态性': '实验8_多态性.docx',
}
CPP_PPT = {
    '第1章_绪论': '第01章_绪论_课件.pptx',
    '第2章 C++简单程序设计I': '第02章_C++简单程序设计I_课件.pptx',
    '第2章 C++简单程序设计II': '第02章_C++简单程序设计II_课件.pptx',
    '第3章 函数': '第03章_函数_课件.pptx',
    '第4章 类与对象': '第04章_类与对象_课件.pptx',
    '第5章 数据的共享与保护': '第05章_数据的共享与保护_课件.pptx',
    '第6章 数组、指针与字符串I': '第06章_数组、指针与字符串I_课件.pptx',
    '第6章 数组、指针与字符串II': '第06章_数组、指针与字符串II_课件.pptx',
    '第7章 类的继承': '第07章_类的继承_课件.pptx',
    '第8章I 多态性与运算符重载': '第08章I_多态性与运算符重载_课件.pptx',
    '第8章II 虚函数与抽象类': '第08章II_虚函数与抽象类_课件.pptx',
    '第9章 模板与群体数据12': '第09章_模板与群体数据_课件.pptx',
    '第11章 流类库与输入输出w': '第11章_流类库与输入输出_课件.pptx',
}
for m in items(C_SCRIPT, 'Cpp'):
    t, mid = m['title'], m['id']
    if t == 'cpp复习':
        put(mid, '笔记与复习', 'cpp复习.pdf')
    elif t in CPP_EXP:
        put(mid, '作业与实验', CPP_EXP[t])
    elif t in CPP_PPT:
        put(mid, '课件', CPP_PPT[t])
    else:
        ERRORS.append(f'unhandled cpp {mid} {t}')

MATLAB_MAP = {
    '第0章 MATLAB概述': '第00章_MATLAB概述_课件.ppt',
    '第1章 MATLAB R2010a环境_1': '第01章_MATLAB_R2010a环境_课件.ppt',
    '第2章 MATLAB数值计算_2': '第02章_MATLAB数值计算_课件.ppt',
    '第3章 MATLAB符号计算_1': '第03章_MATLAB符号计算_课件.ppt',
    '第4章 MATLAB计算的可视化和GUI设计': '第04章_MATLAB计算的可视化和GUI设计_课件.ppt',
    '第5章 MATLAB程序设计': '第05章_MATLAB程序设计_课件.ppt',
}
for m in items(C_SCRIPT, 'MATLAB'):
    if m['title'] in MATLAB_MAP:
        put(m['id'], '课件', MATLAB_MAP[m['title']])
    else:
        ERRORS.append(f'unhandled matlab {m["id"]} {m["title"]}')

for m in items(C_SCRIPT, '利用Python脚本计算安大教务系统GPA'):
    put(m['id'], '代码与项目', 'README.md')
for m in items(C_SCRIPT, '利用python获取平时分'):
    t = m['title']
    if t == 'README':
        put(m['id'], '代码与项目', 'README.md')
    elif t == '查平时分':
        put(m['id'], '代码与项目', '查平时分.py')
    else:
        ERRORS.append(f'unhandled py score {m["id"]} {t}')

for m in items(C_SCRIPT, '学习工具与教程'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    if t == 'Git使用教程':
        put(mid, '经验与攻略', 'Git使用教程.md')
    elif t == 'Markdown速成指南':
        put(mid, '经验与攻略', 'Markdown速成指南.md')
    elif t == '找电子书':
        put(mid, '经验与攻略', '找电子书.md')
    elif rel.startswith('Vscode配置/'):
        sub = rel.rsplit('/', 1)[0]
        put(mid, '经验与攻略', 'readme.md', subdir=sub)
    else:
        ERRORS.append(f'unhandled tools tutorial {mid} {t}')

for m in items(C_SCRIPT, '将PPT转成PDF脚本'):
    t = m['title']
    if t == 'README':
        put(m['id'], '代码与项目', 'README.md')
    elif t == 'PPT-PDF转换':
        put(m['id'], '代码与项目', 'PPT-PDF转换.py')
    else:
        ERRORS.append(f'unhandled ppt script {m["id"]} {t}')

# ============================================================
# 工具与模板/学生手册与培养方案
# ============================================================
for m in items(C_HANDBOOK, '培养方案'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    sub = '电气工程与自动化学院' if rel.startswith('电气工程与自动化学院培养方案/') else ''
    s = t
    s = s.replace('(老版方案）', '_老版').replace('（老版方案）', '_老版')
    s = re.sub(r'\s+', '', s)
    s = s.replace('（', '_').replace('）', '').replace('(', '_').replace(')', '')
    s = re.sub(r'_+', '_', s).strip('_')
    if s == '专业简介电气工程与自动化学院':
        s = '专业简介_电气工程与自动化学院'
    put(mid, '文书与模板', s + '.pdf', subdir=sub)

for m in items(C_HANDBOOK, '学校文件'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    sub = rel.rsplit('/', 1)[0] if '/' in rel else ''
    s = t.replace('《', '《').replace('》', '》')
    put(mid, '文书与模板', s + ext_of(m), subdir=sub)

for m in items(C_HANDBOOK, '学生手册'):
    t, mid, rel = m['title'], m['id'], m['relpath']
    if t == '2021版学生手册':
        put(mid, '文书与模板', '2021版学生手册.pdf')
    elif t == '2024版学生手册':
        put(mid, '文书与模板', '2024版学生手册.docx')
    elif t == 'README':
        put(mid, '其他', 'README.md')
    elif t == '学生手册考试题库-判断题（2017.11.3.）(1)':
        put(mid, '习题与答案', '学生手册考试题库_判断题_2017-11-03.doc')
    elif t == '学生手册考试题库-单选题（2017.11.3.）':
        put(mid, '习题与答案', '学生手册考试题库_单选题_2017-11-03.doc')
    elif t == '学生手册考试题库-多选题（2017.11.3.）(1)':
        put(mid, '习题与答案', '学生手册考试题库_多选题_2017-11-03.docx')
    elif t == '安徽大学学生手册（压缩可搜索）':
        put(mid, '文书与模板', '安徽大学学生手册_压缩可搜索.pdf')
    elif t == '进阶版最终版':
        put(mid, '文书与模板', '学生手册_进阶版.pdf')
    else:
        ERRORS.append(f'unhandled handbook {mid} {t}')

# ============================================================
# 工具与模板/实验报告与课程设计模板
# ============================================================
for m in items(C_REPORT, '实验报告模板'):
    t, mid = m['title'], m['id']
    if t == '人工智能学院实验报告模板':
        put(mid, '文书与模板', f'人工智能学院实验报告模板{ext_of(m)}')
    else:
        ERRORS.append(f'unhandled report tpl {mid} {t}')

for m in items(C_REPORT, '电院实验报告 LaTeX 模板'):
    mid, rel = m['id'], m['relpath']
    sub = rel.rsplit('/', 1)[0] if '/' in rel else ''
    base = rel.rsplit('/', 1)[-1]
    if base == '.gitignore':
        name = 'gitignore'
    else:
        name = base
    put(mid, '文书与模板', name, subdir=sub)

# ============================================================
# 工具与模板/论文模板
# ============================================================
THESIS_UG = {
    '人工智能学院/安徽大学本科毕业论文（设计、创作）写作模板(1).doc': ('人工智能学院', '安徽大学本科毕业论文（设计、创作）写作模板.doc'),
    '人工智能学院/安徽大学本科生毕业论文撰写规范示范(1).doc': ('人工智能学院', '安徽大学本科生毕业论文撰写规范示范.doc'),
    '人工智能学院/本科毕业论文自制样式模板.docx': ('人工智能学院', '本科毕业论文自制样式模板.docx'),
    '安徽大学本科毕业论文（设计、创作）撰写规范.docx': ('', '安徽大学本科毕业论文（设计、创作）撰写规范.docx'),
    '安徽大学本科毕业论文（设计、创作）模板.docx': ('', '安徽大学本科毕业论文（设计、创作）模板.docx'),
}
for m in items(C_THESIS, '本科毕业论文模板'):
    rel = m['relpath']
    if rel in THESIS_UG:
        sub, name = THESIS_UG[rel]
        put(m['id'], '文书与模板', name, subdir=sub)
    else:
        ERRORS.append(f'unhandled ug thesis {m["id"]} {rel}')

for m in items(C_THESIS, '硕士学位论文 LaTeX 模板'):
    mid, rel = m['id'], m['relpath']
    sub = rel.rsplit('/', 1)[0] if '/' in rel else ''
    base = rel.rsplit('/', 1)[-1]
    put(mid, '文书与模板', base, subdir=sub)

# ============================================================
# 版权待确认/教材与电子书
# ============================================================
BOOK_MAP = {
    'Python极简讲义：一本书入门数据分析与机器学习（张玉宏）.zip': ('', 'Python极简讲义_一本书入门数据分析与机器学习_张玉宏.zip'),
    '大二上/大学物理实验.pdf': ('大二上', '大学物理实验.pdf'),
    '大二上/数学物理方法.pdf': ('大二上', '数学物理方法.pdf'),
    '大二上/数学物理方法习题全解电子书.pdf': ('大二上', '数学物理方法习题全解.pdf'),
    '大二上/概率论与数理统计.pdf': ('大二上', '概率论与数理统计.pdf'),
    '大二上/线性代数.pdf': ('大二上', '线性代数.pdf'),
    '大二上/线性代数（第5版） (Gilbert Strang (吉尔伯特·斯特朗）) (Z-Library).pdf': ('大二上', '线性代数_第5版_Gilbert_Strang.pdf'),
    '大二上/量子力学基础与固体物理学.pdf': ('大二上', '量子力学基础与固体物理学.pdf'),
    '大二下/信号与系统/13262451_信号与系统  上  同步辅导及习题全解.pdf': ('大二下/信号与系统', '信号与系统_上册_同步辅导及习题全解.pdf'),
    '大二下/信号与系统/信号与系统  下  同步辅导及习题全解 -- 孙雨雷主编 -- 2012 -- 北京：中国水利水电出版社 -- 9787508498706 -- 8f190e4319a20da0f73f88e5cb610a34 -- Anna’s Archive_2.pdf': ('大二下/信号与系统', '信号与系统_下册_同步辅导及习题全解_孙雨雷_2012.pdf'),
    '大二下/信号与系统/信号与系统(第三版)习题解析 (谷源涛) .pdf': ('大二下/信号与系统', '信号与系统_第三版_习题解析_谷源涛.pdf'),
    '大二下/信号与系统/信号与系统第三版上册 (郑君里 应启珩 杨为理) .pdf': ('大二下/信号与系统', '信号与系统_第三版_上册_郑君里_应启珩_杨为理.pdf'),
    '大二下/信号与系统/信号与系统第三版下册 (郑君里 应启珩 杨为理) .pdf': ('大二下/信号与系统', '信号与系统_第三版_下册_郑君里_应启珩_杨为理.pdf'),
    '大二下/信号与系统/信号与系统（第2版） (奥本海姆（刘树棠译）) .pdf': ('大二下/信号与系统', '信号与系统_第2版_奥本海姆_刘树棠译.pdf'),
    '大二下/半导体物理/eetop.cn_00_2半导体物理学_刘恩科_习题答案.pdf': ('大二下/半导体物理', '半导体物理学_刘恩科_习题答案.pdf'),
    '大二下/半导体物理/刘恩科半导体物理第八版课后习题答案.pdf': ('大二下/半导体物理', '半导体物理学_第八版_刘恩科_课后习题答案.pdf'),
    '大二下/半导体物理/半导体物理学 学习题集及详解.pdf': ('大二下/半导体物理', '半导体物理学_习题集及详解.pdf'),
    '大二下/半导体物理/半导体物理学第8版刘恩科部分习题答案.doc': ('大二下/半导体物理', '半导体物理学_第八版_刘恩科_部分习题答案.doc'),
    '大二下/半导体物理/半导体物理学第8版刘恩科部分习题答案.docx-原创力文档.pdf': ('大二下/半导体物理', '半导体物理学_第八版_刘恩科_部分习题答案_文档转换版.pdf'),
    '大二下/半导体物理/半导体物理学（第8版） (刘恩科 朱秉升 罗晋生 等) .pdf': ('大二下/半导体物理', '半导体物理学_第8版_刘恩科_朱秉升_罗晋生.pdf'),
    '大二下/半导体物理/教材-半导体物理学(刘恩科)第七版_完整课后题答案.pdf': ('大二下/半导体物理', '半导体物理学_第七版_刘恩科_完整课后题答案.pdf'),
    '大二下/电磁场与电磁波.md': ('大二下', '电磁场与电磁波_未上传说明.md'),
    '大二下/离散数学/离散数学可搜索版.pdf': ('大二下/离散数学', '离散数学_可搜索版.pdf'),
    '大二下/离散数学/离散数学题解（第五版） -- 耿素云、屈婉玲、张立昂 -- 第五版, 2013 -- 清华大学出版社.pdf': ('大二下/离散数学', '离散数学题解_第五版_耿素云_屈婉玲_张立昂_2013.pdf'),
    '大二下/离散数学/离散数学题解（第六版）_1-30.pdf': ('大二下/离散数学', '离散数学题解_第六版_1-30.pdf'),
    '大二下/离散数学/离散数学（第六版） (耿素云 屈婉玲 张立昂).pdf': ('大二下/离散数学', '离散数学_第六版_耿素云_屈婉玲_张立昂.pdf'),
    'CMOS.Allen.pdf': ('', 'CMOS_Allen.pdf'),
    'Gray.pdf': ('', 'Gray.pdf'),
    '.keep': ('', '模电四大圣经_目录占位'),
}
for m in items(C_BOOK, 'Python选修课教材'):
    rel = m['relpath']
    if rel in BOOK_MAP:
        sub, name = BOOK_MAP[rel]
        put(m['id'], '教材', name, subdir=sub)
    else:
        ERRORS.append(f'unhandled book py {m["id"]} {rel}')

for m in items(C_BOOK, '安大课本电子书'):
    rel = m['relpath']
    if rel in BOOK_MAP:
        sub, name = BOOK_MAP[rel]
        put(m['id'], '教材', name, subdir=sub)
    else:
        ERRORS.append(f'unhandled book ahu {m["id"]} {rel}')

for m in items(C_BOOK, '模电四大圣经'):
    rel = m['relpath']
    if rel in BOOK_MAP:
        sub, name = BOOK_MAP[rel]
        put(m['id'], '教材', name, subdir=sub)
    else:
        ERRORS.append(f'unhandled book modian {m["id"]} {rel}')

# ============================================================
# 完整性检查与输出
# ============================================================
missing = [m for m in MS if m['id'] not in OUT]
if missing:
    print('MISSING', len(missing))
    for m in missing[:80]:
        print(' ', m['id'], '|', m['category'], '|', m['course'], '|', m['title'], '|', m['relpath'])
if ERRORS:
    print('ERRORS', len(ERRORS))
    for e in ERRORS[:80]:
        print(' ', e)
if missing or ERRORS:
    sys.exit(1)

notes = (
    '数学与统计/物理与光电/文典学院按课程—类型整理；试卷统一为 '
    '<年份>_<学期>_<期中/期末/模拟>_<课程>_<卷型>_<试卷|答案|试卷及答案>；'
    '同场同卷的试卷与答案共用 dedupe_key；实变函数期中基础数学两条同内容文件保留一条并标 duplicate_of；'
    '高等代数同名多版本自动加 _版本2。'
    'LaTeX 实验报告/硕士论文模板与 Vscode 配置说明保留原相对目录（subdir）；'
    '电院 LaTeX 模板中的 .gitignore 因校验禁止点开头文件名，改为 gitignore。'
    '版权待确认/教材与电子书共 29 条统一归教材并清理书名；其中电磁场与电磁波.md 为“书太大未上传”的说明、模电 .keep 为占位文件，保留说明文件名。'
    '概率论历年试卷中的成绩登记表/补考成绩单/试卷统计分析表含学生信息，归其他，文件名不回写个人姓名。'
)

result = {
    'batch': INP['batch'],
    'notes': notes,
    'course_map': {},
    'materials': {m['id']: OUT[m['id']] for m in MS},
}
os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
with open(OUT_PATH, 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=1)
print('OK', len(result['materials']))
