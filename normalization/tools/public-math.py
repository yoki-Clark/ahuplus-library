# -*- coding: utf-8 -*-
"""生成 public-math 批次（高等数学 / 线性代数 / 概率论与数理统计）的精细化整理映射。"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INP = os.path.join(ROOT, 'normalization', 'batches_input', 'public-math.json')
OUT = os.path.join(ROOT, 'normalization', 'batches', 'public-math.json')

inp = json.load(open(INP, encoding='utf-8'))
materials = inp['materials']
by_id = {m['id']: m for m in materials}
result = {}
used = set()


def setm(m, dtype, volume='', period='', year='', name='', subdir='', dedupe_key='', duplicate_of=''):
    mid = m['id']
    assert mid not in used, f'duplicate assign {mid} {m["relpath"]}'
    used.add(mid)
    result[mid] = {
        'type': dtype,
        'volume': volume,
        'period': period,
        'year': year,
        'subdir': subdir,
        'name': name,
        'dedupe_key': dedupe_key,
        'duplicate_of': duplicate_of,
    }


def acad_year(year):
    """YYYY-YYYY 原样；单年 YYYY 视为该学年起始年 -> YYYY-(YYYY+1)。"""
    if not year:
        return ''
    if re.fullmatch(r'\d{4}-\d{4}', year):
        return year
    if re.fullmatch(r'\d{4}', year):
        return f'{year}-{int(year)+1}'
    return year


def exam(m, dtype, volume, period, year, sem, code, juan='', qual='', kind='试卷',
         prefix=None, key_theme=None, key_year=None, dedupe_key=None, name_override=None,
         duplicate_of='', suffix=''):
    parts = []
    if prefix is not None:
        if prefix:
            parts.append(prefix)
    elif year:
        parts.append(f'{year}学年')
    for p in (sem, period, code, juan, qual):
        if p:
            parts.append(p)
    if kind:
        parts.append(kind)
    if suffix:
        parts.append(suffix)
    name = name_override if name_override is not None else '_'.join(parts) + m['ext']
    if dedupe_key is None:
        ky = key_year if key_year is not None else acad_year(year)
        if ky and code:
            kt = key_theme if key_theme is not None else juan
            dedupe_key = '|'.join([code, ky, sem, period, kt])
        else:
            dedupe_key = ''
    setm(m, dtype, volume=volume, period=period, year=year, name=name,
         dedupe_key=dedupe_key, duplicate_of=duplicate_of)


def find(rel):
    for m in materials:
        if m['relpath'] == rel:
            return m
    raise KeyError(rel)


def find_id(mid):
    return by_id[mid]


# ============================================================================
# 线性代数
# ============================================================================
LA = '线性代数'


def la_exam(m, year, sem, period, code, juan='', kind='试卷', qual='', dtype=None,
            key_theme=None, duplicate_of='', name_override=None, suffix=''):
    if dtype is None:
        dtype = '答案与解析' if kind == '答案' else '试卷'
    exam(m, dtype, '', period, year, sem, code, juan=juan, qual=qual, kind=kind,
         key_theme=key_theme, dedupe_key=None if name_override is None else '',
         name_override=name_override, duplicate_of=duplicate_of, suffix=suffix)


def build_la():
    # 非试卷
    setm(find('2023-2024-1期末考试线性代数A考核范围（教师）.docx'), '笔记与复习',
         year='2023-2024', name='线代A_2023-2024-1_考核范围.docx')
    setm(find('README.md'), '其他', name='README.md') if False else None
    # README.md 有两个在概率批，这里单独按 id
    for m in materials:
        if m['course'] == LA and m['relpath'] == 'README.md':
            setm(m, '其他', name='README.md')
    setm(find('一个不错的GitHub线代仓库.md'), '其他', name='一个不错的GitHub线代仓库.md')
    setm(find('二次型和矩阵合同 - _yanghh - 博客园 (2024_1_7 11_04_58).html'),
         '笔记与复习', name='二次型和矩阵合同_博客园.html')
    setm(find('如何形象地理解矩阵的相似与合同？ - 知乎 (2024_1_7 10_59_06).html'),
         '笔记与复习', name='如何形象地理解矩阵的相似与合同_知乎.html')
    setm(find('线代答案——练习册.pdf'), '习题与答案', name='线代练习册_答案.pdf')
    setm(find('线性代数的几何意义.pdf'), '教材', name='线性代数的几何意义.pdf')

    # 2020-2021 第 1 学期 A/B 卷
    la_exam(find('线代A（A卷）.pdf'), '2020-2021', '第一学期', '期末', '线代A', 'A卷')
    la_exam(find('线代A（A卷答案）.pdf'), '2020-2021', '第一学期', '期末', '线代A', 'A卷', '答案')
    la_exam(find('线代A（B卷）.pdf'), '2020-2021', '第一学期', '期末', '线代A', 'B卷')
    la_exam(find('线代A（B卷答案）.pdf'), '2020-2021', '第一学期', '期末', '线代A', 'B卷', '答案')

    # 2019-2020 第 1 学期 线代B（A卷）
    la_exam(find('19-20线代B.doc.pdf'), '2019-2020', '第二学期', '期末', '线代B', 'A卷')
    la_exam(find('19-20线代B 答案.pdf'), '2019-2020', '第二学期', '期末', '线代B', 'A卷', '答案')
    # 2018-2019 第 2 学期 线代B A卷
    la_exam(find('《线性代数B》A卷.PDF'), '2018-2019', '第二学期', '期末', '线代B', 'A卷')
    la_exam(find('《线性代数B》A卷答案.PDF'), '2018-2019', '第二学期', '期末', '线代B', 'A卷', '答案')

    # 根目录 Internet 文档版 2022-2023-1 与 24-25-1（与 cs PDF 互补版本）
    la_exam(find('2022-2023-1线代A（A卷）/2022-2023-1线代A（A卷）.docx'),
            '2022-2023', '第一学期', '期末', '线代A', 'A卷')
    la_exam(find('2022-2023-1线代A（A卷）/2022-2023-1线代A（A卷）参考答案.docx'),
            '2022-2023', '第一学期', '期末', '线代A', 'A卷', '答案')
    la_exam(find('24-25-1《线性代数A》期末/24-25-1《线性代数A》期末.docx'),
            '2024-2025', '第一学期', '期末', '线代A', 'A卷')
    la_exam(find('24-25-1《线性代数A》期末/24-25-1《线性代数A》期末答案.docx'),
            '2024-2025', '第一学期', '期末', '线代A', 'A卷', '答案')
    la_exam(find('《线性代数A》23-24-1（A卷）/《线性代数A》23-24-1（A卷）.docx'),
            '2023-2024', '第一学期', '期末', '线代A', 'A卷')
    la_exam(find('《线性代数A》23-24-1（A卷）/《线性代数A》23-24-1(A卷)答案.docx'),
            '2023-2024', '第一学期', '期末', '线代A', 'A卷', '答案')

    # 压缩包
    setm(find('20-21线代A试卷及参考解答.rar'), '试卷', period='期末', year='2020-2021',
         name='2020-2021学年_期末_线代A_试卷及答案.rar')
    setm(find('21-22线代A试卷及参考解答.rar'), '试卷', period='期末', year='2021-2022',
         name='2021-2022学年_期末_线代A_试卷及答案.rar')
    setm(find('22-23线代A试卷及参考解答.rar'), '试卷', period='期末', year='2022-2023',
         name='2022-2023学年_期末_线代A_试卷及答案.rar')
    setm(find('《线性代数A》23-24-1模拟题.rar'), '试卷', period='模拟', year='2023-2024',
         name='2023-2024学年_第一学期_模拟_线代A_试卷.rar')
    setm(find('期中试卷及答案.rar'), '试卷', period='期中',
         name='线代A_期中试卷及答案_2020-2022.rar')
    setm(find('期末试卷及答案.rar'), '试卷', period='期末',
         name='线代A_期末试卷及答案_2020-2022.rar')

    # 期中试卷
    la_exam(find('期中试卷/2017-2018-1线代A期中试卷.pdf'), '2017-2018', '第一学期', '期中', '线代A')
    la_exam(find('期中试卷/2017-2018-1线代A期中试卷答案.pdf'), '2017-2018', '第一学期', '期中', '线代A', kind='答案')
    la_exam(find('期中试卷/2019-2020-1线代A期中试卷.PDF'), '2019-2020', '第一学期', '期中', '线代A')
    la_exam(find('期中试卷/2019-2020-1线代A期中答案.pdf'), '2019-2020', '第一学期', '期中', '线代A', kind='答案')
    la_exam(find('线代期中A卷19-20答案.pdf'), '2019-2020', '第一学期', '期中', '线代A', kind='答案')
    la_exam(find('期中试卷/2020-2021-1线代A期中试卷.pdf'), '2020-2021', '第一学期', '期中', '线代A', 'A卷')
    la_exam(find('期中试卷/2020-2021-1线代A期中试卷答案.pdf'), '2020-2021', '第一学期', '期中', '线代A', 'A卷', '答案')
    la_exam(find('期中试卷/2021-2022-1线代A期中试卷.pdf'), '2021-2022', '第一学期', '期中', '线代A', 'A卷')
    la_exam(find('期中试卷/2021-2022-1线代A期中试卷答案.pdf'), '2021-2022', '第一学期', '期中', '线代A', 'A卷', '答案')
    la_exam(find('期中试卷/2021-2022-2线代A期中试卷.pdf'), '2021-2022', '第二学期', '期中', '线代A')
    la_exam(find('期中试卷/2021-2022-2线代A期中试卷答案.pdf'), '2021-2022', '第二学期', '期中', '线代A', kind='答案')
    la_exam(find('期中试卷/2022-2023-1线代A期中试卷.pdf'), '2022-2023', '第一学期', '期中', '线代A')
    la_exam(find('期中试卷/2022-2023-1线代A 期中答案.pdf'), '2022-2023', '第一学期', '期中', '线代A', kind='答案')
    la_exam(find('期中试卷/2022-2023-2线代A期中试卷.pdf'), '2022-2023', '第二学期', '期中', '线代A')
    la_exam(find('期中试卷/2022-2023-2线代A期中试卷答案.pdf'), '2022-2023', '第二学期', '期中', '线代A', kind='答案')
    la_exam(find('期中试卷/2023-2024-1线代A期中试卷.pdf'), '2023-2024', '第一学期', '期中', '线代A')
    la_exam(find('期中试卷/2023-2024-1线代A期中试卷答案.pdf'), '2023-2024', '第一学期', '期中', '线代A', kind='答案')
    la_exam(find('期中试卷/2023-2024-2线代A期中试卷.pdf'), '2023-2024', '第二学期', '期中', '线代A')
    la_exam(find('期中试卷/2023-2024-2线代A期中试卷答案.pdf'), '2023-2024', '第二学期', '期中', '线代A', kind='答案')
    la_exam(find('线代期中/23-24-2《线性代数A》期中答案-定稿.pdf'), '2023-2024', '第二学期', '期中', '线代A', kind='答案')
    la_exam(find('期中试卷/24-25-1《线性代数A》期中.pdf'), '2024-2025', '第一学期', '期中', '线代A')
    la_exam(find('期中试卷/24-25-1《线性代数A》期中答案.pdf'), '2024-2025', '第一学期', '期中', '线代A', kind='答案')

    # 期末试卷
    la_exam(find('期末试卷/2015-2016-1线代A(三）A卷.pdf'), '2015-2016', '第一学期', '期末', '线代A', 'A卷')
    la_exam(find('期末试卷/2015-2016-1线代A(三)A卷答案.pdf'), '2015-2016', '第一学期', '期末', '线代A', 'A卷', '答案')
    la_exam(find('期末试卷/2016-2017-1A(三)线代A卷.pdf'), '2016-2017', '第一学期', '期末', '线代A', 'A卷')
    la_exam(find('期末试卷/2016-2017-1A(三)线代A卷答案.pdf'), '2016-2017', '第一学期', '期末', '线代A', 'A卷', '答案')
    la_exam(find('期末试卷/2019-2020-1线代A期末试卷.PDF'), '2019-2020', '第一学期', '期末', '线代A', 'A卷')
    la_exam(find('期末试卷/2019-2020-1线代A期末试卷答案.pdf'), '2019-2020', '第一学期', '期末', '线代A', 'A卷', '答案')
    la_exam(find('2019-2020-1线性代数A/19-20(1)线性代数A(A卷)答案1.pdf'), '2019-2020', '第一学期', '期末', '线代A', 'A卷', '答案')
    la_exam(find('期末试卷/2019-2020-1线性代数A（B卷）答案.pdf'), '2019-2020', '第一学期', '期末', '线代A', 'B卷', '答案')
    la_exam(find('期末试卷/2019-2020-2线代A期末试卷.pdf'), '2019-2020', '第二学期', '期末', '线代A', 'A卷')
    la_exam(find('期末试卷/2019-2020-2线代A期末试卷答案.pdf'), '2019-2020', '第二学期', '期末', '线代A', 'A卷', '答案')
    la_exam(find('期末试卷/2019-2020-2线代B期末模拟试卷(一).pdf'), '2019-2020', '第二学期', '模拟', '线代B', '卷一')
    la_exam(find('期末试卷/2019-2020-2线代B期末模拟试卷(一)答案.pdf'), '2019-2020', '第二学期', '模拟', '线代B', '卷一', '答案')
    la_exam(find('期末试卷/2019-2020-2线代B期末模拟试卷(二).pdf'), '2019-2020', '第二学期', '模拟', '线代B', '卷二')
    la_exam(find('期末试卷/2019-2020-2线代B期末模拟试卷(二)答案.pdf'), '2019-2020', '第二学期', '模拟', '线代B', '卷二', '答案')
    la_exam(find('期末试卷/2020-2021-2线代A期末试卷.pdf'), '2020-2021', '第二学期', '期末', '线代A', 'A卷')
    la_exam(find('期末试卷/2020-2021-2线代A期末试卷答案.pdf'), '2020-2021', '第二学期', '期末', '线代A', 'A卷', '答案')
    la_exam(find('期末试卷/2021-2022-1线代A期末试卷.pdf'), '2021-2022', '第一学期', '期末', '线代A', 'A卷')
    la_exam(find('期末试卷/2021-2022-1线代A期末试卷答案.pdf'), '2021-2022', '第一学期', '期末', '线代A', 'A卷', '答案')
    la_exam(find('期末试卷/2021-2022-2线代A期末试卷.pdf'), '2021-2022', '第二学期', '期末', '线代A', 'A卷')
    la_exam(find('期末试卷/2021-2022-2线代A期末试卷答案.pdf'), '2021-2022', '第二学期', '期末', '线代A', 'A卷', '答案')
    la_exam(find('期末试卷/2022-2023-1线代A期末试卷.pdf'), '2022-2023', '第一学期', '期末', '线代A', 'A卷')
    la_exam(find('期末试卷/2022-2023-1线代A期末试卷参考答案.pdf'), '2022-2023', '第一学期', '期末', '线代A', 'A卷', '答案')
    la_exam(find('期末试卷/2022-2023-2-线代A期末试卷A卷.pdf'), '2022-2023', '第二学期', '期末', '线代A', 'A卷')
    la_exam(find('期末试卷/2022-2023-2-线代A期末试卷A卷答案.pdf'), '2022-2023', '第二学期', '期末', '线代A', 'A卷', '答案')
    la_exam(find('期末试卷/2022-2023-2线代A期末试卷B卷+答案.pdf'), '2022-2023', '第二学期', '期末', '线代A', 'B卷', '试卷及答案')
    la_exam(find('期末试卷/2022-2023-2线代A期末试卷C卷+答案.pdf'), '2022-2023', '第二学期', '期末', '线代A', 'C卷', '试卷及答案')
    la_exam(find('期末试卷/2023-2024-1线代A期末试卷.pdf'), '2023-2024', '第一学期', '期末', '线代A', 'A卷')
    la_exam(find('期末试卷/2023-2024-1线代A期末试卷答案.pdf'), '2023-2024', '第一学期', '期末', '线代A', 'A卷', '答案')
    la_exam(find('期末试卷/2023-2024-1线代A模拟题（一）.pdf'), '2023-2024', '第一学期', '模拟', '线代A', '模拟题一')
    la_exam(find('期末试卷/2023-2024-1线代A模拟题（一）参考答案.pdf'), '2023-2024', '第一学期', '模拟', '线代A', '模拟题一', '答案')
    la_exam(find('期末试卷/2023-2024-1线代A模拟题（二）.pdf'), '2023-2024', '第一学期', '模拟', '线代A', '模拟题二')
    la_exam(find('期末试卷/2023-2024-1线代A模拟题（二）参考答案.pdf'), '2023-2024', '第一学期', '模拟', '线代A', '模拟题二', '答案')
    la_exam(find('期末试卷/2024-2025-1线代A期末试卷.pdf'), '2024-2025', '第一学期', '期末', '线代A', 'A卷')
    la_exam(find('期末试卷/2024-2025-1线代A期末试卷参考答案.pdf'), '2024-2025', '第一学期', '期末', '线代A', 'A卷', '答案')
    # 互联网线A：年份不确定，保留期末 + 互联网学院
    setm(find('期末试卷/互联网线A.PDF'), '试卷', period='期末',
         name='期末_线代A_互联网学院_试卷.pdf')


# ============================================================================
# 概率论与数理统计
# ============================================================================
PR = '概率论与数理统计'


def pr_exam(m, year, sem, period, code, juan='', kind='试卷', qual='', dtype=None,
            key_theme=None, duplicate_of='', name_override=None, suffix=''):
    if dtype is None:
        dtype = '答案与解析' if kind == '答案' else '试卷'
    exam(m, dtype, '', period, year, sem, code, juan=juan, qual=qual, kind=kind,
         key_theme=key_theme, dedupe_key=None if name_override is None else '',
         name_override=name_override, duplicate_of=duplicate_of, suffix=suffix)


def build_pr():
    # ---------- 非试卷 ----------
    setm(find('概率论资料说明.md'), '其他', name='概率论资料说明.md')
    # README：两个同名，按 repo/id 区分
    for m in materials:
        if m['course'] in (PR, '概率论A') and m['relpath'] in ('README.md', 'README__2.md'):
            if any(s['repo'] == 'ai' for s in m['sources']):
                setm(m, '其他', name='README_1.md')
            else:
                setm(m, '其他', name='README_2.md')
    setm(find('概率论与数理统计A-作业题(2).pdf'), '习题与答案', name='概率论与数理统计A_作业题.pdf')
    setm(find('概率统计习题解答（安大版理科教材）.pdf'), '教材', name='概率统计习题解答_安大版理科教材.pdf')
    setm(find('概率论1~3章习题册答案.pdf'), '习题与答案', name='概率论习题册答案_第1-3章.pdf')
    setm(find('概率论4~6章习题册答案.pdf'), '习题与答案', name='概率论习题册答案_第4-6章.pdf')
    setm(find('高等数学概率论与数理统计A期中考试范围.docx'), '笔记与复习',
         name='概率论与数理统计A_期中考试范围.docx')
    setm(find('复习资料/题目/概率论与数理统计a知识点数理.pdf'), '笔记与复习',
         name='概率论与数理统计A_知识点.pdf')
    setm(find('笔记/简明概率论讲义——安徽大学（2022）.pdf'), '课件',
         name='简明概率论讲义_安徽大学_2022.pdf')

    # 笔记/概A复习N.heic
    for m in materials:
        if m['relpath'].startswith('笔记/概A复习') and m['ext'] == '.heic':
            num = int(re.search(r'概A复习(\d+)\.heic$', m['relpath']).group(1))
            setm(m, '笔记与复习', name=f'概A复习{num:02d}.heic')

    # HTML 文章
    html_map = {
        '关于显著性检验，你想要的都在这儿了！！（基础篇） - Mario-Chao - 博客园 (2024_1_17 10_58_31).html':
            '关于显著性检验_基础篇_博客园.html',
        '如何理解 95_ 置信区间？ - 知乎 (2024_1_17 10_59_12).html':
            '如何理解95%置信区间_知乎.html',
        '统计学基础--点估计和区间估计 - 知乎 (2024_1_17 10_59_43).html':
            '统计学基础_点估计和区间估计_知乎.html',
        '统计学里频率学派(Frequentist)与贝叶斯(Bayesian)学派的区别和在机器学习中的应用 - 知乎 (2024_1_17 11_00_18).html':
            '统计学里频率学派与贝叶斯学派的区别和在机器学习中的应用_知乎.html',
        '贝叶斯学派与频率学派有何不同？ - 知乎 (2024_1_17 11_00_30).html':
            '贝叶斯学派与频率学派有何不同_知乎.html',
        '频率学派与贝叶斯学派（先验分布与后验分布，MLE和MAP） - Luv_GEM - 博客园 (2024_1_17 11_00_31).html':
            '频率学派与贝叶斯学派_先验分布与后验分布_MLE和MAP_博客园.html',
    }
    for rel, name in html_map.items():
        setm(find(rel), '笔记与复习', name=name)

    # PPT（中文课件）
    ppt_names = {
        'PPT/Chapter-6 Basic Concepts of Statistics- section1.pdf': '第6章_数理统计的基本概念_第1节_课件.pdf',
        'PPT/Chapter-6 Basic Concepts of Statistics- section2.pdf': '第6章_数理统计的基本概念_第2节_课件.pdf',
        'PPT/Chapter-6 Basic Concepts of Statistics- section3.pdf': '第6章_数理统计的基本概念_第3节_课件.pdf',
        'PPT/Chapter-7 Parameter estimation-section1.pdf': '第7章_参数估计_第1节_课件.pdf',
        'PPT/Chapter-7 Parameter estimation-section2.pdf': '第7章_参数估计_第2节_课件.pdf',
        'PPT/Chapter-7 Parameter estimation-section3.pdf': '第7章_参数估计_第3节_课件.pdf',
        'PPT/Chapter5  Large Number Law and Central Limit Theorem section1.pdf': '第5章_大数定律与中心极限定理_第1节_课件.pdf',
        'PPT/Chapter5 Large Number Law and Central Limit Theorem section2.pdf': '第5章_大数定律与中心极限定理_第2节_课件.pdf',
        'PPT/U3/Chapter-3_TwoormoreRandomVariableAndTheirProbabilityDistributions_section2.pdf': '第3章_多维随机变量及其分布_第2节_课件.pdf',
        'PPT/U3/Chapter-3_TwoormoreRandomVariableAndTheirProbabilityDistributions_section3.pdf': '第3章_多维随机变量及其分布_第3节_课件.pdf',
        'PPT/U3/Chapter-3_TwoormoreRandomVariableAndTheirProbabilityDistributions_section4.pdf': '第3章_多维随机变量及其分布_第4节_课件.pdf',
        'PPT/U4/Chapter-4 _NumericalCharacteristicsOfRandomVariables_section1.pdf': '第4章_随机变量的数字特征_第1节_课件.pdf',
        'PPT/U4/Chapter-4_NumericalCharacteristicsOfRandomVariables_section2-1.pdf': '第4章_随机变量的数字特征_第2节1_课件.pdf',
        'PPT/U4/Chapter-4_NumericalCharacteristicsOfRandomVariables_section2-2.pdf': '第4章_随机变量的数字特征_第2节2_课件.pdf',
    }
    for rel, name in ppt_names.items():
        setm(find(rel), '课件', name=name)

    # 通用资料（英文课件，张小玲）
    for m in materials:
        rel = m['relpath']
        if rel.startswith('通用资料/Chapter-1.'):
            n = rel.split('Chapter-1.')[1].replace('.pdf', '')
            setm(m, '课件', name=f'第1章_随机事件及其概率_1.{n}_课件.pdf')
        elif rel.startswith('通用资料/Chapter-2.'):
            n = rel.split('Chapter-2.')[1].replace('.pdf', '')
            setm(m, '课件', name=f'第2章_随机变量及其分布_2.{n}_课件.pdf')
        elif rel == '通用资料/Chapter-0.pdf':
            setm(m, '课件', name='第0章_课程介绍_课件.pdf')
        elif rel.startswith('通用资料/Chapter-3_NumericalCharacteristicsOfRandomVariables_section'):
            sec = rel.split('section')[1].replace('.pdf', '')
            setm(m, '课件', name=f'Chapter3_NumericalCharacteristicsOfRandomVariables_section{sec}_课件.pdf')
        elif rel.startswith('通用资料/Chapter-5 Basic Concepts of Statistics'):
            sec = rel.split('section')[1].replace('.pdf', '')
            setm(m, '课件', name=f'Chapter5_Basic_Concepts_of_Statistics_section{sec}_课件.pdf')
        elif rel.startswith('通用资料/Chapter-6 Parameter estimation-section'):
            sec = rel.split('section')[1].replace('.pdf', '')
            setm(m, '课件', name=f'Chapter6_Parameter_estimation_section{sec}_课件.pdf')
        elif rel.startswith('通用资料/Chapter4  Large Number Law and Central Limit Theorem section') or \
             rel.startswith('通用资料/Chapter4 Large Number Law and Central Limit Theorem section'):
            sec = rel.split('section')[1].replace('.pdf', '')
            setm(m, '课件', name=f'Chapter4_Large_Number_Law_and_Central_Limit_Theorem_section{sec}_课件.pdf')
        elif rel.startswith('通用资料/chapter-7 Hypothesis  test-section'):
            sec = rel.split('-section')[1].replace(' - new', '').replace('.pdf', '')
            setm(m, '课件', name=f'Chapter7_Hypothesis_test_section{sec}_课件.pdf')
        elif rel.startswith('通用资料/AMS归档/课件/Chapter'):
            ch = re.search(r'Chapter\s*(\d+)', rel).group(1)
            suffix = '-revised' if 'revised' in rel else ''
            topics = {
                '1': 'Describing_Data', '2': 'Probability', '3': 'Discrete_Distributions',
                '4': 'Continuous_Distributions', '5': 'Multiple_Random_Variables',
                '6': 'Sampling_Distributions', '7': 'Point_Estimation_and_Testing',
                '8': 'Inferences_Based_on_One_Sample', '9': 'Inferences_Based_on_Two_Samples',
            }
            setm(m, '课件', name=f'AMS310_Chapter{ch}_{topics[ch]}{suffix}_课件.pdf')
        elif rel.startswith('通用资料/SBIAHU_310_'):
            suf = rel.split('SBIAHU_310_')[1].replace('.pdf', '')
            setm(m, '课件', name=f'AMS310_Chapter3_Expectation_of_Random_Variables_{suf}_课件.pdf')
        elif rel.startswith('通用资料/Unit'):
            base = rel.split('/')[-1].replace('_', '_').replace('.pdf', '')
            setm(m, '习题与答案', name=f'{base}.pdf')

    # AMS 作业
    hw_names = {
        '通用资料/AMS归档/作业/hw1(1).docx': '概率论_AMS作业1.docx',
        '通用资料/AMS归档/作业/hw2_answers.docx': '概率论_AMS作业2_答案.docx',
        '通用资料/AMS归档/作业/hw3.docx': '概率论_AMS作业3.docx',
        '通用资料/AMS归档/作业/hw4.docx': '概率论_AMS作业4.docx',
        '通用资料/AMS归档/作业/hw5.docx': '概率论_AMS作业5.docx',
        '通用资料/AMS归档/作业/hw6.docx': '概率论_AMS作业6.docx',
        '通用资料/AMS归档/作业/hw7.docx': '概率论_AMS作业7.docx',
        '通用资料/AMS归档/作业/hw8.docx': '概率论_AMS作业8.docx',
        '通用资料/AMS归档/作业/hw9.docx': '概率论_AMS作业9.docx',
    }
    for rel, name in hw_names.items():
        setm(find(rel), '习题与答案', name=name)
    # 错放的无关 xlsx
    setm(find('通用资料/AMS归档/作业/8a277f24-ede7-4a7a-abd0-c231207d35bf.xlsx'), '其他',
         name='8a277f24-ede7-4a7a-abd0-c231207d35bf.xlsx')

    # Practice 作业 / 练习
    setm(find('Practice/题目/Practice.pdf'), '习题与答案', name='概率论_练习题.pdf')
    for i in range(1, 9):
        for m in materials:
            if m['relpath'].startswith(f'Practice/题目/作业{i}DDL'):
                setm(m, '习题与答案', name=f'概率论_作业{i}.pdf')

    # ---------- 试卷 / 答案 ----------
    # 2015-2016 / 2016-2017 高数 A(三)/B(三) 概率部分
    for yr, yy in [('2015-2016', '15-16'), ('2016-2017', '16-17')]:
        for prefix, code in [('A三', '概A'), ('B三', '概B')]:
            base = f'{yr}第一学期{prefix}概率试卷A'
            m = find(base + '.pdf')
            pr_exam(m, yr, '第一学期', '期末', code, 'A卷', '试卷')
            m2 = find(base + '答案.pdf')
            pr_exam(m2, yr, '第一学期', '期末', code, 'A卷', '答案')

    # 2018-2019 期末 A卷
    pr_exam(find('2018-2019概统A期末试卷.pdf'), '2018-2019', '第一学期', '期末', '概A', 'A卷', '试卷')
    pr_exam(find('期末/2018-1019-1-期末A-概率论.pdf'), '2018-2019', '第一学期', '期末', '概A', 'A卷', '试卷', suffix='版本2')
    pr_exam(find('试卷/2018-2019-1概率统计A期末考试试卷.pdf'), '2018-2019', '第一学期', '期末', '概A', 'A卷', '试卷', suffix='版本3')
    pr_exam(find('期末/18-19-1-概A期末试题（A卷）.pdf'), '2018-2019', '第一学期', '期末', '概A', 'A卷', '试卷', suffix='空文件')
    pr_exam(find('2018-2019期末考试卷参考答案-概率论与数理统计A.PDF'), '2018-2019', '第一学期', '期末', '概A', 'A卷', '答案')

    # 2019-2020 期中 A卷
    pr_exam(find('2019-2020概统A期中试卷+答案.pdf'), '2019-2020', '第一学期', '期中', '概A', 'A卷', '试卷及答案')
    pr_exam(find('试卷/2019-2020-1概率统计A期中考试试卷.pdf'), '2019-2020', '第一学期', '期中', '概A', 'A卷', '试卷')
    pr_exam(find('试卷/2019-2020-1概率统计A期中考试试卷答案.pdf'), '2019-2020', '第一学期', '期中', '概A', 'A卷', '答案')
    pr_exam(find('期中/19-20概率统计A期中试卷.pdf'), '2019-2020', '第一学期', '期中', '概A', 'A卷', '试卷', suffix='版本2')
    pr_exam(find('期中/19-20概率统计A期中试卷答案 .pdf'), '2019-2020', '第一学期', '期中', '概A', 'A卷', '答案', suffix='版本2')

    # 2019-2020 期末 A卷
    pr_exam(find('2019-2020概统A期末试卷.PDF'), '2019-2020', '第一学期', '期末', '概A', 'A卷', '试卷')
    pr_exam(find('2019-2020概统A期末试卷答案.pdf'), '2019-2020', '第一学期', '期末', '概A', 'A卷', '答案')
    pr_exam(find('Practice/题目/19-20(1)概率统计A（A卷）.pdf'), '2019-2020', '第一学期', '期末', '概A', 'A卷', '试卷及答案')

    # 2020-2021 期中 / 期末
    pr_exam(find('2020-2021概统A期中考试试卷.pdf'), '2020-2021', '第一学期', '期中', '概A')
    pr_exam(find('2020-2021概统A期中考试试卷参考答案.pdf'), '2020-2021', '第一学期', '期中', '概A', kind='答案')
    pr_exam(find('2020-2021概统A期末试卷.pdf'), '2020-2021', '第一学期', '期末', '概A', 'A卷')
    pr_exam(find('2020-2021概统A期末试卷答案.pdf'), '2020-2021', '第一学期', '期末', '概A', 'A卷', '答案')
    pr_exam(find('试卷/2020-2021-1概率统计A期末考试试卷.pdf'), '2020-2021', '第一学期', '期末', '概A', 'A卷', '试卷', suffix='版本2')

    # 2021-2022 期中 / 期末
    pr_exam(find('2021-2022概统A期中试卷.pdf'), '2021-2022', '第一学期', '期中', '概A')
    pr_exam(find('2021-2022概统A期中试卷答案.pdf'), '2021-2022', '第一学期', '期中', '概A', kind='答案')
    pr_exam(find('2021-2022概统A期末试卷.pdf'), '2021-2022', '第一学期', '期末', '概A', 'A卷')
    pr_exam(find('2021-2022概统A期末试卷答案.pdf'), '2021-2022', '第一学期', '期末', '概A', 'A卷', '答案')
    pr_exam(find('试卷/2021-2022-1概率统计A期末考试试卷.pdf'), '2021-2022', '第一学期', '期末', '概A', 'A卷', '试卷', suffix='版本2')
    pr_exam(find('试卷/2021-2022-1概率统计A期末考试试卷参考答案.pdf'), '2021-2022', '第一学期', '期末', '概A', 'A卷', '答案', suffix='版本2')
    pr_exam(find('试卷/题目/21-22-1概率论与数理统计A期末（A卷）参考答案.pdf'), '2021-2022', '第一学期', '期末', '概A', 'A卷', '答案',
            duplicate_of='m_8ec36cb374286cf7')
    # B卷（实际标题为 概率论与数理统计A B卷）
    pr_exam(find('试卷/2021-2022-1概率统计B期末考试试卷.pdf'), '2021-2022', '第一学期', '期末', '概A', 'B卷')
    pr_exam(find('试卷/2021-2022-1概率统计B期末考试试卷参考答案.pdf'), '2021-2022', '第一学期', '期末', '概A', 'B卷', '答案')
    pr_exam(find('试卷/期末/21-22-1概率论A期末（B卷）.pdf'), '2021-2022', '第一学期', '期末', '概A', 'B卷', '试卷', suffix='版本2')

    # 2022-2023 期中（中文 A 卷）
    pr_exam(find('2022-2023第一学期《概率统计A》期中考试试卷（修改版）(1).pdf'), '2022-2023', '第一学期', '期中', '概A')
    pr_exam(find('2022-2023第一学期《概率统计A》期中考试试卷参考答案（修改版）(1).pdf'), '2022-2023', '第一学期', '期中', '概A', kind='答案')
    pr_exam(find('概率论期中考试/22-23(1)概A期中考试试卷参考答案.pdf'), '2022-2023', '第一学期', '期中', '概A', kind='答案',
            duplicate_of='m_565a935e91b8b2c2')
    # 2022-2023 期末 A/B 卷
    pr_exam(find('2022-2023第一学期《概率统计A》期末考试试卷 -终版.pdf'), '2022-2023', '第一学期', '期末', '概A', 'A卷')
    pr_exam(find('2022-2023第一学期《概率统计A》期末考试试卷参考答案 - 最终版.pdf'), '2022-2023', '第一学期', '期末', '概A', 'A卷', '答案')
    pr_exam(find('试卷/题目/2022-2023第一学期《概率统计A》期末考试试卷参考答案 - 最终版.pdf'), '2022-2023', '第一学期', '期末', '概A', 'A卷', '答案',
            duplicate_of='m_3c6466cee3127422')
    pr_exam(find('期末/22-23-1-概A期末试题（B卷）.pdf'), '2022-2023', '第一学期', '期末', '概A', 'B卷')
    pr_exam(find('期末/22-23-1-概A期末B卷参考答案.pdf'), '2022-2023', '第一学期', '期末', '概A', 'B卷', '答案')

    # 2023-2024 模拟题一/二（+ 答案解析、SBI 副本、水印版）
    pr_exam(find('2023-2024概A期末复习模拟题一.pdf'), '2023-2024', '第一学期', '模拟', '概A', '模拟题一')
    pr_exam(find('2023-2024概A期末复习模拟题一答案解析 .pdf'), '2023-2024', '第一学期', '模拟', '概A', '模拟题一', '答案')
    pr_exam(find('复习资料/题目/23期末复习模拟题一.pdf'), '2023-2024', '第一学期', '模拟', '概A', '模拟题一',
            duplicate_of='m_925e257d6faf10b9')
    pr_exam(find('2023-2024概A期末复习模拟题二.pdf'), '2023-2024', '第一学期', '模拟', '概A', '模拟题二')
    pr_exam(find('2023-2024概A期末复习模拟题二答案解析 .pdf'), '2023-2024', '第一学期', '模拟', '概A', '模拟题二', '答案')
    pr_exam(find('复习资料/题目/23期末复习模拟题二.pdf'), '2023-2024', '第一学期', '模拟', '概A', '模拟题二',
            duplicate_of='m_4280958869ce9fe4')
    pr_exam(find('复习资料/题目/23期末复习模拟题二_加水印.pdf'), '2023-2024', '第一学期', '模拟', '概A', '模拟题二',
            duplicate_of='m_4280958869ce9fe4')

    # 2023-2024 期中 / 期末 A/B 卷
    pr_exam(find('2023-2024概统A期中试卷.pdf'), '2023-2024', '第一学期', '期中', '概A')
    pr_exam(find('2023-2024概统A期中试卷答案.pdf'), '2023-2024', '第一学期', '期中', '概A', kind='答案')
    pr_exam(find('2023-2024概统A期末试卷.pdf'), '2023-2024', '第一学期', '期末', '概A', 'A卷')
    pr_exam(find('2023-2024概统A期末试卷答案.pdf'), '2023-2024', '第一学期', '期末', '概A', 'A卷', '答案')
    pr_exam(find('期末/23-24-1-概A期末试题（B卷）.pdf'), '2023-2024', '第一学期', '期末', '概A', 'B卷')
    pr_exam(find('试卷/期末/23-24-1-概A期末试题（B卷）.pdf'), '2023-2024', '第一学期', '期末', '概A', 'B卷', '试卷', suffix='版本2')
    pr_exam(find('期末/23-24-1-概A期末B卷参考答案.pdf'), '2023-2024', '第一学期', '期末', '概A', 'B卷', '答案')

    # 2024-2025 期中 / 期末
    pr_exam(find('2024-2025概统A期中试卷.pdf'), '2024-2025', '第一学期', '期中', '概A')
    pr_exam(find('2024-2025概统A期中试卷答案.pdf'), '2024-2025', '第一学期', '期中', '概A', kind='答案')
    pr_exam(find('2024-2025概统A期末试卷.pdf'), '2024-2025', '第一学期', '期末', '概A', 'A卷')
    pr_exam(find('2024-2025概统A期末试卷答案.pdf'), '2024-2025', '第一学期', '期末', '概A', 'A卷', '答案')

    # SBI / 石溪英文试卷
    pr_exam(find('试卷/题目/2022-2023第一学期《概率统计A》期中考试试卷（修改版） (1).pdf'),
            '2021-2022', '第一学期', '期中', '概统', kind='试卷及答案')
    pr_exam(find('试卷/题目/23期中fn.pdf'), '2022-2023', '第一学期', '期中', '概统')
    pr_exam(find('试卷/题目/22期中试卷-version-final.pdf'), '2023-2024', '第一学期', '期中', '概统')
    pr_exam(find('Practice/题目/ams-310-final-exam-winter-2024.pdf'), '2024', '', '期末', 'AMS310',
            name_override='2024_期末_AMS310_试卷.pdf')

    # 多年度合集 / 压缩包
    setm(find('19-23概A期末.rar'), '试卷', period='期末',
         name='2019-2023_概A_期末_试卷合集.rar')
    setm(find('21-23期中考试试卷＋答案.pdf'), '试卷', period='期中',
         name='2020-2023_概A_期中_试卷及答案.pdf')
    setm(find('概率论期中考试.zip'), '试卷', period='期中',
         name='2022-2025_概A_期中_试卷及答案.zip')
    setm(find('概率论期末考试.zip'), '试卷', period='期末',
         name='2022-2025_概A_期末_试卷及答案.zip')


# ============================================================================
# 高等数学
# ============================================================================
HM = '高等数学'


def hm_exam(m, volume, period, year, sem, code, juan='', qual='', kind='试卷', dtype=None,
            key_theme=None, duplicate_of='', name_override=None, suffix='', prefix=None):
    if dtype is None:
        dtype = '答案与解析' if kind == '答案' else '试卷'
    exam(m, dtype, volume, period, year, sem, code, juan=juan, qual=qual, kind=kind,
         key_theme=key_theme, dedupe_key=None if name_override is None else '',
         name_override=name_override, duplicate_of=duplicate_of, suffix=suffix, prefix=prefix)


def p_year2(s):
    """'16-17' / '2016-17' -> '2016-2017'"""
    a, b = s.split('-')
    if len(a) == 4:
        y1 = int(a)
        y2 = int(b) if len(b) == 4 else (y1 // 100) * 100 + int(b)
    else:
        y1 = 2000 + int(a)
        y2 = 2000 + int(b)
    return f'{y1}-{y2}'


def build_hm():
    # 说明/杂项
    hm_misc = {
        '高等数学说明.md': ('其他', '通用', '高等数学说明.md'),
        '常用公式.pdf': ('笔记与复习', '通用', '高等数学_常用公式.pdf'),
        '笔记/韩先君高等数学笔记.pdf': ('笔记与复习', '通用', '韩先君高等数学笔记.pdf'),
        '独家资料(强推！)/刘老师手写解析.pdf': ('答案与解析', '上册', '高数A1期末真题解析_刘老师手写.pdf'),
        '独家资料(强推！)/高数真题汇总.pdf': ('试卷', '通用', '高等数学_真题汇总.pdf'),
        '课外资料/2015-2021 高等数学期末试卷汇编.pdf': ('试卷', '通用', '2015-2021_高等数学_期末试卷汇编.pdf'),
        '课外资料/习题册题目+答案.pdf': ('习题与答案', '通用', '高等数学_习题册题目及答案.pdf'),
        '课外资料/数学分析教程（常庚哲.史济怀）.下册.pdf': ('教材', '下册', '数学分析教程_常庚哲_史济怀_下册.pdf'),
        '课外资料/普林斯顿微积分读本修订版图灵数学统计学丛书3645080.pdf': ('教材', '通用', '普林斯顿微积分读本_修订版.pdf'),
        '课外资料/资料-吉米多维奇高等数学习题精选.pdf': ('习题与答案', '通用', '吉米多维奇高等数学习题精选.pdf'),
        '高等数学(上)/课外资料/D1_1映射与函数.ppt': ('课件', '上册', '第01章_映射与函数_课件.ppt'),
        '高等数学(上)/课外资料/《高等数学习题册》上册.pdf': ('习题与答案', '上册', '高等数学习题册_上册.pdf'),
        '高等数学(上)/课外资料/常微分方程-对应7.1&7.2.pptx': ('课件', '上册', '第07章_常微分方程_课件.pptx'),
        '高等数学(上)/课外资料/教材-同济大学高等数学(第7版)上册 .pdf': ('教材', '上册', '高等数学_同济大学第七版_上册.pdf'),
        '高等数学(上)/课外资料/教材-高等数学(安徽大学出版社第三版).pdf': ('教材', '上册', '高等数学_安徽大学出版社第三版_上册.pdf'),
        '高等数学(上)/课外资料/资料-微分中值定理(怎样构造辅助函数).pdf': ('笔记与复习', '上册', '微分中值定理_怎样构造辅助函数.pdf'),
        '高等数学(上)/课外资料/资料-求数列极限的十五种解法.pdf': ('笔记与复习', '上册', '求数列极限的十五种解法.pdf'),
        '高等数学(上)/课外资料/资料-高数1期末复习资料1-参考解答.pdf': ('习题与答案', '上册', '高数A1期末复习资料1_参考解答.pdf'),
        '高等数学(上)/课外资料/资料-高数1期末复习资料1.pdf': ('习题与答案', '上册', '高数A1期末复习资料1.pdf'),
        '高等数学(上)/课外资料/资料-高数1期末复习资料2-参考解答.pdf': ('习题与答案', '上册', '高数A1期末复习资料2_参考解答.pdf'),
        '高等数学(上)/课外资料/资料-高数1期末复习资料2.pdf': ('习题与答案', '上册', '高数A1期末复习资料2.pdf'),
        '高等数学(上)/课外资料/资料-高数1期末复习资料3-参考解答.pdf': ('习题与答案', '上册', '高数A1期末复习资料3_参考解答.pdf'),
        '高等数学(上)/课外资料/资料-高数1期末复习资料3.pdf': ('习题与答案', '上册', '高数A1期末复习资料3.pdf'),
        '高等数学(上)/课外资料/高数A1公式大全.pdf': ('笔记与复习', '上册', '高数A1公式大全.pdf'),
        '高等数学(上)/课外资料/高数A1期末考查范围2022 (1).bmp': ('笔记与复习', '上册', '高数A1期末考查范围2022.bmp'),
        '高等数学(上)/课外资料/高数A1考点精简.pdf': ('笔记与复习', '上册', '高数A1考点精简.pdf'),
        '高等数学(上)/高数A1期末考查范围2022.xlsx': ('笔记与复习', '上册', '高数A1期末考查范围2022.xlsx'),
        '高等数学(上)/数学课本答案.pdf': ('习题与答案', '上册', '高等数学(上)_数学课本答案.pdf'),
        '高等数学(上)/期末注意事项.docx': ('经验与攻略', '上册', '高等数学_期末注意事项.docx'),
        '高等数学(上)/教材-同济大学高等数学习题全解指南下_1.pdf': ('教材', '下册', 'NoSuch'),
    }
    # 高等数学 README（概率论有同名 README，需按 course 定位）
    for m in materials:
        if m['course'] in (HM, '高等数学A') and m['relpath'] == 'README.md':
            setm(m, '其他', volume='通用', name='README.md')
    # 手工处理 misc 中未列全的条目，先做已知精确映射
    for rel, (dtype, vol, name) in hm_misc.items():
        if name == 'NoSuch':
            continue
        setm(find(rel), dtype, volume=vol, name=name)

    # 韩泓晟笔记（md / png）
    for m in materials:
        if m['relpath'].startswith('笔记/韩泓晟笔记/'):
            base = m['relpath'].split('/')[-1]
            stem, ext = os.path.splitext(base)
            stem = stem.replace('-', '_')
            setm(m, '笔记与复习', volume='上册', name=stem + ext)

    # 上/下教材与资料（按路径匹配）
    for m in materials:
        if m['course'] not in (HM, '高等数学A'):
            continue
        rel = m['relpath']
        if rel.startswith('高等数学(上)/') and rel.endswith('.pdf') and '习题全解' in rel:
            setm(m, '教材', volume='上册', name='高等数学_同济大学第七版_上册_习题全解指南.pdf')
        elif rel.startswith('高等数学(下)/教材-同济大学高等数学习题全解指南下'):
            n = rel.split('_')[-1].replace('.pdf', '')
            setm(m, '教材', volume='下册', name=f'同济大学高等数学习题全解指南_下册_{n}.pdf')
        elif rel == '高等数学(下)/教材-高等数学下(安徽大学出版社第三版).pdf':
            setm(m, '教材', volume='下册', name='高等数学_安徽大学出版社第三版_下册.pdf')
        elif rel == '高等数学(下)/2025年安大高数下期中试卷.pdf':
            hm_exam(m, '下册', '期中', '2024-2025', '第二学期', '高数A2')
        elif rel == '高等数学(下)/期末-08-15高数A下试卷及解析.pdf':
            setm(m, '试卷', volume='下册', period='期末', name='2008-2015_高数A2_期末_试卷及答案.pdf')
        elif rel == '高等数学(下)/期末-16-17高数A下答案.pdf':
            # 实际为试卷
            hm_exam(m, '下册', '期末', '2016-2017', '第二学期', '高数A2B2', 'A卷', kind='试卷')
        elif rel == '高等数学(下)/期末-17-18高数A下答案.pdf':
            hm_exam(m, '下册', '期末', '2017-2018', '第二学期', '高数A2', 'A卷', kind='答案')
        elif rel == '高等数学(下)/期末-18-19高数A下答案.pdf':
            hm_exam(m, '下册', '期末', '2018-2019', '第二学期', '高数A2', 'A卷', kind='答案', suffix='版本2')
        elif rel == '高等数学(下)/期末-19-20高数A2卷一解答.pdf':
            hm_exam(m, '下册', '期末', '2019-2020', '第二学期', '高数A2', '卷一', kind='答案')
        elif rel == '高等数学(下)/期末-19-20高数A2卷二解答.pdf':
            hm_exam(m, '下册', '期末', '2019-2020', '第二学期', '高数A2', '卷二', kind='答案')
        elif rel == '高等数学(下)/试卷/高等数学下册考试题库.pdf':
            setm(m, '习题与答案', volume='下册', name='高等数学下册_考试题库.pdf')
        elif rel == '高等数学(下)/资料-2018年考研数学（一）真题.pdf':
            setm(m, '试卷', volume='通用', period='其他', year='2018', name='2018年考研数学一真题.pdf')
        elif rel == '高等数学(下)/资料-2018年考研数学（二）真题.pdf':
            setm(m, '试卷', volume='通用', period='其他', year='2018', name='2018年考研数学二真题.pdf')
        elif rel == '高等数学(下)/资料-2018年考研数学（三）真题.pdf':
            setm(m, '试卷', volume='通用', period='其他', year='2018', name='2018年考研数学三真题.pdf')
        elif rel == '高等数学(下)/资料-二重积分典型习题.pdf':
            setm(m, '习题与答案', volume='下册', name='二重积分典型习题.pdf')
        elif rel == '高等数学(下)/资料-探析夹逼准则在求极限中的应用.pdf':
            setm(m, '笔记与复习', volume='通用', name='探析夹逼准则在求极限中的应用.pdf')
        elif rel == '高等数学(下)/资料-高等数学解题方法技巧归纳（上）(1).pdf':
            setm(m, '教材', volume='上册', name='高等数学解题方法技巧归纳_上册.pdf')
        elif rel == '高数(二)/高数复习1.pdf':
            setm(m, '笔记与复习', volume='下册', name='高数A2_复习资料1.pdf')
        elif rel.startswith('高数(二)/高数A二练习册答案/'):
            base = rel.split('/')[-1].replace('.pdf', '')
            if base == '高等数学（理工类）下册练习册':
                name = '高等数学理工类_下册练习册.pdf'
            else:
                n = base
                n = n.replace('13章自测题', '第13章自测题')
                n = n.replace('十二章自测题', '第12章自测题')
                n = n.replace('第九章自测题解答', '第9章自测题')
                n = n.replace('第十一章自测题答案', '第11章自测题')
                n = n.replace('第十章自测题', '第10章自测题')
                n = n.replace('答案解析', '').replace('答案', '').replace('解答', '').replace('节', '')
                n = n.strip('_')
                name = f'高数A2练习册_{n}_答案.pdf'
            setm(m, '习题与答案', volume='下册', name=name)
        elif rel.startswith('高等数学下(A(二))/高数A(二)期中(17-至今)/'):
            if rel.endswith('说明.txt'):
                setm(m, '其他', volume='下册', name='高数A二_期中资料说明.txt')
        elif rel == '高等数学下(A(二))/安徽大学高等数学理工类下册习练习册答案纯图版 (1).pdf':
            setm(m, '习题与答案', volume='下册', name='安徽大学高等数学理工类下册练习册_答案.pdf')
        elif rel == '高等数学下(A(二))/王晗宇重积分笔记.pdf':
            setm(m, '笔记与复习', volume='下册', name='王晗宇重积分笔记.pdf')
        elif rel == '高等数学下(A(二))/老版有水印高数习题册A2答案.pdf':
            setm(m, '习题与答案', volume='下册', name='高数A2习题册_答案_老版有水印.pdf')
        elif rel == '高等数学下(A(二))/老版高等数学（理工类）下册练习册.pdf':
            setm(m, '习题与答案', volume='下册', name='高等数学理工类_下册练习册_老版.pdf')
        elif rel == '高等数学上(A(一))/论数学归纳法的严谨性和许多同学对数学归纳法的误解-王晗宇.pdf':
            setm(m, '笔记与复习', volume='上册', name='论数学归纳法的严谨性和许多同学对数学归纳法的误解.pdf')
        elif rel == '高等数学上(A(一))/高等数学理工类（上册）勘误 new.pdf':
            setm(m, '其他', volume='上册', name='高等数学理工类_上册_勘误.pdf')
        elif rel.startswith('高数A一上/学习资料/'):
            base = rel.split('/')[-1]
            if base == '2023汤家凤接力经典1800题-解析分册 数学一.pdf':
                setm(m, '习题与答案', volume='通用', name='2023汤家凤接力经典1800题_解析分册_数学一.pdf')
            elif base == '不定积分不存在的情况.pdf':
                setm(m, '笔记与复习', volume='上册', name='不定积分不存在的情况.pdf')
            elif base == '同济版高等数学附录.pdf':
                setm(m, '教材', volume='上册', name='同济版高等数学_附录.pdf')
            elif base == '微分中值定理(怎样构造辅助函数).doc':
                setm(m, '笔记与复习', volume='上册', name='微分中值定理_怎样构造辅助函数.doc')
            elif base == '汤1800.pdf':
                setm(m, '习题与答案', volume='通用', name='汤家凤1800题.pdf')
            elif base == '高等数学A一上答案.pdf':
                setm(m, '习题与答案', volume='上册', name='高等数学A一上_答案.pdf')
        elif rel.startswith('高数A一上/期末/'):
            base = rel.split('/')[-1]
            if base == '18-19(1)A(一)期末互联网学院B卷.pdf':
                hm_exam(m, '上册', '期末', '2018-2019', '第一学期', '高数A1', 'B卷', '互联网学院')
            elif base == '2018-19高等数学A卷及答案.pdf':
                hm_exam(m, '上册', '期末', '2018-2019', '第一学期', '高数A1', 'A卷', kind='试卷及答案')
            elif base == '21-22(1)A(一)期末B卷.pdf':
                hm_exam(m, '上册', '期末', '2021-2022', '第一学期', '高数A1', 'B卷')
            elif base.startswith('电子信息工程学院2018级咸鱼班'):
                kind = '试卷及答案' if '含答案' in base else '试卷'
                hm_exam(m, '上册', '期末', '2018-2019', '第一学期', '高数A1', '', '咸鱼班学业水平检测', kind=kind)
            elif base == '往年试卷及答案（东华大学）.zip':
                setm(m, '试卷', volume='通用', period='其他',
                     name='往年试卷及答案_东华大学_一元微积分A下月考.zip')
            elif base == '高数A期末.rar':
                setm(m, '试卷', volume='通用', period='期末', name='高数A_期末试卷合集.rar')
        elif rel.startswith('高数A一上/期中/期中考试/'):
            mt = re.match(r'(\d\d-\d\d)A（一）期中', rel.split('/')[-1])
            if mt:
                yr = p_year2(mt.group(1))
                is_ans = '参考答案' in rel
                juan = 'A卷' if mt.group(1) in ('20-21', '21-22') else ''
                # 16-17 等为一般卷；20-21/21-22 有 A卷 证据
                hm_exam(m, '上册', '期中', yr, '第一学期', '高数A1', juan,
                        kind='答案' if is_ans else '试卷')
        elif rel.startswith('高数A一下/期中/'):
            base = rel.split('/')[-1]
            if '填空选择答案' in base:
                yr = p_year2(base[:5])
                hm_exam(m, '下册', '期中', yr, '第二学期', '高数A2', 'A卷', '填空选择', kind='答案')
            else:
                mt = re.match(r'(\d\d-\d\d)A(?:\(二\))?期中', base)
                yr = p_year2(mt.group(1))
                is_ans = '答案' in base
                hm_exam(m, '下册', '期中', yr, '第二学期', '高数A2', 'A卷',
                        kind='答案' if is_ans else '试卷')
        elif rel.startswith('高数A一下/期末/'):
            base = rel.split('/')[-1]
            if base == '12无穷级数历年考题节选.pdf':
                setm(m, '试卷', volume='下册', period='期末', name='无穷级数_历年考题节选.pdf')
            elif base == '16-17A二 A卷填空选择.pdf':
                hm_exam(m, '下册', '期末', '2016-2017', '第二学期', '高数A2', 'A卷', '填空选择')
            elif base == '17-18A二 A卷解答.pdf':
                hm_exam(m, '下册', '期末', '2017-2018', '第二学期', '高数A2', 'A卷', kind='答案')
            elif base == '19-20A二 A卷解答.pdf':
                hm_exam(m, '下册', '期末', '2019-2020', '第二学期', '高数A2', 'A卷', kind='答案')
            elif base == '2016-2017-2A(二）B(二）A卷答案.PDF':
                hm_exam(m, '下册', '期末', '2016-2017', '第二学期', '高数A2B2', 'A卷', kind='答案')
            elif base == '2019-2020A(二)A卷.pdf':
                hm_exam(m, '下册', '期末', '2019-2020', '第二学期', '高数A2', 'A卷')
            elif base == '2020-2021A(二)期末A卷答案.pdf':
                hm_exam(m, '下册', '期末', '2020-2021', '第二学期', '高数A2', 'A卷', kind='答案')
            elif base == '2021-2022A(二)期末A卷答案.pdf':
                hm_exam(m, '下册', '期末', '2021-2022', '第二学期', '高数A2', 'A卷', kind='答案')
            elif base == '21、22A二期末答案.pdf':
                setm(m, '答案与解析', volume='下册', period='期末',
                     name='高数A2_2021-2022_期末_答案.pdf')
        elif rel.startswith('高等数学A（上）/'):
            base = rel.split('/')[-1]
            mt = re.match(r'(\d\d-\d\d)A\(一\)期末A卷(答案)?\.pdf', base)
            if mt:
                yr = p_year2(mt.group(1))
                hm_exam(m, '上册', '期末', yr, '第一学期', '高数A1', 'A卷',
                        kind='答案' if mt.group(2) else '试卷')
            elif base == '【2018-2019】高等数学A（上）-答案.pdf':
                hm_exam(m, '上册', '期末', '2018-2019', '第一学期', '高数A1', 'A卷', kind='答案')
            elif base == '【2020-2021】高等数学A（上）-B卷.pdf':
                hm_exam(m, '上册', '期末', '2020-2021', '第一学期', '高数A1', 'B卷', duplicate_of='m_d683753e6c214f04')
            elif base == '【2020-2021】高等数学A（上）-B卷答案.pdf':
                hm_exam(m, '上册', '期末', '2020-2021', '第一学期', '高数A1', 'B卷', kind='答案', duplicate_of='m_f4795ed444217ae6')
            elif base == '【2020-2021】高等数学A（上）-答案.pdf':
                hm_exam(m, '上册', '期末', '2020-2021', '第一学期', '高数A1', 'A卷', kind='答案', duplicate_of='m_04f1a394d81b9f87')
        elif rel.startswith('高等数学A（下）/'):
            base = rel.split('/')[-1]
            if base == '2021-2022A （二）（B卷）.pdf':
                hm_exam(m, '下册', '期末', '2021-2022', '第二学期', '高数A2', 'B卷')
            elif base == '2021-2022年A （二）B卷答案.pdf':
                hm_exam(m, '下册', '期末', '2021-2022', '第二学期', '高数A2', 'B卷', kind='答案')
            elif base == '2022-2023A二B卷.pdf':
                hm_exam(m, '下册', '期末', '2022-2023', '第二学期', '高数A2', 'B卷')
            elif base == '2022-2023A二B卷答案.pdf':
                hm_exam(m, '下册', '期末', '2022-2023', '第二学期', '高数A2', 'B卷', kind='答案')
            elif base == '2022年《高等数学A （二）》期末试卷（A卷）.docx':
                hm_exam(m, '下册', '期末', '2021-2022', '第二学期', '高数A2', 'A卷', suffix='版本2')
            elif base == '2022年《高等数学A （二）》A卷答案）.docx':
                hm_exam(m, '下册', '期末', '2021-2022', '第二学期', '高数A2', 'A卷', kind='答案', suffix='版本2')
            elif base == '22-23A一期末（A卷）确定稿.docx':
                hm_exam(m, '上册', '期末', '2022-2023', '第一学期', '高数A1', 'A卷')
            elif base == '22-23A一期末A卷答案第二稿.docx.docx':
                hm_exam(m, '上册', '期末', '2022-2023', '第一学期', '高数A1', 'A卷', kind='答案')
            elif base == '23-24-1高数A（一）期末A卷.docx':
                hm_exam(m, '上册', '期末', '2023-2024', '第一学期', '高数A1', 'A卷', suffix='版本2')
            elif base == '23-24-1高数A（一）期末A卷答案.docx':
                hm_exam(m, '上册', '期末', '2023-2024', '第一学期', '高数A1', 'A卷', kind='答案', suffix='版本2')
            elif base == '23-24-2-高数A（二）期末A卷-定稿.docx':
                hm_exam(m, '下册', '期末', '2023-2024', '第二学期', '高数A2', 'A卷', suffix='版本2')
            elif base == '23-24-2-高数A（二）期末A卷答案-定稿.doc':
                hm_exam(m, '下册', '期末', '2023-2024', '第二学期', '高数A2', 'A卷', kind='答案', suffix='版本2')
            elif base == '23-24-2《高数A二》B卷.pdf':
                hm_exam(m, '下册', '期末', '2023-2024', '第二学期', '高数A2', 'B卷')
            elif base == '23-24-2《高数A二》B卷答案.pdf':
                hm_exam(m, '下册', '期末', '2023-2024', '第二学期', '高数A2', 'B卷', kind='答案')
            elif base == '24-25-1高数A一期末考试试卷 （A卷）- 修2.docx':
                hm_exam(m, '上册', '期末', '2024-2025', '第一学期', '高数A1', 'A卷', suffix='版本2')
            elif base == '24-25-1高数A一期末（A卷）考试答案详解 - 修3.docx':
                hm_exam(m, '上册', '期末', '2024-2025', '第一学期', '高数A1', 'A卷', kind='答案', suffix='版本2')
            elif base == '【2021-2022】高等数学A（二）期末.pdf':
                hm_exam(m, '下册', '期末', '2021-2022', '第二学期', '高数A2', 'A卷')
            elif base == '【2021-2022】高等数学A（二）期末答案.pdf':
                hm_exam(m, '下册', '期末', '2021-2022', '第二学期', '高数A2', 'A卷', kind='答案')
            elif base == '【2022-2023】高等数学A（二）期末A卷.pdf':
                hm_exam(m, '下册', '期末', '2022-2023', '第二学期', '高数A2', 'A卷')
            elif base == '【2022-2023】高等数学A（二）期末A卷答案.pdf':
                hm_exam(m, '下册', '期末', '2022-2023', '第二学期', '高数A2', 'A卷', kind='答案')
            elif base == '【2023-2024】高等数学A（二）期末.pdf':
                hm_exam(m, '下册', '期末', '2023-2024', '第二学期', '高数A2', 'A卷')
            elif base == '【2023-2024】高等数学A（二）期末答案.pdf':
                hm_exam(m, '下册', '期末', '2023-2024', '第二学期', '高数A2', 'A卷', kind='答案')
            elif base == '21-22A二期中A卷（新）.pdf':
                hm_exam(m, '下册', '期中', '2021-2022', '第二学期', '高数A2', 'A卷')
            elif base == '23-24-2-高数A（二）期中考试试卷-定稿.pdf':
                hm_exam(m, '下册', '期中', '2023-2024', '第二学期', '高数A2')
            elif base == '高等数学A二期中试卷.pdf':
                hm_exam(m, '下册', '期中', '2022-2023', '第二学期', '高数A2')
            elif base == '高等数学A二期末试卷A-终稿.docx':
                hm_exam(m, '下册', '期末', '2022-2023', '第二学期', '高数A2', 'A卷')
            elif base == '高等数学A二期末试卷A答案--终稿.docx':
                hm_exam(m, '下册', '期末', '2022-2023', '第二学期', '高数A2', 'A卷', kind='答案')
        elif rel.startswith('高等数学A') and m['course'] == '高等数学A':
            base = rel.split('/')[-1]
            if '期中答案' in base:
                yr = p_year2(base[:5])
                hm_exam(m, '下册', '期中', yr, '第二学期', '高数A2', kind='答案')
            elif base == '2008-2015高数A二期末真题及解析.pdf':
                setm(m, '试卷', volume='下册', period='期末', name='2008-2015_高数A2_期末_试卷及答案.pdf')
            elif '期末A卷答案' in base:
                yr = p_year2(base[:9])
                hm_exam(m, '下册', '期末', yr, '第二学期', '高数A2', 'A卷', kind='答案')
            elif '期末A卷' in base:
                yr = p_year2(base[:9])
                hm_exam(m, '下册', '期末', yr, '第二学期', '高数A2', 'A卷')

    # 还需处理部分目录，随后补充

    # ---------- 通用解析：历年试卷、高数(一)、高数(二)、高等数学(上)/(下)试卷、史上最全 ----------
    # 先处理未分配的条目（通过显式规则），剩余最后报错
    for m in list(materials):
        if m['id'] in used or m['course'] not in (HM, '高等数学A'):
            continue
        rel = m['relpath']
        base = rel.split('/')[-1]
        if rel.startswith('历年试卷/'):
            parse_lishi(m, base)
        elif rel.startswith('高数(一)/期中/'):
            mt = re.match(r'(\d\d-\d\d)-高数A一-期中-试卷及答案\.pdf', base)
            if mt:
                yr = p_year2(mt.group(1))
                juan = 'A卷' if mt.group(1) in ('20-21', '21-22') else ''
                hm_exam(m, '上册', '期中', yr, '第一学期', '高数A1', juan, kind='试卷及答案')
        elif rel.startswith('高数(一)/期末/'):
            mt = re.match(r'(\d\d-\d\d)-高数A一-期末(A卷|B卷|模拟卷1|模拟卷2)(\(备用\))?-试卷及答案\.pdf', base)
            if mt:
                yr = p_year2(mt.group(1))
                sem = '第二学期' if (mt.group(1) == '16-17' and mt.group(2) == 'B卷') else '第一学期'
                rawj = mt.group(2)
                if rawj.startswith('模拟'):
                    period, juan = '模拟', ('卷一' if rawj.endswith('1') else '卷二')
                else:
                    period, juan = '期末', rawj
                qual = '互联网学院备用' if mt.group(3) else ''
                key_theme = juan + ('互联网学院' if mt.group(3) else '')
                code = '高数A1B1' if yr in ('2008-2009','2009-2010','2010-2011','2011-2012','2012-2013','2015-2016','2016-2017') else '高数A1'
                hm_exam(m, '上册', period, yr, sem, code, juan, qual, kind='试卷及答案', key_theme=key_theme)
        elif rel.startswith('高数(二)/期中/'):
            mt = re.match(r'(\d\d-\d\d)-高数A二-期中-试卷(及答案)?\.pdf', base)
            if mt:
                yr = p_year2(mt.group(1))
                # 17-18/18-19/20-21/21-22 有 A卷 证据；22-23 以后无
                juan = 'A卷' if mt.group(1) in ('17-18', '18-19', '20-21', '21-22') else ''
                kind = '试卷及答案' if mt.group(2) else '试卷'
                hm_exam(m, '下册', '期中', yr, '第二学期', '高数A2', juan, kind=kind)
        elif rel.startswith('高数(二)/期末/'):
            mt = re.match(r'(\d\d-\d\d)-高数A二-(?:\(互联网\))?期末(A卷|B卷|C卷|模拟卷)-试卷(及答案)?\.pdf', base, re.I)
            if mt:
                yr = p_year2(mt.group(1))
                rawj = mt.group(2)
                if rawj == '模拟卷':
                    period, juan = '模拟', ''
                else:
                    period, juan = '期末', rawj
                kind = '试卷及答案' if mt.group(3) else '试卷'
                # 22-23 B/C 卷文件名与 PDF 实际标题互换，按内容纠正
                if mt.group(1) == '22-23' and rawj == 'B卷':
                    juan = 'C卷'
                elif mt.group(1) == '22-23' and rawj == 'C卷':
                    juan = 'B卷'
                qual = '互联网学院' if (mt.group(1) == '18-19' and '互联网' in base) else ''
                key_theme = juan + qual
                code = '高数A2' if yr in ('2014-2015','2017-2018','2018-2019','2019-2020','2020-2021','2021-2022','2022-2023','2023-2024','2024-2025') else '高数A2B2'
                hm_exam(m, '下册', period, yr, '第二学期', code, juan, qual, kind=kind, key_theme=key_theme)
        elif rel.startswith('高等数学(上)/试卷/期中/'):
            if base.startswith('【高数A1·期中】'):
                yr = base.split('】')[1].split('.')[0]
                juan = 'A卷' if yr in ('2020', '2021') else ''
                hm_exam(m, '上册', '期中', yr, '第一学期', '高数A1', juan)
            elif base.startswith('【试题】') or base.startswith('【解析】'):
                # 2022-11-11 前3章模拟；2022-11-22 期中模拟
                if '前3章' in base:
                    theme = '前3章模拟测验'
                else:
                    theme = '期中模拟'
                kind = '答案' if base.startswith('【解析】') else '试卷'
                hm_exam(m, '上册', '模拟', '2022-2023', '第一学期', '高数A1', theme, kind=kind, key_theme=theme)
        elif rel.startswith('高等数学(上)/试卷/期末/'):
            if base.startswith('【高数A1·期末】'):
                inner = base.replace('【高数A1·期末】', '').replace('.pdf', '')
                if inner == '同济模拟题':
                    hm_exam(m, '上册', '模拟', '', '第一学期', '高数A1', '同济模拟题')
                elif inner == '2021重修班':
                    hm_exam(m, '上册', '期末', '2021-2022', '第二学期', '高数A1', 'A卷', '重修班')
                elif inner == '2019训练':
                    hm_exam(m, '上册', '期末', '2019', '第一学期', '高数A1', '训练')
                else:
                    mt = re.match(r'(\d{4})([ABC])?$', inner)
                    yr = mt.group(1)
                    juan = (mt.group(2) + '卷') if mt.group(2) else ''
                    hm_exam(m, '上册', '期末', yr, '第一学期', '高数A1', juan)
            elif base == '高数A1-期末模拟考试-2023-02-07a.pdf':
                hm_exam(m, '上册', '模拟', '2022-2023', '第一学期', '高数A1')
        elif rel.startswith('高等数学(下)/试卷/') and '【高数A2·期中】' in base:
            mt = re.match(r'【高数A2·期中】(\d{4})([ABC])?\.(pdf|PDF)', base, re.I)
            if mt:
                yr, j = mt.group(1), mt.group(2)
                juan = (j + '卷') if j else ''
                hm_exam(m, '下册', '期中', yr, '第二学期', '高数A2', juan)
        elif rel.startswith('高等数学(下)/试卷/期末/'):
            mt = re.match(r'【高数A2·期末】(\d{4})([ABC])?( \(1\))?(答案)?\.(pdf|PDF)', base, re.I)
            if mt:
                yr, j, _, is_ans = mt.group(1), mt.group(2), mt.group(3), mt.group(4)
                if yr == '2022':
                    # 内容实际为 2022-2023 第一学期 高数 A(一) 期末 A卷
                    hm_exam(m, '上册', '期末', '2022', '第一学期', '高数A1', 'A卷',
                            kind='答案' if is_ans else '试卷')
                else:
                    juan = (j + '卷') if j else ''
                    hm_exam(m, '下册', '期末', yr, '第二学期', '高数A2', juan,
                            kind='答案' if is_ans else '试卷')
        elif rel.startswith('高等数学上(A(一))/史上最全高数A(一)期中(16-24)/'):
            mt = re.match(r'(\d\d-\d\d)\(1\)高数A[（(]一[）)]期中(?:考试)?(?:试卷)?(?:([AB])卷)?(?:\(修改稿\))?(?:参考)?(答案)?\.pdf', base)
            if mt:
                yr = p_year2(mt.group(1))
                juan = (mt.group(2) or '')
                if mt.group(1) in ('20-21', '21-22'):
                    juan = 'A卷'
                hm_exam(m, '上册', '期中', yr, '第一学期', '高数A1', juan,
                        kind='答案' if mt.group(3) else '试卷')
        elif rel.startswith('高等数学上(A(一))/史上最全高数A(一)期末(08-24)/'):
            parse_shishang(m, base)
        elif rel.startswith('高等数学下(A(二))/高数A(二)期中(17-至今)/'):
            parse_a2_mid(m, base)
        elif rel.startswith('高等数学下(A(二))/高数A(二)期末(08-至今)/'):
            parse_a2_final(m, base)
        elif m['course'] == '高等数学A' and rel.startswith('下/'):
            if rel.startswith('下/期中/答案/'):
                yr = p_year2(base[:5])
                hm_exam(m, '下册', '期中', yr, '第二学期', '高数A2', kind='答案')
            elif base == '2008-2015高数A二期末真题及解析.pdf':
                setm(m, '试卷', volume='下册', period='期末', name='2008-2015_高数A2_期末_试卷及答案_版本2.pdf')
            elif '期末A卷答案' in base:
                yr = p_year2(base[:9])
                hm_exam(m, '下册', '期末', yr, '第二学期', '高数A2', 'A卷', kind='答案')
            elif '期末A卷' in base:
                yr = p_year2(base[:9])
                hm_exam(m, '下册', '期末', yr, '第二学期', '高数A2', 'A卷')

    missing = [m for m in materials if m['id'] not in used]
    if missing:
        for m in missing:
            print('MISSING', m['id'], m['course'], m['relpath'])
        raise SystemExit(f'{len(missing)} missing')


def parse_lishi(m, base):
    # 历年试卷 42 条
    # A(一)/B(一) 联合卷（必须放在通用 A(一) 规则前）
    mt = re.match(r'高数A\(一\)B\(一\)(\d\d-\d\d)([AB])卷(答案)?\.(pdf|docx|doc)$', base, re.I)
    if mt:
        yy, j, ans = mt.groups()[:3]
        # 16-17 标题实际为第二学期
        sem = '第二学期' if yy == '16-17' else '第一学期'
        hm_exam(m, '上册', '期末', p_year2(yy), sem, '高数A1B1', j + '卷', kind='答案' if ans else '试卷')
        return
    # A(三)/B(三) 17-18 联合卷
    if base == '高数A(三)B(三)17-18B卷.doc':
        hm_exam(m, '通用', '期末', '2017-2018', '第一学期', '高数A3B3', 'B卷', key_theme='A3B3|B卷')
        return
    mt = re.match(r'高数([ABC])\(([一二三])\)(\d\d-\d\d)([AB])卷(答案)?\.(pdf|docx|doc)$', base, re.I)
    if mt:
        cls, roman, yy, j, ans = mt.groups()[:5]
        vol = {'一': '上册', '二': '下册', '三': '通用'}[roman]
        ny = p_year2(yy)
        code = f'高数{cls}{ {"一":"1","二":"2","三":"3"}[roman] }'
        sem = '第二学期' if roman == '二' else '第一学期'
        hm_exam(m, vol, '期末', ny, sem, code, j + '卷', kind='答案' if ans else '试卷')
        return
    # 期中
    mt = re.match(r'高数A\(一\)(\d\d-\d\d)期中(答案)?\.pdf$', base, re.I)
    if mt:
        yy, ans = mt.groups()
        hm_exam(m, '上册', '期中', p_year2(yy), '第一学期', '高数A1', kind='答案' if ans else '试卷')
        return
    # 19-20期末答案
    if base == '高数A(一)19-20期末答案.pdf':
        hm_exam(m, '上册', '期末', '2019-2020', '第一学期', '高数A1', 'A卷', kind='答案')
        return
    # A(一)期末18-19A卷 打印版/docx
    if base in ('高数A(一)期末18-19A卷(打印版).pdf', '高数A(一)期末18-19A卷.docx'):
        hm_exam(m, '上册', '期末', '2018-2019', '第一学期', '高数A1', 'A卷')
        return
    # 高数A(三)17-18B卷答案.docx / 高数C(三)09-10A卷答案.pdf
    mt = re.match(r'高数([ABC])\(三\)(\d\d-\d\d)([AB])卷(答案)?\.(pdf|docx|doc)$', base, re.I)
    if mt:
        cls, yy, j, ans = mt.groups()[:4]
        hm_exam(m, '通用', '期末', p_year2(yy), '第一学期', f'高数{cls}3', j + '卷',
                kind='答案' if ans else '试卷')
        return
    # 高数C(一)/(二)
    mt = re.match(r'高数C\(([一二])\)(\d\d-\d\d)([AB])卷(答案)?\.pdf$', base, re.I)
    if mt:
        roman, yy, j, ans = mt.groups()
        vol = '上册' if roman == '一' else '下册'
        code = '高数C1' if roman == '一' else '高数C2'
        hm_exam(m, vol, '期末', p_year2(yy), '第一学期' if roman == '一' else '第二学期', code, j + '卷',
                kind='答案' if ans else '试卷')
        return
    raise ValueError('unhandled 历年试卷 '+base)


def parse_shishang(m, base):
    # 模拟卷一/二 23-24
    mt = re.match(r'(\d\d-\d\d)高数A[（(]一[）)]期末模拟卷([一二])(答案)?\.pdf', base, re.I)
    if mt:
        yy, j, ans = mt.groups()
        hm_exam(m, '上册', '模拟', p_year2(yy), '第一学期', '高数A1', f'卷{j}',
                kind='答案' if ans else '试卷')
        return
    mt = re.match(r'模([一二])(\d\d-\d\d)-\d高数A[（(]一[）)]期末模拟卷([一二])答案\.pdf', base, re.I)
    if mt:
        j = mt.group(1)
        hm_exam(m, '上册', '模拟', p_year2(mt.group(2)), '第一学期', '高数A1', f'卷{j}', kind='答案')
        return
    # 联合卷 08-09 ~ 10-11
    mt = re.match(r'(\d\d-\d\d)\(1\)高数A[（(]一[）)]、B[（(]一[）)](?:试卷答案|试卷|答案)\.pdf', base, re.I)
    if mt:
        yy = mt.group(1)
        kind = '答案' if '答案' in base else '试卷'
        hm_exam(m, '上册', '期末', p_year2(yy), '第一学期', '高数A1B1', 'A卷', kind=kind)
        return
    # 普通 A/B 卷（含 11-12 B(一)、12-13~24-25、答案/及答案/及其答案、附件版）
    mt = re.match(r'(\d\d-\d\d)(?:\(1\))?高数A[（(]一[）)](?:B[（(]一[）)])?(?:期末)?([AB])卷?(?:及答案|及其答案|答案)?(?:（终稿）|（修）)?\.(pdf|PDF)$', base, re.I)
    if mt:
        yy, j = mt.group(1), mt.group(2)
        if '及答案' in base or '及其答案' in base:
            kind = '试卷及答案'
        elif '答案' in base:
            kind = '答案'
        else:
            kind = '试卷'
        ny = p_year2(yy)
        code = '高数A1B1' if ny <= '2016-2017' else '高数A1'
        hm_exam(m, '上册', '期末', ny, '第一学期', code, j + '卷', kind=kind)
        return
    raise ValueError('unhandled 史上最全期末 '+base)


def parse_a2_mid(m, base):
    if base == '说明.txt':
        return
    mt = re.match(r'(\d\d-\d\d)高数A[（(]二[）)]期中(?:试卷|考试卷|考试)?(?:卷)?(?:参考)?(答案)?(（磬苑校区）)?\.(pdf|PDF)$', base, re.I)
    if mt:
        yy, ans, q = mt.group(1), mt.group(2), mt.group(3)
        qual = '磬苑校区' if q else ''
        hm_exam(m, '下册', '期中', p_year2(yy), '第二学期', '高数A2', 'A卷', qual,
                kind='答案' if ans else '试卷', key_theme='A卷'+qual)
        return
    raise ValueError('unhandled A2期中 '+base)


def parse_a2_final(m, base):
    # 15-16A二A卷含答案.docx
    mt = re.match(r'(\d\d-\d\d)A二([AB])卷含答案\.docx', base, re.I)
    if mt:
        hm_exam(m, '下册', '期末', p_year2(mt.group(1)), '第二学期', '高数A2', mt.group(2) + '卷', kind='试卷及答案')
        return
    # 18-19A二期末含答案.docx
    if base == '18-19A二期末含答案.docx':
        hm_exam(m, '下册', '期末', '2018-2019', '第二学期', '高数A2', 'A卷', kind='试卷及答案')
        return
    # 17-18A二B答案.pdf
    if base == '17-18A二B答案.pdf':
        hm_exam(m, '下册', '期末', '2017-2018', '第二学期', '高数A2', 'B卷', kind='答案')
        return
    # 18-19期末《高等数学A（二）》A卷答案.PDF
    if base == '18-19期末《高等数学A（二）》A卷答案.PDF':
        hm_exam(m, '下册', '期末', '2018-2019', '第二学期', '高数A2', 'A卷', kind='答案')
        return
    if base.startswith('08-09(2)') or base.startswith('09-10(2)') or base.startswith('10-11(2)'):
        yy = base[:5]
        kind = '答案' if '答案' in base else '试卷'
        hm_exam(m, '下册', '期末', p_year2(yy), '第二学期', '高数A2B2', 'A卷', kind=kind)
        return
    if base.startswith('11-12(2)') or base.startswith('12-13(2)') or base.startswith('13-14(2)'):
        yy = base[:5]
        kind = '答案' if '答案' in base else '试卷'
        hm_exam(m, '下册', '期末', p_year2(yy), '第二学期', '高数A2B2', 'A卷', kind=kind)
        return
    mt = re.match(r'(\d\d-\d\d)\(2\)高数A\(二\)([AB])卷(答案)?\.pdf', base, re.I)
    if mt:
        yy, j, ans = mt.groups()
        hm_exam(m, '下册', '期末', p_year2(yy), '第二学期', '高数A2', j + '卷', kind='答案' if ans else '试卷')
        return
    raise ValueError('unhandled A2期末 '+base)


if __name__ == '__main__':
    build_la()
    build_pr()
    build_hm()
    out = {
        'batch': 'public-math',
        'notes': '公共课数学批次：高等数学A 并入高等数学、概率论A 并入概率论与数理统计；高数(一)/(二)、高数A1/A2、上/下册统一映射至 volume；同一考试不同副本用 dedupe_key 分组，高度确定重复副本标 duplicate_of。',
        'course_map': {
            '公共课/高等数学|高等数学A': '高等数学',
            '公共课/概率论与数理统计|概率论A': '概率论与数理统计',
        },
        'materials': result,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('wrote', len(result), 'items')
