# -*- coding: utf-8 -*-
"""Generate normalization/batches/foundation-cs-math.json.

Batch: 学科基础/数据结构、离散数学、操作系统、计算机网络、信号与系统、
复变函数与数理方程、工程制图（605 条）。
"""
import json
import os
import re
import collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
INP = os.path.join(ROOT, 'normalization', 'batches_input', 'foundation-cs-math.json')
OUT = os.path.join(ROOT, 'normalization', 'batches', 'foundation-cs-math.json')

OV = {}


def add(course, relpath, type_, name, volume='', period='', year='', subdir='',
        dedupe_key='', duplicate_of=''):
    key = (course, relpath)
    assert key not in OV, key
    OV[key] = {
        'type': type_,
        'volume': volume,
        'period': period,
        'year': year,
        'subdir': subdir,
        'name': name,
        'dedupe_key': dedupe_key,
        'duplicate_of': duplicate_of,
    }


def ex(course, relpath, type_, name, year='', term='', period='', volume='',
       subdir='', paper='', key_course=None, duplicate_of='', key_extra=''):
    dk = ''
    if period or year or term or paper:
        dk = '|'.join([key_course or course, year, term, period, paper])
        if key_extra:
            dk += '|' + key_extra
    add(course, relpath, type_, name, volume=volume, period=period, year=year,
        subdir=subdir, dedupe_key=dk, duplicate_of=duplicate_of)


# ================================================================ 信号与系统
C = '信号与系统'
ex(C, '2025信号与系统期中试卷部分题目(1).pdf', '试卷',
   '2025学年_期中_信号与系统_部分题目_试卷.pdf', year='2025', period='期中',
   paper='部分题目')
add(C, 'README.md', '其他', '课程说明.md')
ex(C, '期中/23-24 信号与系统 期中.pdf', '试卷',
   '2023-2024学年_期中_信号与系统_试卷.pdf', year='2023-2024', period='期中', paper='试卷')
ex(C, '期中/24-25 信号与系统 期中.pdf', '试卷',
   '2024-2025学年_期中_信号与系统_试卷.pdf', year='2024-2025', period='期中', paper='试卷')
ex(C, '期末/19-20信号A.pdf', '试卷',
   '2019-2020学年_第二学期_期末_信号与系统_A卷_试卷.pdf',
   year='2019-2020', term='第二学期', period='期末', paper='A卷')
ex(C, '期末/19-20信号B.pdf', '试卷',
   '2019-2020学年_第二学期_期末_信号与系统_B卷_试卷.pdf',
   year='2019-2020', term='第二学期', period='期末', paper='B卷')
ex(C, '期末/20-21信号A.pdf', '试卷',
   '2020-2021学年_第二学期_期末_信号与系统_A卷_试卷.pdf',
   year='2020-2021', term='第二学期', period='期末', paper='A卷')
ex(C, '期末/2019-2020A卷.pdf', '试卷',
   '2019-2020学年_第二学期_期末_信号与系统_A卷_试卷_扫描版.pdf',
   year='2019-2020', term='第二学期', period='期末', paper='A卷')
ex(C, '期末/2019-2020B卷.pdf', '试卷',
   '2019-2020学年_第二学期_期末_信号与系统_B卷_试卷_扫描版.pdf',
   year='2019-2020', term='第二学期', period='期末', paper='B卷')
ex(C, '期末/21-22信号A.pdf', '试卷',
   '2021-2022学年_第二学期_期末_信号与系统_A卷_试卷.pdf',
   year='2021-2022', term='第二学期', period='期末', paper='A卷')
ex(C, '期末/22-23信号A.pdf', '试卷',
   '2022-2023学年_第一学期_期末_信号与系统_A卷_试卷.pdf',
   year='2022-2023', term='第一学期', period='期末', paper='A卷')
ex(C, '期末/信号2019A卷答案.pdf', '答案与解析',
   '2019-2020学年_第二学期_期末_信号与系统_A卷_答案.pdf',
   year='2019-2020', term='第二学期', period='期末', paper='A卷')
sub = '本学院试卷'
ex(C, '本学院试卷/2025-2026-2-信号与系统期中考试试卷（考生回忆版）.pdf', '试卷',
   '2025-2026学年_第二学期_期中_信号与系统_考生回忆版_试卷.pdf',
   year='2025-2026', term='第二学期', period='期中', subdir=sub, paper='试卷')
ex(C, '本学院试卷/2025-2026-2-信号与系统期末考试试卷（A卷）重难题摘选.pdf', '试卷',
   '2025-2026学年_第二学期_期末_信号与系统_A卷_重难题摘选_试卷.pdf',
   year='2025-2026', term='第二学期', period='期末', subdir=sub, paper='A卷')
ex(C, '试卷/期中-17-18第二学期信号与系统期中试卷.pdf', '试卷',
   '2017-2018学年_第二学期_期中_信号与系统_试卷.pdf',
   year='2017-2018', term='第二学期', period='期中', paper='试卷')
ex(C, '试卷/期末-11-12第二学期信号与系统A卷试卷与答案.doc', '试卷',
   '2011-2012学年_第二学期_期末_信号与系统_A卷_试卷及答案.doc',
   year='2011-2012', term='第二学期', period='期末', paper='A卷')
ex(C, '试卷/期末-11-12第二学期信号与系统B卷答案.doc', '答案与解析',
   '2011-2012学年_第二学期_期末_信号与系统_B卷_答案.doc',
   year='2011-2012', term='第二学期', period='期末', paper='B卷')
ex(C, '试卷/期末-11-12第二学期信号与系统B卷试卷.doc', '试卷',
   '2011-2012学年_第二学期_期末_信号与系统_B卷_试卷.doc',
   year='2011-2012', term='第二学期', period='期末', paper='B卷')
ex(C, '试卷/期末-12-13第二学期信号与系统A卷试卷与答案.pdf', '试卷',
   '2012-2013学年_第二学期_期末_信号与系统_A卷_试卷及答案.pdf',
   year='2012-2013', term='第二学期', period='期末', paper='A卷')
ex(C, '试卷/期末-13-14第一学期信号与系统A卷试卷与答案.doc', '试卷',
   '2013-2014学年_第一学期_期末_信号与系统_A卷_试卷及答案.doc',
   year='2013-2014', term='第一学期', period='期末', paper='A卷')
ex(C, '试卷/期末-14-15第二学期信号与系统A卷试卷 (1).doc', '试卷',
   '2014-2015学年_第二学期_期末_信号与系统_A卷_试卷.doc',
   year='2014-2015', term='第二学期', period='期末', paper='A卷')
ex(C, '试卷/期末-15-16第二学期信号与系统A卷试卷 (1).doc', '试卷',
   '2015-2016学年_第二学期_期末_信号与系统_A卷_试卷.doc',
   year='2015-2016', term='第二学期', period='期末', paper='A卷')
ex(C, '试卷/期末-15-16第二学期信号与系统A卷试卷 (2).docx', '试卷',
   '2015-2016学年_第二学期_期末_信号与系统_A卷_试卷.docx',
   year='2015-2016', term='第二学期', period='期末', paper='A卷')
ex(C, '试卷/期末-16-17第二学期信号与系统A卷试卷.doc', '试卷',
   '2016-2017学年_第二学期_期末_信号与系统_A卷_试卷.doc',
   year='2016-2017', term='第二学期', period='期末', paper='A卷')


# ================================================================ 工程制图
C = '工程制图'
add(C, 'README.md', '其他', '课程说明.md')
add(C, '合肥工业大学《工程图学》习题解答.ppt', '习题与答案',
    '工程图学_习题解答_合肥工业大学.ppt')
add(C, '合肥工业大学工程图学答案汇总全部.pdf', '习题与答案',
    '工程图学_习题答案汇总_合肥工业大学.pdf')
add(C, '工图练习.pdf', '习题与答案', '工程制图_练习册.pdf')
ex(C, '工程制图试卷/2016工程制图 答案(1).doc', '答案与解析',
   '2016学年_工程制图_答案.doc', year='2016', period='其他', key_course='工程制图', paper='答案')
ex(C, '工程制图试卷/2019-《工程制图》期中考试-答案.pdf', '答案与解析',
   '2019学年_期中_工程制图_答案.pdf', year='2019', period='期中', key_course='工程制图', paper='答案')
ex(C, '工程制图试卷/2019级电子类《工程制图》上学期期中试卷.doc', '试卷',
   '2019学年_期中_工程制图_电子类_上学期_试卷.doc', year='2019', period='期中',
   key_course='工程制图', paper='电子类')
ex(C, '工程制图试卷/《工程制图》期中考试B卷.doc', '试卷',
   '工程制图_期中_B卷_试卷.doc', period='期中', key_course='工程制图', paper='B卷')
ex(C, '工程制图试卷/《工程制图》期中考试B卷参考答案及评分标准.doc', '答案与解析',
   '工程制图_期中_B卷_参考答案及评分标准.doc', period='期中', key_course='工程制图', paper='B卷')
ex(C, '工程制图试卷/《工程制图》电子信息类期末考试A卷(1).doc', '试卷',
   '工程制图_电子信息类_期末_A卷_试卷.doc', period='期末', key_course='工程制图', paper='电子信息类A卷')
ex(C, '工程制图试卷/《工程制图》电子信息类期末考试A卷考答案及评分标准(1).doc', '答案与解析',
   '工程制图_电子信息类_期末_A卷_参考答案及评分标准.doc', period='期末', key_course='工程制图', paper='电子信息类A卷')
ex(C, '工程制图试卷/工图考试卷二(1).doc', '试卷',
   '工程制图_考试卷二_试卷.doc', period='其他', key_course='工程制图', paper='考试卷二')
ex(C, '工程制图试卷/工图试卷一答案.doc', '答案与解析',
   '工程制图_试卷一_答案.doc', period='其他', key_course='工程制图', paper='试卷一')
ex(C, '工程制图试卷/工图试卷二答案.doc', '答案与解析',
   '工程制图_试卷二_答案.doc', period='其他', key_course='工程制图', paper='试卷二')
ex(C, '工程制图试卷/自动化类《工程制图》A卷参考答案及评分标准-贺春东(1).pdf', '答案与解析',
   '工程制图_自动化类_A卷_参考答案及评分标准.pdf', period='其他', key_course='工程制图', paper='自动化类A卷')


# ================================================================ 复变函数与数理方程
C = '复变函数与数理方程'
add(C, 'README.md', '其他', '课程说明.md')
ex(C, '2022《复变函数与数理方程》考试试卷（A卷）.md', '试卷',
   '2022-2023学年_第一学期_期末_复变函数与数理方程_A卷_试卷.md',
   year='2022-2023', term='第一学期', period='期末', paper='A卷')
ex(C, '2022《复变函数与数理方程》考试试卷（A卷）.pdf', '试卷',
   '2022-2023学年_第一学期_期末_复变函数与数理方程_A卷_试卷.pdf',
   year='2022-2023', term='第一学期', period='期末', paper='A卷')
ex(C, '2024《复变函数与数理方程》考试期中试卷回忆版（集电）.md', '试卷',
   '2024-2025学年_第一学期_期中_复变函数与数理方程_A卷_集电_回忆版_试卷.md',
   year='2024-2025', term='第一学期', period='期中', paper='A卷')
ex(C, '24-25-1-复变期中A卷.docx', '试卷',
   '2024-2025学年_第一学期_期中_复变函数与数理方程_A卷_试卷.docx',
   year='2024-2025', term='第一学期', period='期中', paper='A卷')
ex(C, '复变函数与数理方程2025-2026回忆版_0_1768722825982.pdf', '试卷',
   '2025-2026学年_复变函数与数理方程_回忆版_试卷.pdf',
   year='2025-2026', period='其他', paper='回忆版')


# ================================================================ 复变函数
C = '复变函数'
add(C, 'README.md', '其他', '课程说明.md')
SUB_OTHER = '其他学院参考试卷'
ex(C, '其他学院参考试卷/复变函数期末.pdf', '试卷',
   '复变函数_期末_试卷.pdf', period='期末', subdir=SUB_OTHER, paper='试卷')
ex(C, '其他学院参考试卷/安徽大学2011-2012复变函数试卷.pdf', '试卷',
   '2011-2012学年_第二学期_期末_复变函数_A卷_试卷.pdf',
   year='2011-2012', term='第二学期', period='期末', subdir=SUB_OTHER, paper='A卷')
for y, cnt, aext, pext, aspace in [
    ('2011-2012', '11-12', '.doc', '.doc', ' '),
    ('2012-2013', '12-13', '.doc', '.pdf', ''),
    ('2013-2014', '13-14', '.doc', '.doc', ''),
    ('2014-2015', '14-15', '.doc', '.doc', ''),
    ('2015-2016', '15-16', '.pdf', '.pdf', ''),
]:
    ex(C, f'其他学院参考试卷/期末-{cnt}第一学期数理方法A卷答案{aspace}.doc' if aext == '.doc'
       else f'其他学院参考试卷/期末-{cnt}第一学期数理方法A卷答案.pdf', '答案与解析',
       f'{y}学年_第一学期_期末_数理方法_A卷_答案{aext}',
       year=y, term='第一学期', period='期末', subdir=SUB_OTHER, paper='A卷',
       key_course='数理方法')
    ex(C, f'其他学院参考试卷/期末-{cnt}第一学期数理方法A卷试卷{pext}', '试卷',
       f'{y}学年_第一学期_期末_数理方法_A卷_试卷{pext}',
       year=y, term='第一学期', period='期末', subdir=SUB_OTHER, paper='A卷',
       key_course='数理方法')
add(C, '复变函数复习大纲.pdf', '笔记与复习', '复变函数_复习大纲.pdf')
add(C, '复变函数课后习题答案.pdf', '习题与答案', '复变函数_课后习题答案.pdf')

ex(C, '期中/02 2023-2024-1       期中试卷参考答案.pdf', '答案与解析',
   '2023-2024学年_第一学期_期中_复变函数与数理方程_答案.pdf',
   year='2023-2024', term='第一学期', period='期中', paper='试卷',
   key_course='复变函数与数理方程')
ex(C, '期中/04 2024-2025-2      期中试卷参考答案.pdf', '答案与解析',
   '2024-2025学年_第二学期_期中_复变函数与数理方程_答案.pdf',
   year='2024-2025', term='第二学期', period='期中', paper='试卷',
   key_course='复变函数与数理方程')
ex(C, '期中/19-20期中.pdf', '试卷',
   '2019-2020学年_第一学期_期中_复变函数_A卷_试卷.pdf',
   year='2019-2020', term='第一学期', period='期中', paper='A卷')
ex(C, '期中/21-22.pdf', '试卷', '2021-2022学年_期中_复变函数_试卷.pdf',
   year='2021-2022', period='期中', paper='试卷')
ex(C, '期中/22-23.pdf', '试卷', '2022-2023学年_期中_复变函数_试卷.pdf',
   year='2022-2023', period='期中', paper='试卷')
ex(C, '期中/25-26 复变函数 期中及解析.pdf', '试卷',
   '2025-2026学年_期中_复变函数_试卷及答案.pdf',
   year='2025-2026', period='期中', paper='试卷')
ex(C, '期中/《复变函数与数理方程》23-24期中.pdf', '试卷',
   '2023-2024学年_第一学期_期中_复变函数与数理方程_试卷.pdf',
   year='2023-2024', term='第一学期', period='期中', paper='试卷',
   key_course='复变函数与数理方程')
ex(C, '期中/《复变函数与数理方程》24-25期中.pdf', '试卷',
   '2024-2025学年_第二学期_期中_复变函数与数理方程_试卷.pdf',
   year='2024-2025', term='第二学期', period='期中', paper='试卷',
   key_course='复变函数与数理方程')
ex(C, '期中/未知年份.pdf', '试卷', '复变函数_期中_未知年份_试卷.pdf',
   period='期中', paper='未知年份')

ex(C, '期末/18-19期末A.pdf', '试卷',
   '2018-2019学年_第一学期_期末_数学物理方法_A卷_试卷.pdf',
   year='2018-2019', term='第一学期', period='期末', paper='A卷', key_course='数学物理方法')
ex(C, '期末/19-20-1-A卷答案与评分标准模板_201911.docx', '答案与解析',
   '2019-2020学年_第一学期_期末_复变函数_A卷_答案.docx',
   year='2019-2020', term='第一学期', period='期末', paper='A卷')
ex(C, '期末/19-20-1-B卷答案与评分标准模板_201911.docx', '答案与解析',
   '2019-2020学年_第一学期_期末_复变函数_B卷_答案.docx',
   year='2019-2020', term='第一学期', period='期末', paper='B卷')
ex(C, '期末/19-20-A.docx', '试卷',
   '2019-2020学年_第一学期_期末_复变函数_A卷_试卷.docx',
   year='2019-2020', term='第一学期', period='期末', paper='A卷')
ex(C, '期末/19-20-B（13-14）.docx', '试卷',
   '2019-2020学年_第一学期_期末_复变函数_B卷_试卷.docx',
   year='2019-2020', term='第一学期', period='期末', paper='B卷')
ex(C, '期末/19-20.pdf', '试卷',
   '2019-2020学年_第一学期_期中_数学物理方法_试卷.pdf',
   year='2019-2020', term='第一学期', period='期中', paper='试卷', key_course='数学物理方法')

ex(C, '期末/2011-2012数理方法期末试卷/《数理方法》考试试卷（A卷）2011.pdf', '试卷',
   '2011-2012学年_第一学期_期末_数理方法_A卷_试卷.pdf',
   year='2011-2012', term='第一学期', period='期末', paper='A卷', key_course='数理方法')
ex(C, '期末/2011-2012数理方法期末试卷/《数理方法》（A卷）参考答案2011 .pdf', '答案与解析',
   '2011-2012学年_第一学期_期末_数理方法_A卷_答案.pdf',
   year='2011-2012', term='第一学期', period='期末', paper='A卷', key_course='数理方法')
ex(C, '期末/2013数理方法A卷.pdf', '试卷',
   '2013-2014学年_第一学期_期末_数理方法_A卷_试卷.pdf',
   year='2013-2014', term='第一学期', period='期末', paper='A卷', key_course='数理方法')
ex(C, '期末/2013数理方法A卷参考答案.pdf', '答案与解析',
   '2013-2014学年_第一学期_期末_数理方法_A卷_答案.pdf',
   year='2013-2014', term='第一学期', period='期末', paper='A卷', key_course='数理方法')
ex(C, '期末/2014-2015数理方法期末试卷/2014数理方法A卷.doc', '试卷',
   '2014-2015学年_第一学期_期末_数理方法_A卷_试卷.doc',
   year='2014-2015', term='第一学期', period='期末', paper='A卷', key_course='数理方法')
ex(C, '期末/2014-2015数理方法期末试卷/2014数理方法A卷参考答案.pdf', '答案与解析',
   '2014-2015学年_第一学期_期末_数理方法_A卷_答案.pdf',
   year='2014-2015', term='第一学期', period='期末', paper='A卷', key_course='数理方法')
ex(C, '期末/2018-2019数理方法期末试卷.pdf', '试卷',
   '2018-2019学年_第一学期_期末_数学物理方法_A卷_试卷及答案.pdf',
   year='2018-2019', term='第一学期', period='期末', paper='A卷', key_course='数学物理方法')
ex(C, '期末/2018期中(1).pdf', '试卷', '2018学年_期中_大学物理_试卷.pdf',
   year='2018', period='期中', paper='试卷', key_course='大学物理')
ex(C, '期末/2019-2020复变函数期中A卷_HJ.doc', '试卷',
   '2019-2020学年_期中_复变函数_A卷_试卷.doc',
   year='2019-2020', period='期中', paper='A卷')
ex(C, '期末/2019期中答案.doc', '答案与解析',
   '2019-2020学年_期中_复变函数_A卷_答案.doc',
   year='2019-2020', period='期中', paper='A卷')
ex(C, '期末/2020期中答案.pdf', '答案与解析',
   '2020学年_期中_大学物理_答案.pdf',
   year='2020', period='期中', paper='答案', key_course='大学物理')
ex(C, '期末/2021期中.pdf', '试卷',
   '2021学年_期中_大学物理_试卷.pdf',
   year='2021', period='期中', paper='试卷', key_course='大学物理')
# 期末/一张试卷 6 张图片：经逐张核对，ba7d/fa02/de9f/794a 为同一份 4 页期末试卷
# （第1-4页），QQ43/QQ48 为 2021-2022 第二学期《复变函数与数理方程》期中试卷第2/1页。
for mid, nm in [
    ('m_7120e1117074d323', '复变函数_期末_试卷_照片01.png'),
    ('m_7ad13c56b6cc2e48', '复变函数_期末_试卷_照片02.png'),
    ('m_57a558eb5abe7553', '复变函数_期末_试卷_照片03.png'),
    ('m_7c0de21c2405295f', '复变函数_期末_试卷_照片04.png'),
]:
    m = next(x for x in json.load(open(INP, encoding='utf-8'))['materials'] if x['id'] == mid)
    add(C, m['relpath'], '试卷', nm, period='期末', subdir='一张试卷',
        dedupe_key='复变函数|||期末|一张试卷')
for mid, nm in [
    ('m_c5f55ece594e817a', '2021-2022学年_第二学期_期中_复变函数与数理方程_试卷_照片1.jpg'),
    ('m_95e631b553c896a4', '2021-2022学年_第二学期_期中_复变函数与数理方程_试卷_照片2.jpg'),
]:
    m = next(x for x in json.load(open(INP, encoding='utf-8'))['materials'] if x['id'] == mid)
    add(C, m['relpath'], '试卷', nm, year='2021-2022', period='期中', subdir='一张试卷',
        dedupe_key='复变函数与数理方程|2021-2022|第二学期|期中|试卷')
ex(C, '期末/复变安徽大学 2022-2023 学年第 1 学期.pdf', '试卷',
   '2022-2023学年_第一学期_期末_复变函数与数理方程_A卷_试卷.pdf',
   year='2022-2023', term='第一学期', period='期末', paper='A卷', key_course='复变函数与数理方程')
ex(C, '期末/往年试卷.doc', '试卷', '复变函数_往年试卷.doc', period='期末', paper='试卷')
ex(C, '期末/期末试卷.pdf', '试卷', '复变函数_期末试卷.pdf', period='期末', paper='试卷')

SUB_BEN = '本学院历年试卷/期中考试'
for i in range(1, 4):
    ex(C, f'本学院历年试卷/期中考试/21-22复变期中{i}.jpg', '试卷',
       f'2021-2022学年_期中_复变函数_试卷_照片{i}.jpg',
       year='2021-2022', period='期中', subdir=SUB_BEN, paper='试卷')
ex(C, '本学院历年试卷/期中考试/23-24复变函数期中.jpg', '试卷',
   '2023-2024学年_期中_复变函数_试卷.jpg',
   year='2023-2024', period='期中', subdir=SUB_BEN, paper='试卷')
ex(C, '试卷/期中/CFm23.pdf', '试卷',
   '2022-2023学年_第二学期_期中_复变函数_试卷.pdf',
   year='2022-2023', term='第二学期', period='期中', paper='试卷')
ex(C, '试卷/期末/22年夏复变期末A卷.pdf', '试卷',
   '2022学年_夏季_期末_复变函数_A卷_试卷.pdf',
   year='2022', term='夏季', period='期末', paper='A卷')
# 23夏光电：两份文本完全相同，文件较大的一份含 5 张图，保留之
ex(C, '试卷/期末/23夏复变期末光电 (1)_202505131500_21313(1).pdf', '试卷',
   '2022-2023学年_第二学期_期末_复变函数_A卷_试卷.pdf',
   year='2022-2023', term='第二学期', period='期末', paper='A卷')
ex(C, '试卷/期末/23夏复变期末光电.pdf', '试卷',
   '2022-2023学年_第二学期_期末_复变函数_A卷_试卷.pdf',
   year='2022-2023', term='第二学期', period='期末', paper='A卷',
   duplicate_of='m_ce86615aa50353eb')
ex(C, '试卷/期末/复变函数-2024.2new.pdf', '试卷',
   '2023-2024学年_第二学期_期末_复变函数_A卷_试卷.pdf',
   year='2023-2024', term='第二学期', period='期末', paper='A卷')
# 许振朋讲义（课件）
for fn, nm in [('CF1_光电.pdf', 'CF1_光电_课件.pdf'),
               ('CF2_光电.pdf', 'CF2_光电_课件.pdf'),
               ('CF3_光电 (1).pdf', 'CF3_光电_课件_版本2.pdf'),
               ('CF3_光电.pdf', 'CF3_光电_课件.pdf'),
               ('CF4_光电.pdf', 'CF4_光电_课件.pdf'),
               ('CF5_光电.pdf', 'CF5_光电_课件.pdf')]:
    dk = '复变函数|2024-2025|第二学期|课件|CF3_光电' if 'CF3' in fn else ''
    add(C, f'试卷/讲义（许振朋，2025）/{fn}', '课件', nm,
        year='2024-2025', dedupe_key=dk)


# ================================================================ 计算机网络
C = '计算机网络'
CH = '计算机网络'
ex(C, '18-19计算机网络试卷-B卷-参考答案(1).doc', '答案与解析',
   '2018-2019学年_期末_计算机网络_B卷_答案.doc',
   year='2018-2019', period='期末', paper='B卷')
ex(C, '18-19计算机网络试卷-B卷.doc', '试卷',
   '2018-2019学年_期末_计算机网络_B卷_试卷.doc',
   year='2018-2019', period='期末', paper='B卷')
ex(C, '20-21计算机网络A卷答案及评分标准.doc', '答案与解析',
   '2020-2021学年_期末_计算机网络_A卷_答案.doc',
   year='2020-2021', period='期末', paper='A卷')
ex(C, '20-21计算机网络考试A卷.doc', '试卷',
   '2020-2021学年_期末_计算机网络_A卷_试卷.doc',
   year='2020-2021', period='期末', paper='A卷')
add(C, '2024计算机网络内容重点.docx', '笔记与复习', '计算机网络_2024内容重点.docx')
ex(C, '2026-2027-1-计算机网络期中考试试卷（考生回忆版）.pdf', '试卷',
   '2026-2027学年_第一学期_期中_计算机网络_考生回忆版_试卷.pdf',
   year='2026-2027', term='第一学期', period='期中', paper='试卷')
add(C, '24级计算机网络期中复习PPT.pptx', '课件', '2024级_计算机网络_期中复习_课件.pptx')
for i in range(1, 8):
    add(C, f'Practice/思考题_第{i}章.pdf', '习题与答案', f'第{i:02d}章_思考题.pdf',
        subdir='Practice')
add(C, 'readme.md', '其他', '课程说明.md')
add(C, '作业/lab1.doc', '作业与实验', '实验1_WireShark软件使用与以太网帧格式_实验报告.doc')
add(C, '作业/实验2-IP及TCP协议分析.docx', '作业与实验', '实验2_IP及TCP协议分析_实验报告.docx')
ex(C, '其他学院试卷/安徽大学互联网学院21-22计网期中试卷.pdf', '试卷',
   '2021-2022学年_期中_计算机网络_安徽大学互联网学院_试卷.pdf',
   year='2021-2022', period='期中', subdir='其他学院试卷', paper='互联网学院',
   key_course='计算机网络')
ex(C, '其他学院试卷/安徽大学互联网学院21-22计网期中试卷参考答案.pdf', '答案与解析',
   '2021-2022学年_期中_计算机网络_安徽大学互联网学院_答案.pdf',
   year='2021-2022', period='期中', subdir='其他学院试卷', paper='互联网学院',
   key_course='计算机网络')
add(C, '复习资料/1-4作业.md', '习题与答案', '计算机网络_1-4章作业习题整理.md')
add(C, '复习资料/1-4整理.md', '笔记与复习', '计算机网络_1-4章复习整理.md')
ex(C, '复习资料/final.doc', '试卷', '计算机网络_期末试卷.doc',
   period='期末', paper='final')
ex(C, '复习资料/final.pdf', '试卷', '计算机网络_期末试卷.pdf',
   period='期末', paper='final')
add(C, '复习资料/缩写和全称.docx', '笔记与复习', '计算机网络_缩写和全称.docx')
ex(C, '安徽大学10-11网络原理试卷.pdf', '试卷',
   '2010-2011学年_期末_计算机网络_试卷.pdf',
   year='2010-2011', period='期末', paper='试卷')
ex(C, '安徽大学11-12网络原理试卷.pdf', '试卷',
   '2011-2012学年_期末_计算机网络_试卷.pdf',
   year='2011-2012', period='期末', paper='试卷')
ex(C, '安徽大学2025-2026学年第一学期《网络原理》期中考试试卷 - v2.pdf', '试卷',
   '2025-2026学年_第一学期_期中_计算机网络_试卷_v2.pdf',
   year='2025-2026', term='第一学期', period='期中', paper='试卷')
ex(C, '安徽大学2026-2027学年第一学期《网络原理》期中考试试卷.pdf', '试卷',
   '2026-2027学年_第一学期_期中_计算机网络_试卷.pdf',
   year='2026-2027', term='第一学期', period='期中', paper='试卷')
add(C, '计算机网络 术语英文缩写.docx', '笔记与复习', '计算机网络_术语英文缩写.docx')
ex(C, '计算机网络-互联网学院2019-2020期末考试A卷.pdf', '试卷',
   '2019-2020学年_期末_计算机网络_互联网学院_A卷_试卷.pdf',
   year='2019-2020', period='期末', paper='A卷')
ex(C, '计算机网络-互联网学院2019-2020期末考试A卷答案及评分标准(1).pdf', '答案与解析',
   '2019-2020学年_期末_计算机网络_互联网学院_A卷_答案.pdf',
   year='2019-2020', period='期末', paper='A卷')
add(C, '计算机网络复习题-传输层.pdf', '习题与答案', '计算机网络_传输层复习题.pdf')
SUB_LAB = '计算机网络实验'
add(C, '计算机网络实验/实验1 操作步骤.pdf', '作业与实验', '实验1_操作步骤.pdf', subdir=SUB_LAB)
add(C, '计算机网络实验/实验1 环境介绍与基本操作v7.pdf', '作业与实验',
    '实验1_环境介绍与基本操作.pdf', subdir=SUB_LAB)
add(C, '计算机网络实验/实验2 VLAN 实验v4 (1).pdf', '作业与实验',
    '实验2_VLAN实验.pdf', subdir=SUB_LAB)
add(C, '计算机网络实验/实验3 链路聚合与STP协议v2.pptx', '作业与实验',
    '实验3_链路聚合与STP协议.pptx', subdir=SUB_LAB)
add(C, '计算机网络实验/实验4 单臂路由v3.pdf', '作业与实验',
    '实验4_单臂路由.pdf', subdir=SUB_LAB)
add(C, '计算机网络实验/实验三操作步骤.pdf', '作业与实验',
    '实验三_操作步骤.pdf', subdir=SUB_LAB)
add(C, '计算机网络实验/实验二操作步骤v2.pdf', '作业与实验',
    '实验二_操作步骤.pdf', subdir=SUB_LAB)
add(C, '计算机网络实验/实验四操作步骤v2.pdf', '作业与实验',
    '实验四_操作步骤.pdf', subdir=SUB_LAB)
add(C, '计算机网络自顶向下方法Solutions-7th-Edition.pdf', '习题与答案',
    '计算机网络自顶向下方法_第7版_习题解答.pdf')
add(C, '计网_202501131633_24424.pdf', '笔记与复习', '计算机网络_复习资料_20250113.pdf')
ex(C, '试题-安徽大学2024-2025学年第二学期《网络原理》期中考试试卷.pdf', '试卷',
   '2024-2025学年_第二学期_期中_计算机网络_试卷.pdf',
   year='2024-2025', term='第二学期', period='期中', paper='试卷')
for n, title in [(1, '概述'), (2, '物理层'), (3, '数据链路层'), (4, '网络层'),
                 (5, '运输层'), (6, '应用层'), (7, '网络安全'),
                 (8, '互联网上的音频和视频服务'), (9, '无线网络和移动网络')]:
    sep = ' ' if n in (7, 9) else '-'
    add(C, f'课件/计算机网络第8版课件-第{n}章{sep}{title}.pptx', '课件',
        f'第{n:02d}章_{title}_课件.pptx')
add(C, '通用资料/1.pcapng', '代码与项目', '1.pcapng')
add(C, "通用资料/Wireshark_User's_Guide.pdf", '教材', "Wireshark_User's_Guide.pdf")
for n, slug, title in [
    (1, 'introduction', 'Introduction'),
    (2, 'physical-layer', 'Physical_Layer'),
    (3, 'data-link-layer', 'Data_Link_Layer'),
    (4, 'MAC-sublayer', 'MAC_Sublayer'),
    (5, 'network-layer', 'Network_Layer'),
    (6, 'transport-layer', 'Transport_Layer'),
    (7, 'application-layer', 'Application_Layer'),
]:
    add(C, f'通用资料/chapter-{n:02d}-{slug}.pdf', '课件',
        f'第{n:02d}章_{title}_课件.pdf')


# ================================================================ 操作系统
C = '操作系统'
# 1/2 为试卷，3/4 为对应答案（题干核对：1→3，2→4）
ex(C, '1.doc', '试卷', '操作系统_试卷1.doc', period='其他', paper='试卷1')
ex(C, '3.doc', '答案与解析', '操作系统_试卷1_答案.doc', period='其他', paper='试卷1')
ex(C, '2.doc', '试卷', '操作系统_试卷2.doc', period='其他', paper='试卷2')
ex(C, '4.doc', '答案与解析', '操作系统_试卷2_答案.doc', period='其他', paper='试卷2')
ex(C, '2026-2027-1-操作系统期中考试试卷（考生回忆版）.pdf', '试卷',
   '2026-2027学年_第一学期_期中_操作系统_考生回忆版_试卷.pdf',
   year='2026-2027', term='第一学期', period='期中', paper='试卷')
NEW_SUB = '2026年新版'
NEW_SLIDES = [
    ('Lesson01_Course Overview.pdf', 'Lesson01_Course_Overview_课件.pdf'),
    ('Lesson01_Introduction1.pdf', 'Lesson01_Introduction1_课件.pdf'),
    ('Lesson02_Introduction2.pdf', 'Lesson02_Introduction2_课件.pdf'),
    ('Lesson03_OS_CLI1.pdf', 'Lesson03_OS_CLI1_课件.pdf'),
    ('Lesson03_Operating-System Structures1.pdf', 'Lesson03_Operating-System_Structures1_课件.pdf'),
    ('Lesson04_Operating-System Structures2.pdf', 'Lesson04_Operating-System_Structures2_课件.pdf'),
    ('Lesson05_OS_CLI2.pdf', 'Lesson05_OS_CLI2_课件.pdf'),
    ('Lesson05_Operating-System Structures3.pdf', 'Lesson05_Operating-System_Structures3_课件.pdf'),
    ('Lesson06_Processes1.pdf', 'Lesson06_Processes1_课件.pdf'),
    ('Lesson07_OS_CLI3.pdf', 'Lesson07_OS_CLI3_课件.pdf'),
    ('Lesson07_Quiz1.pdf', 'Lesson07_Quiz1_课件.pdf'),
]
for fn, nm in NEW_SLIDES:
    add(C, f'2026年新版/{fn}', '课件', nm, subdir=NEW_SUB)
add(C, 'Practice/excercise/1.docx', '习题与答案', '操作系统_练习1.docx',
    dedupe_key='操作系统|练习1|选择题')
for fn, nm in [('ch06_Excise1.ppt', '第06章_习题1.ppt'),
               ('ch06_Excise2.ppt', '第06章_习题2.ppt'),
               ('ch07_Excise.ppt', '第07章_习题.ppt'),
               ('ch08_excise.ppt', '第08章_习题.ppt')]:
    add(C, f'Practice/excercise/{fn}', '习题与答案', nm)
add(C, 'readme.md', '其他', '课程说明.md')
add(C, '习题课.docx', '习题与答案', '操作系统_习题课.docx')
add(C, '实验报告模板 - 副本.md', '文书与模板', '实验报告_模板.md')
for fn in ['处理机调度与死锁', '存储器管理', '操作系统', '虚拟存储器', '输入输出系统', '进程的描述与控制']:
    add(C, f'思维导图/{fn}.emmx', '笔记与复习', f'{fn}_思维导图.emmx')
# 操作系统实验：代码与实验说明整体保留原目录结构
add(C, '操作系统实验/6次的实验内容.txt', '作业与实验', '操作系统实验_实验内容.txt')
add(C, '操作系统实验/readme.md', '其他', '操作系统实验_说明.md')
_exp_items = [m for m in json.load(open(INP, encoding='utf-8'))['materials']
              if m['course'] == '操作系统' and m['relpath'].startswith('操作系统实验/')]
for m in _exp_items:
    rel = m['relpath']
    if rel in ('操作系统实验/6次的实验内容.txt', '操作系统实验/readme.md'):
        continue
    sub = os.path.dirname(rel)  # e.g. 操作系统实验/作业调度
    add(C, rel, '代码与项目', os.path.basename(rel), subdir=sub)
# 旧版课件（各章 PDF）
for fn, nm in [
    ('第一章-操作系统引论1.pdf', '第01章_操作系统引论_1_课件.pdf'),
    ('第一章-操作系统引论2.pdf', '第01章_操作系统引论_2_课件.pdf'),
    ('第二章-进程描述与控制1.pdf', '第02章_进程描述与控制_1_课件.pdf'),
    ('第二章-进程描述与控制2.pdf', '第02章_进程描述与控制_2_课件.pdf'),
    ('第二章-进程描述与控制3.pdf', '第02章_进程描述与控制_3_课件.pdf'),
    ('第二章-进程描述与控制4.pdf', '第02章_进程描述与控制_4_课件.pdf'),
    ('第二章-进程描述与控制5.pdf', '第02章_进程描述与控制_5_课件.pdf'),
    ('第三章-处理机的调度与死锁1.pdf', '第03章_处理机的调度与死锁_1_课件.pdf'),
    ('第四章-存储器管理（对比选择上传）.pdf', '第04章_存储器管理_课件.pdf'),
    ('第五章-虚拟存储器.pdf', '第05章_虚拟存储器_课件.pdf'),
    ('第七章-文件管理.pdf', '第07章_文件管理_课件.pdf'),
]:
    add(C, fn, '课件', nm)
add(C, '通用资料/Andrew S. Tanenbaum - Modern Operating Systems.pdf', '教材',
    'Modern_Operating_Systems_Andrew_S._Tanenbaum.pdf')
add(C, '通用资料/Operating_system_concepts.pdf', '教材', 'Operating_System_Concepts.pdf')
for fn, nm in [
    ('ch01_NEW.ppt', 'ch01_NEW_课件.ppt'),
    ('ch02.ppt', 'ch02_课件.ppt'),
    ('ch03.ppt', 'ch03_课件.ppt'),
    ('ch04 - new.ppt', 'ch04_NEW_课件.ppt'),
    ('ch05_Stu.ppt', 'ch05_Stu_课件.ppt'),
    ('ch06_stu.ppt', 'ch06_stu_课件.ppt'),
    ('ch07_NEW.ppt', 'ch07_NEW_课件.ppt'),
    ('ch08.ppt', 'ch08_课件.ppt'),
]:
    add(C, f'通用资料/{fn}', '课件', nm)
add(C, '通用资料/yexiaol.pptx', '课件', 'pthread线程示例_课件.pptx')
add(C, '通用资料/资料/1(期末神秘文件）.docx', '习题与答案',
    '操作系统_期末选择题库.docx', dedupe_key='操作系统|练习1|选择题')
add(C, '通用资料/资料/midterm_bank.docx', '习题与答案', '操作系统_期中题库.docx')


# ================================================================ 离散数学
C = '离散数学'
ex(C, '18-19离散A.pdf', '试卷', '2018-2019学年_期末_离散数学_A卷_试卷.pdf',
   year='2018-2019', period='期末', volume='通用', paper='A卷')
ex(C, '19-20离散B.pdf', '试卷', '2019-2020学年_期末_离散数学_B卷_试卷.pdf',
   year='2019-2020', period='期末', volume='通用', paper='B卷')
ex(C, '20-21离散.doc', '试卷',
   '2020-2021学年_第一学期_期末_离散数学_A卷_试卷.doc',
   year='2020-2021', term='第一学期', period='期末', volume='通用', paper='A卷')
for fn, typ, suffix, year, term, paper in [
    ('2009—2010年离散数学（上）A卷.doc', '试卷', '试卷', '2009-2010', '第一学期', 'A卷'),
    ('2009—2010年离散数学（上）A卷参考答案.doc', '答案与解析', '答案', '2009-2010', '第一学期', 'A卷'),
    ('2010—2011年离散数学（上）试卷（A卷）.doc', '试卷', '试卷', '2010-2011', '第一学期', 'A卷'),
    ('2010—2011年离散数学（上）试卷（A卷）答案.doc', '答案与解析', '答案', '2010-2011', '第一学期', 'A卷'),
    ('2011-2012.1.《离散数学上》试卷A卷.doc', '试卷', '试卷', '2011-2012', '第一学期', 'A卷'),
    ('2011-2012.1.《离散数学上》试卷A参考答案及评分标准.doc', '答案与解析', '答案', '2011-2012', '第一学期', 'A卷'),
]:
    dup = 'm_69913793b8ed72e0' if fn == '2010—2011年离散数学（上）试卷（A卷）.doc' else ''
    name = f'{year}学年_{term}_期末_离散数学_上册_{paper}_{suffix}.doc'
    ex(C, fn, typ, name, year=year, term=term, period='期末', volume='上册', paper=paper,
       duplicate_of=dup)
ex(C, '2020-2021.1.《离散数学上》期中试卷.pdf', '试卷',
   '2020-2021学年_第一学期_期中_离散数学_上册_试卷.pdf',
   year='2020-2021', term='第一学期', period='期中', volume='上册', paper='试卷')
ex(C, '2020-2021.1.《离散数学上》期中试卷参考答案及评分标准(2).pdf', '答案与解析',
   '2020-2021学年_第一学期_期中_离散数学_上册_答案.pdf',
   year='2020-2021', term='第一学期', period='期中', volume='上册', paper='试卷')
ex(C, '2020-2021.2《离散数学》期末试卷A卷最终版.pdf', '试卷',
   '2020-2021学年_第二学期_期末_离散数学_A卷_试卷.pdf',
   year='2020-2021', term='第二学期', period='期末', volume='通用', paper='A卷')
ex(C, '2020-2021.2《离散数学》样卷b卷.pdf', '试卷',
   '2020-2021学年_第二学期_模拟_离散数学_B卷_试卷.pdf',
   year='2020-2021', term='第二学期', period='模拟', volume='通用', paper='B卷')
add(C, '2020-2021期中.pdf', '习题与答案',
    '2021-2022学年_第二学期_离散数学_随堂作业一.pdf', year='2021-2022', volume='通用')
ex(C, '2021-2022.2《离散数学》期末试卷A卷最终版.pdf', '试卷',
   '2021-2022学年_第二学期_期末_离散数学_A卷_试卷.pdf',
   year='2021-2022', term='第二学期', period='期末', volume='通用', paper='A卷')
ex(C, '2022-2023.2.《离散数学下》期末考试试B卷 提交版.pdf', '试卷',
   '2022-2023学年_第二学期_期末_离散数学_下册_B卷_试卷.pdf',
   year='2022-2023', term='第二学期', period='期末', volume='下册', paper='B卷')
ex(C, '2022-2023《离散数学》期末考试7月3日(A)(1).docx', '试卷',
   '2022-2023学年_第二学期_期末_离散数学_上册_A卷_试卷.docx',
   year='2022-2023', term='第二学期', period='期末', volume='上册', paper='A卷',
   duplicate_of='m_2a186b4a5414b33f')
ex(C, '2025年离散数学期中试卷-个人回忆版.pdf', '试卷',
   '2025学年_期中_离散数学_个人回忆版_试卷.pdf',
   year='2025', period='期中', volume='通用', paper='试卷')
ex(C, '22-23离散.pdf', '试卷', '2022-2023学年_期末_离散数学_试卷.pdf',
   year='2022-2023', period='期末', volume='通用', paper='试卷')
add(C, 'README.md', '其他', '课程说明_人工智能学院.md')
add(C, 'README__2.md', '其他', '课程说明_石溪学院.md')
add(C, '《离散数学(方世昌)》习题解答.pdf', '习题与答案',
    '离散数学_方世昌_习题解答.pdf', volume='通用',
    dedupe_key='离散数学|方世昌|习题解答')
add(C, '离散数学(方世昌版)习题解答.pdf', '习题与答案',
    '离散数学_方世昌版_习题解答.pdf', volume='通用',
    dedupe_key='离散数学|方世昌|习题解答')
add(C, '【2019-2020】离散数学-A卷.pdf.pdf', '试卷',
    '2019-2020学年_第二学期_期末_离散数学_上册_A卷_试卷.pdf',
    volume='上册', period='期末', year='2019-2020',
    dedupe_key='离散数学|2019-2020|第二学期|期末|A卷',
    duplicate_of='m_52e9d3055cf00e65')
add(C, '离散数学（第三版）课后习题答案.pdf', '习题与答案',
    '离散数学_第三版_课后习题答案.pdf', volume='通用')

# 图片试卷组（扫描/拍照）
IMG_GROUPS = [
    ('2016-2017《离散数学 B卷》试卷和答案/', '试卷', '2016-2017', '', 'B卷', '试卷及答案'),
    ('2017-2018《离散数学 上 A卷》/', '试卷', '2017-2018', '', 'A卷', '试卷'),
    ('2017-2018《离散数学 上 A卷》答案/', '答案与解析', '2017-2018', '', 'A卷', '答案'),
    ('2018-2019《离散数学 上 B卷》试卷和答案/', '试卷', '2018-2019', '', 'B卷', '试卷及答案'),
    ('2019-2020《离散数学 上 B卷》/', '试卷', '2019-2020', '', 'B卷', '试卷'),
    ('2019-2020《离散数学 上 B卷》答案/', '答案与解析', '2019-2020', '', 'B卷', '答案'),
]
_all_ms = json.load(open(INP, encoding='utf-8'))['materials']
for prefix, typ, year, term, paper, suffix in IMG_GROUPS:
    items = sorted([m for m in _all_ms if m['course'] == '离散数学' and m['relpath'].startswith(prefix)
                    and '/' not in m['relpath'][len(prefix):]], key=lambda x: x['relpath'])
    for idx, m in enumerate(items, 1):
        name = f'{year}学年_期末_离散数学_上册_{paper}_{suffix}_{idx}{m["ext"]}'
        ex(C, m['relpath'], typ, name, year=year, term=term, period='期末',
           volume='上册', paper=paper)

# 离散数学 PPT（章节讲义）
for m in _all_ms:
    if m['course'] == '离散数学' and m['relpath'].startswith('离散数学PPT/'):
        stem = os.path.splitext(os.path.basename(m['relpath']))[0]
        add(C, m['relpath'], '课件', stem + '_课件' + m['ext'], volume='通用')

# Practice（英文 Rosen 习题答案）
add(C, 'Practice/AAA奇数题答案（英文）.pdf', '习题与答案',
    '离散数学_奇数题答案_英文.pdf', volume='通用')
for m in _all_ms:
    if m['course'] == '离散数学' and m['relpath'].startswith('Practice/偶数题答案（英文）/'):
        base = os.path.splitext(os.path.basename(m['relpath']))[0]
        add(C, m['relpath'], '习题与答案', base + '_偶数题答案.pdf', volume='通用')

# 通用资料（SBI 周课件 + 答案）
add(C, '通用资料/Answers_chapter1&2.pdf', '习题与答案',
    'Chapter1-2_习题答案.pdf', volume='通用')
for m in _all_ms:
    if m['course'] == '离散数学' and m['relpath'].startswith('通用资料/第'):
        base = os.path.splitext(os.path.basename(m['relpath']))[0]
        base = re.sub(r'\(\d+\)$', '', base).strip()
        base = re.sub(r'[\s\-]+', '_', base)
        add(C, m['relpath'], '课件', base + '_课件.pdf', volume='通用')

# 离散数学（上）/其他学院试卷
P = '离散数学(上)/其他学院试卷/'
for yn, year, paper, typ, suffix in [
    ('2009—2010年离散数学（上）A卷.pdf', '2009-2010', 'A卷', '试卷', '试卷'),
    ('2009—2010年离散数学（上）A卷参考答案.pdf', '2009-2010', 'A卷', '答案与解析', '答案'),
    ('2010—2011年离散数学（上）试卷（A卷）.pdf', '2010-2011', 'A卷', '试卷', '试卷'),
    ('2010—2011年离散数学（上）试卷（A卷）答案.pdf', '2010-2011', 'A卷', '答案与解析', '答案'),
    ('2011-2012.1.《离散数学上》试卷A卷.pdf', '2011-2012', 'A卷', '试卷', '试卷'),
    ('2011-2012.1.《离散数学上》试卷A参考答案及评分标准.pdf', '2011-2012', 'A卷', '答案与解析', '答案'),
]:
    ex(C, P + yn, typ,
       f'{year}学年_第一学期_期末_离散数学_上册_{paper}_{suffix}.pdf',
       year=year, term='第一学期', period='期末', volume='上册', paper=paper)
ex(C, P + '2019-2020.2《离散数学》试卷a卷_v2.pdf', '试卷',
   '2019-2020学年_第二学期_期末_离散数学_上册_A卷_试卷.pdf',
   year='2019-2020', term='第二学期', period='期末', volume='上册', paper='A卷')
ex(C, P + '2020-2021.2《离散数学》样卷a卷 (1).pdf', '试卷',
   '2020-2021学年_第二学期_模拟_离散数学_上册_A卷_试卷.pdf',
   year='2020-2021', term='第二学期', period='模拟', volume='上册', paper='A卷')
ex(C, P + '2022-2023-2离散数学期末试卷A参考答案.doc', '答案与解析',
   '2022-2023学年_第二学期_期末_离散数学_上册_A卷_答案.doc',
   year='2022-2023', term='第二学期', period='期末', volume='上册', paper='A卷')
ex(C, P + '2022-2023《离散数学》期末考试7月3日(A).docx', '试卷',
   '2022-2023学年_第二学期_期末_离散数学_上册_A卷_试卷.docx',
   year='2022-2023', term='第二学期', period='期末', volume='上册', paper='A卷')
add(C, P + '日志.txt', '其他', '离散数学上_其他学院试卷整理日志.txt', volume='上册')
ex(C, P + '离散a卷1.pdf', '试卷', '离散数学_A卷_扫描版1.pdf',
   period='期末', volume='上册', paper='A卷扫描1')
ex(C, P + '离散a卷2.pdf', '试卷', '离散数学_A卷_扫描版2.pdf',
   period='期末', volume='上册', paper='A卷扫描2')
ex(C, P + '离散数学上2019-2020B卷.docx', '试卷',
   '2019-2020学年_期末_离散数学_上册_B卷_试卷.docx',
   year='2019-2020', period='期末', volume='上册', paper='B卷')
ex(C, P + '计算机学院2010—2011年离散数学（上）试卷（A卷定稿） (1).doc', '试卷',
   '2010-2011学年_第一学期_期末_离散数学_上册_A卷_试卷.doc',
   year='2010-2011', term='第一学期', period='期末', volume='上册', paper='A卷')

P = '离散数学(上)/本学院试卷/'
ex(C, P + '离散数学期中试卷(21级机器人四班).png', '试卷',
   '2021级_离散数学_上册_期中_机器人四班_试卷.png',
   period='期中', volume='上册', paper='机器人四班')
add(C, P + '考前复习参考题目1(作业2).pdf', '习题与答案',
    '离散数学_上册_考前复习参考题目1.pdf', volume='上册')
add(C, P + '考前复习参考题目2(作业520).pdf', '习题与答案',
    '离散数学_上册_考前复习参考题目2.pdf', volume='上册')
add(C, P + '说明.txt', '其他', '离散数学上_本学院试卷说明.txt', volume='上册')

P = '离散数学(上)/笔记/'
add(C, P + '2023.1.27二到五章-王晗宇.pdf', '笔记与复习',
    '离散数学_上册_二到五章_笔记.pdf', volume='上册')
add(C, P + '离散数学第一章-王晗宇.pdf', '笔记与复习',
    '离散数学_上册_第一章_笔记.pdf', volume='上册')
add(C, P + '离散数学第一章图清晰版-王晗宇.png', '笔记与复习',
    '离散数学_上册_第一章_图_清晰版.png', volume='上册')

P = '离散数学(下)/其他学院试卷/'
ex(C, P + '离散数学下2012-2013期末试卷A卷.doc', '试卷',
   '2012-2013学年_第二学期_期末_离散数学_下册_A卷_试卷.doc',
   year='2012-2013', term='第二学期', period='期末', volume='下册', paper='A卷')
ex(C, P + '离散数学下2018-2019期末试卷A卷.pdf', '试卷',
   '2018-2019学年_期末_离散数学_下册_A卷_试卷.pdf',
   year='2018-2019', period='期末', volume='下册', paper='A卷')
ex(C, P + '离散数学下2019-2020学年期末试卷A卷.pdf', '试卷',
   '2019-2020学年_期末_离散数学_下册_A卷_试卷.pdf',
   year='2019-2020', period='期末', volume='下册', paper='A卷')
ex(C, P + '离散数学下2019-2020期末试卷(备).pdf', '试卷',
   '2019-2020学年_期末_离散数学_下册_备用卷_试卷.pdf',
   year='2019-2020', period='期末', volume='下册', paper='备用卷')
ex(C, P + '离散数学下2019-2020期末试卷B卷.pdf', '试卷',
   '2019-2020学年_期末_离散数学_下册_B卷_试卷.pdf',
   year='2019-2020', period='期末', volume='下册', paper='B卷')
add(C, P + '说明.txt', '其他', '离散数学下_其他学院试卷说明.txt', volume='下册')
ex(C, '离散数学(下)/期中/25-26-2离散数学（下）期中考试试卷（考生回忆版）.pdf', '试卷',
   '2025-2026学年_第二学期_期中_离散数学_下册_考生回忆版_试卷.pdf',
   year='2025-2026', term='第二学期', period='期中', volume='下册', paper='试卷')
ex(C, '离散数学(下)/期末/2025-2026-2离散数学（下）期末考试试卷（考生回忆版）.pdf', '试卷',
   '2025-2026学年_第二学期_期末_离散数学_下册_考生回忆版_试卷.pdf',
   year='2025-2026', term='第二学期', period='期末', volume='下册', paper='试卷')


# ================================================================ 数据结构
C = '数据结构'

def dsexam(rel, typ, name, year='', term='', period='', paper='', subdir='',
           duplicate_of='', key_course=None, key_paper=None):
    ex(C, rel, typ, name, year=year, term=term, period=period, subdir=subdir,
       paper=key_paper if key_paper is not None else paper,
       duplicate_of=duplicate_of, key_course=key_course)

dsexam('08_09（2）数据结构试卷A.doc', '试卷',
       '2008-2009学年_第二学期_期末_数据结构_A卷_试卷.doc',
       year='2008-2009', term='第二学期', period='期末', paper='A卷')
dsexam('2010-2011安徽大学数据结构期末试卷.doc', '试卷',
       '2010-2011学年_期末_数据结构_试卷.doc',
       year='2010-2011', period='期末', paper='试卷')
dsexam('2010-2011（2）数据结构B卷及答案.doc', '试卷',
       '2010-2011学年_第二学期_期末_数据结构_B卷_试卷及答案.doc',
       year='2010-2011', term='第二学期', period='期末', paper='B卷')
dsexam('2011-2012（2）数据结构卷.doc', '试卷',
       '2011-2012学年_第二学期_期末_数据结构_A卷_试卷.doc',
       year='2011-2012', term='第二学期', period='期末', paper='A卷')
dsexam('2012-2013安徽大学《数据结构》期末试卷.doc', '试卷',
       '2012-2013学年_期末_数据结构_试卷.doc',
       year='2012-2013', period='期末', paper='试卷')
dsexam('2012-2013（2）数据结构A卷及参考答案.doc', '试卷',
       '2012-2013学年_第二学期_期末_数据结构_A卷_试卷及答案.doc',
       year='2012-2013', term='第二学期', period='期末', paper='A卷')
dsexam('20122-2023（1）数据结构期末B卷答案(1).pdf', '答案与解析',
       '2022-2023学年_第一学期_期末_数据结构_B卷_答案.pdf',
       year='2022-2023', term='第一学期', period='期末', paper='B卷',
       duplicate_of='m_5a54cbdd88b4f8d6')
dsexam('2013-2014（1）数据结构试卷（A）.doc', '试卷',
       '2013-2014学年_第一学期_期末_数据结构_A卷_试卷.doc',
       year='2013-2014', term='第一学期', period='期末', paper='A卷')
dsexam('2013-2014（1）数据结构试卷（A）答案.doc', '答案与解析',
       '2013-2014学年_第一学期_期末_数据结构_A卷_答案.doc',
       year='2013-2014', term='第一学期', period='期末', paper='A卷')
dsexam('2013-2014（1）数据结构试卷（B）答案.doc', '答案与解析',
       '2013-2014学年_第一学期_期末_数据结构_B卷_答案.doc',
       year='2013-2014', term='第一学期', period='期末', paper='B卷')
dsexam('2014-2015（1）数据结构试卷（A）.doc', '试卷',
       '2014-2015学年_第一学期_期末_数据结构_A卷_试卷.doc',
       year='2014-2015', term='第一学期', period='期末', paper='A卷')
dsexam('2014-2015（1）数据结构试卷（A）答案.doc', '答案与解析',
       '2014-2015学年_第一学期_期末_数据结构_A卷_答案.doc',
       year='2014-2015', term='第一学期', period='期末', paper='A卷')
dsexam('2016-2017（1）数据结构试卷（A）.pdf', '试卷',
       '2016-2017学年_第一学期_期末_数据结构_A卷_试卷.pdf',
       year='2016-2017', term='第一学期', period='期末', paper='A卷')
dsexam('2016-2017（1）数据结构试卷（B）.pdf', '试卷',
       '2016-2017学年_第一学期_期末_数据结构_B卷_试卷.pdf',
       year='2016-2017', term='第一学期', period='期末', paper='B卷')
dsexam('2016-2017（2）数据结构_期中试卷.doc', '试卷',
       '2016-2017学年_第二学期_期中_数据结构_试卷.doc',
       year='2016-2017', term='第二学期', period='期中', paper='试卷')
dsexam('2017-2018 第二学期数据结构试卷A.doc', '试卷',
       '2017-2018学年_第二学期_期末_数据结构_A卷_试卷.doc',
       year='2017-2018', term='第二学期', period='期末', paper='A卷')
dsexam('2017-2018第二学期数据结构试卷A参考答案.doc', '答案与解析',
       '2017-2018学年_第二学期_期末_数据结构_A卷_答案.doc',
       year='2017-2018', term='第二学期', period='期末', paper='A卷')
dsexam('2017-2018（2）数据结构期中试卷答案.pdf', '答案与解析',
       '2017-2018学年_第二学期_期中_数据结构_答案.pdf',
       year='2017-2018', term='第二学期', period='期中', paper='试卷',
       key_paper='A卷')
dsexam('2017-2018（2）数据结构期中试卷（A）.pdf', '试卷',
       '2017-2018学年_第二学期_期中_数据结构_A卷_试卷.pdf',
       year='2017-2018', term='第二学期', period='期中', paper='A卷')
dsexam('2018-2019(2)数据结构期中考试.pdf', '试卷',
       '2018-2019学年_第二学期_期中_数据结构_试卷.pdf',
       year='2018-2019', term='第二学期', period='期中', paper='试卷')
dsexam('2018-2019(2)数据结构期中考试试卷及参考答案.pdf', '试卷',
       '2018-2019学年_第二学期_期中_数据结构_试卷及答案.pdf',
       year='2018-2019', term='第二学期', period='期中', paper='试卷')
dsexam('2019-2020-1-B-数据结构试卷.pdf', '试卷',
       '2019-2020学年_第一学期_期末_数据结构_B卷_试卷.pdf',
       year='2019-2020', term='第一学期', period='期末', paper='B卷')
dsexam('2020-2021(2)数据结构期中考试卷.pdf', '试卷',
       '2020-2021学年_第二学期_期中_数据结构_试卷.pdf',
       year='2020-2021', term='第二学期', period='期中', paper='试卷')
dsexam('2020-2021(2)数据结构期中考试卷答案.pdf', '答案与解析',
       '2020-2021学年_第二学期_期中_数据结构_答案.pdf',
       year='2020-2021', term='第二学期', period='期中', paper='试卷')
dsexam('2020-2021-2-B-数据结构试卷.doc', '试卷',
       '2020-2021学年_第二学期_期末_数据结构_B卷_试卷.doc',
       year='2020-2021', term='第二学期', period='期末', paper='B卷')
dsexam('2020-2021数据结构期末A卷.pdf', '试卷',
       '2020-2021学年_第二学期_期末_数据结构_A卷_试卷.pdf',
       year='2020-2021', term='第二学期', period='期末', paper='A卷')
dsexam('2020-2021数据结构期末A卷答案.pdf', '答案与解析',
       '2020-2021学年_第二学期_期末_数据结构_A卷_答案.pdf',
       year='2020-2021', term='第二学期', period='期末', paper='A卷')
dsexam('2020年《数据结构》期末考试.pdf', '试卷',
       '2020学年_期末_数据结构_A卷_试卷.pdf',
       year='2020', period='期末', paper='A卷')
dsexam('2021-2022年期末B卷答案.pdf', '答案与解析',
       '2021-2022学年_第二学期_期末_数据结构_B卷_答案.pdf',
       year='2021-2022', term='第二学期', period='期末', paper='B卷')
dsexam('2021-2022数据结构期末B卷试卷.pdf', '试卷',
       '2021-2022学年_第二学期_期末_数据结构_B卷_试卷.pdf',
       year='2021-2022', term='第二学期', period='期末', paper='B卷')
dsexam('2021-2022第二学期数据结构期中考试卷.doc', '试卷',
       '2021-2022学年_第二学期_期中_数据结构_试卷.doc',
       year='2021-2022', term='第二学期', period='期中', paper='试卷')
dsexam('2021-2022第二学期数据结构期中考试（答案）.docx', '答案与解析',
       '2021-2022学年_第二学期_期中_数据结构_答案.docx',
       year='2021-2022', term='第二学期', period='期中', paper='试卷')
dsexam('2022-2023年数据结构期末考试A卷.pdf', '试卷',
       '2022-2023学年_第二学期_期末_数据结构_A卷_试卷.pdf',
       year='2022-2023', term='第二学期', period='期末', paper='A卷')
dsexam('2022-2023年数据结构期末考试A卷答案.pdf', '答案与解析',
       '2022-2023学年_第二学期_期末_数据结构_A卷_答案.pdf',
       year='2022-2023', term='第二学期', period='期末', paper='A卷')
dsexam('2022-2023数据结构期末B卷答案.pdf', '答案与解析',
       '2022-2023学年_第一学期_期末_数据结构_B卷_答案.pdf',
       year='2022-2023', term='第一学期', period='期末', paper='B卷')
dsexam('2022-2023数据结构试卷（B）.pdf', '试卷',
       '2022-2023学年_第一学期_期末_数据结构_B卷_试卷.pdf',
       year='2022-2023', term='第一学期', period='期末', paper='B卷')
dsexam('2022-2023（1）数据结构试卷（B）(1).pdf', '试卷',
       '2022-2023学年_第一学期_期末_数据结构_B卷_试卷.pdf',
       year='2022-2023', term='第一学期', period='期末', paper='B卷',
       duplicate_of='m_5e385124c9aa8bb5')
dsexam('2022-2023第2学期数据结构期中考试卷.doc', '试卷',
       '2022-2023学年_第二学期_期中_数据结构_试卷.doc',
       year='2022-2023', term='第二学期', period='期中', paper='试卷')
dsexam('2023-2024数据结构第二学期期末A卷试卷+答案.pdf', '试卷',
       '2023-2024学年_第二学期_期末_数据结构_A卷_试卷及答案.pdf',
       year='2023-2024', term='第二学期', period='期末', paper='A卷')
dsexam('2023-2024第2学期数据结构期中考试卷.pdf', '试卷',
       '2023-2024学年_第二学期_期中_数据结构_试卷.pdf',
       year='2023-2024', term='第二学期', period='期中', paper='试卷')
# Fin_* 系列（多数为同考试的中国命名文件的另一格式/副本，保留并以 dedupe_key 归组）
dsexam('Fin_05-06_A_Paper&Key.pdf', '试卷',
       '2005-2006学年_第一学期_期末_数据结构_A卷_试卷及答案.pdf',
       year='2005-2006', term='第一学期', period='期末', paper='A卷')
dsexam('Fin_07-08_A_Paper.pdf', '试卷',
       '2007-2008学年_第二学期_期末_数据结构_A卷_试卷.pdf',
       year='2007-2008', term='第二学期', period='期末', paper='A卷')
dsexam('Fin_10-11_B_Paper&Key.pdf', '试卷',
       '2010-2011学年_第二学期_期末_数据结构_B卷_试卷及答案.pdf',
       year='2010-2011', term='第二学期', period='期末', paper='B卷')
dsexam('Fin_10-11_Paper.pdf', '试卷',
       '2010-2011学年_期末_数据结构_试卷.pdf',
       year='2010-2011', period='期末', paper='试卷')
dsexam('Fin_11-12_A_Paper.pdf', '试卷',
       '2011-2012学年_第二学期_期末_数据结构_A卷_试卷.pdf',
       year='2011-2012', term='第二学期', period='期末', paper='A卷')
dsexam('Fin_12-13_A_Paper&Key.pdf', '试卷',
       '2012-2013学年_第二学期_期末_数据结构_A卷_试卷及答案.pdf',
       year='2012-2013', term='第二学期', period='期末', paper='A卷')
dsexam('Fin_12-13_Paper.pdf', '试卷',
       '2012-2013学年_期末_数据结构_试卷.pdf',
       year='2012-2013', period='期末', paper='试卷')
dsexam('Fin_13-14_A_Key.pdf', '答案与解析',
       '2013-2014学年_第一学期_期末_数据结构_A卷_答案.pdf',
       year='2013-2014', term='第一学期', period='期末', paper='A卷')
dsexam('Fin_13-14_A_Paper.pdf', '试卷',
       '2013-2014学年_第一学期_期末_数据结构_A卷_试卷.pdf',
       year='2013-2014', term='第一学期', period='期末', paper='A卷')
dsexam('Fin_13-14_B_Paper&Key.pdf', '试卷',
       '2013-2014学年_第一学期_期末_数据结构_B卷_试卷及答案.pdf',
       year='2013-2014', term='第一学期', period='期末', paper='B卷')
dsexam('Fin_14-15_A_Key.pdf', '答案与解析',
       '2014-2015学年_第一学期_期末_数据结构_A卷_答案.pdf',
       year='2014-2015', term='第一学期', period='期末', paper='A卷')
dsexam('Fin_14-15_A_Paper.pdf', '试卷',
       '2014-2015学年_第一学期_期末_数据结构_A卷_试卷.pdf',
       year='2014-2015', term='第一学期', period='期末', paper='A卷')
dsexam('Fin_17-18_A_Key.pdf', '答案与解析',
       '2017-2018学年_第二学期_期末_数据结构_A卷_答案.pdf',
       year='2017-2018', term='第二学期', period='期末', paper='A卷')
dsexam('Fin_17-18_A_Paper.pdf', '试卷',
       '2017-2018学年_第二学期_期末_数据结构_A卷_试卷.pdf',
       year='2017-2018', term='第二学期', period='期末', paper='A卷')
dsexam('Fin_18-19_A_Paper.pdf', '试卷',
       '2018-2019学年_第二学期_期末_数据结构_A卷_试卷.pdf',
       year='2018-2019', term='第二学期', period='期末', paper='A卷')
dsexam('Fin_19-20_A_Key.pdf', '答案与解析',
       '2019-2020学年_第二学期_期末_数据结构_A卷_答案.pdf',
       year='2019-2020', term='第二学期', period='期末', paper='A卷')
dsexam('Fin_19-20_A_Paper.pdf', '试卷',
       '2019-2020学年_第二学期_期末_数据结构_A卷_试卷.pdf',
       year='2019-2020', term='第二学期', period='期末', paper='A卷')
dsexam('Fin_20-21_A_Paper.pdf', '试卷',
       '2020-2021学年_第二学期_期末_数据结构_A卷_试卷.pdf',
       year='2020-2021', term='第二学期', period='期末', paper='A卷',
       duplicate_of='m_7ac2b38c17701937')
dsexam('Fin_20-21_B_Key.pdf', '答案与解析',
       '2020-2021学年_第二学期_期末_数据结构_B卷_答案.pdf',
       year='2020-2021', term='第二学期', period='期末', paper='B卷')
dsexam('Fin_20-21_B_Paper.pdf', '试卷',
       '2020-2021学年_第二学期_期末_数据结构_B卷_试卷.pdf',
       year='2020-2021', term='第二学期', period='期末', paper='B卷')
add(C, 'README.md', '其他', '课程说明_人工智能学院.md')
add(C, 'README__2.md', '其他', '课程说明_石溪学院.md')
add(C, 'README__3.md', '其他', '课程说明_计算机学院.md')
dsexam('《数据结构》试题.pdf', '试卷',
       '2024-2025学年_第一学期_期末_数据结构_A卷_试卷.pdf',
       year='2024-2025', term='第一学期', period='期末', paper='A卷')
dsexam('参考答案.pdf', '答案与解析',
       '2024-2025学年_第一学期_期末_数据结构_A卷_答案.pdf',
       year='2024-2025', term='第一学期', period='期末', paper='A卷')
SUB_DS_OTHER = '其他学院参考试卷'
dsexam('其他学院参考试卷/2013-2014（2）数据结构试卷（A）.doc', '试卷',
       '2013-2014学年_第二学期_期末_数据结构_A卷_试卷及答案.doc',
       year='2013-2014', term='第二学期', period='期末', paper='A卷', subdir=SUB_DS_OTHER)
dsexam('其他学院参考试卷/2018-2019第二学期《数据结构》（A卷）(1).pdf', '试卷',
       '2018-2019学年_第二学期_期末_数据结构_A卷_试卷.pdf',
       year='2018-2019', term='第二学期', period='期末', paper='A卷其他学院',
       subdir=SUB_DS_OTHER)
dsexam('其他学院参考试卷/2019-2020-2-A-数据结构试卷(1).doc', '试卷',
       '2019-2020学年_第二学期_期末_数据结构_A卷_试卷.doc',
       year='2019-2020', term='第二学期', period='期末', paper='A卷', subdir=SUB_DS_OTHER)
dsexam('其他学院参考试卷/2020-2021数据结构期中考试卷.pdf', '试卷',
       '2020-2021学年_第二学期_期中_数据结构_试卷.pdf',
       year='2020-2021', term='第二学期', period='期中', paper='试卷',
       subdir=SUB_DS_OTHER, duplicate_of='m_1e91333d37237b1e')
add(C, '历年算法题汇总.docx', '习题与答案', '数据结构_历年算法题汇总.docx')
add(C, '数据结构考试内容总结（2020版）.pdf', '笔记与复习', '数据结构_考试内容总结_2020版.pdf')
dsexam('数据结构试题(含答案)详解.doc', '试卷', '数据结构_试题含答案详解.doc',
       period='其他', paper='试题详解')
SUB_DS_BEN = '本学院试卷'
dsexam('本学院试卷/2021-2022-2期中试卷.doc', '试卷',
       '2021-2022学年_第二学期_期中_数据结构_A卷_试卷.doc',
       year='2021-2022', term='第二学期', period='期中', paper='A卷', subdir=SUB_DS_BEN)
dsexam('本学院试卷/2022-2023-2期中试卷.doc', '试卷',
       '2022-2023学年_第二学期_期中_数据结构与算法_试卷.doc',
       year='2022-2023', term='第二学期', period='期中', paper='试卷',
       subdir=SUB_DS_BEN, key_course='数据结构与算法')
dsexam('本学院试卷/2023-2024-2-A-数据结构试卷(1).doc', '试卷',
       '2023-2024学年_第二学期_期末_数据结构_A卷_试卷及答案.doc',
       year='2023-2024', term='第二学期', period='期末', paper='A卷', subdir=SUB_DS_BEN)
dsexam('本学院试卷/2023-2024-2期中试卷-参考答案及评分标准.doc', '答案与解析',
       '2023-2024学年_第二学期_期中_数据结构与算法_答案.doc',
       year='2023-2024', term='第二学期', period='期中', paper='试卷',
       subdir=SUB_DS_BEN, key_course='数据结构与算法')
dsexam('本学院试卷/2023-2024-2期中试卷.doc', '试卷',
       '2023-2024学年_第二学期_期中_数据结构与算法_试卷.doc',
       year='2023-2024', term='第二学期', period='期中', paper='试卷',
       subdir=SUB_DS_BEN, key_course='数据结构与算法')
dsexam('本学院试卷/21-22数据结构期末.pdf', '试卷',
       '2021-2022学年_第二学期_期末_数据结构_A卷_试卷.pdf',
       year='2021-2022', term='第二学期', period='期末', paper='A卷', subdir=SUB_DS_BEN)
add(C, '笔记/WA2114001王晗宇数据结构笔记(2024.3.21解密).pdf', '笔记与复习',
    '数据结构_课程笔记.pdf')
add(C, '笔记/WA2114001王晗宇数据结构笔记说明.txt', '笔记与复习',
    '数据结构_课程笔记说明.txt')
dsexam('答案2.pdf', '答案与解析', '数据结构_答案2.pdf', period='其他', paper='答案2')
add(C, '通用资料/Android App.pdf', '作业与实验', 'Android_App_附加作业说明.pdf')
add(C, '通用资料/CSE214-CourseInfo-SBIAHU.pdf', '其他', 'CSE214_CourseInfo.pdf')

# 数据结构：unitN 课件（根目录为主，AMS归档为副本）
_mds = {(m['course'], m['relpath']): m for m in _all_ms}
for m in _all_ms:
    if m['course'] != '数据结构':
        continue
    rel = m['relpath']
    if re.fullmatch(r'通用资料/unit\d+\.pdf', rel):
        n = re.search(r'unit(\d+)', rel).group(1)
        add(C, rel, '课件', os.path.basename(rel), dedupe_key=f'数据结构|课件|unit{n}')
    elif re.fullmatch(r'通用资料/AMS归档/课件/unit\d+\.pdf', rel):
        n = re.search(r'unit(\d+)', rel).group(1)
        add(C, rel, '课件', os.path.basename(rel), subdir='AMS归档/课件',
            dedupe_key=f'数据结构|课件|unit{n}')

# 数据结构：SBI 作业（主页目录为主，AMS归档为副本）
for m in _all_ms:
    if m['course'] != '数据结构':
        continue
    rel = m['relpath']
    if not (rel.startswith('作业/Homework/') or rel.startswith('通用资料/AMS归档/作业/')):
        continue
    base = os.path.basename(rel)
    mm = re.match(r'hw(\d+)(key)?-Anhui\.(htm|html)$', base)
    if not mm:
        raise SystemExit('BAD HW %s' % rel)
    n, iskey, ext = int(mm.group(1)), bool(mm.group(2)), '.' + mm.group(3)
    name = f'Homework{n}_' + ('答案' if iskey else '习题') + ext
    dk = f'数据结构|Homework{n}|' + ('答案' if iskey else '习题')
    if rel.startswith('作业/Homework/'):
        add(C, rel, '习题与答案', name, subdir='Homework', dedupe_key=dk)
    else:
        add(C, rel, '习题与答案', name, subdir='AMS归档/作业', dedupe_key=dk)

# 数据结构：Practice/recitations 与 AMS归档/复习材料
_rec_primary = {}
for m in _all_ms:
    if m['course'] != '数据结构':
        continue
    rel = m['relpath']
    if rel.startswith('Practice/recitations/'):
        base = os.path.basename(rel)
        mm = re.match(r'recitation(\d+)(Student)?\.docx$', base)
        if not mm:
            raise SystemExit('BAD REC %s' % rel)
        n, st = int(mm.group(1)), bool(mm.group(2))
        dk = f'数据结构|recitation{n}|' + ('Student' if st else 'TA')
        add(C, rel, '习题与答案', base, subdir='Practice/recitations', dedupe_key=dk)
        _rec_primary[(n, st)] = m['id']

    elif rel.startswith('通用资料/AMS归档/复习材料/'):
        subp = rel[len('通用资料/AMS归档/复习材料/'):]
        base = os.path.basename(rel)
        SUB_AMS = 'AMS归档/复习材料'
        if subp.startswith('Practice Exams/'):
            if base == 'MID-Questions.docx':
                add(C, rel, '习题与答案', base, subdir=SUB_AMS + '/Practice Exams')
            elif base == 'Questions.txt':
                add(C, rel, '习题与答案', base, subdir=SUB_AMS + '/Practice Exams')
            elif base in ('网页版mid2.docx', '网页版mid2.md'):
                add(C, rel, '习题与答案', base, subdir=SUB_AMS + '/Practice Exams',
                    dedupe_key='数据结构|网页版mid2')
            else:
                raise SystemExit('BAD PE %s' % rel)
        elif base in ('Recitation 3 Stacks (Spring 2023 TA Version).docx',
                      'Recitation 3 Stacks (Spring 2023 TA Version).md'):
            ext = os.path.splitext(base)[1]
            add(C, rel, '习题与答案', 'Recitation3_Stacks_TA版' + ext,
                subdir=SUB_AMS, dedupe_key='数据结构|Recitation3_Stacks|TA')
        elif base == 'R4 queue.md':
            add(C, rel, '习题与答案', 'R4_queue.md', subdir=SUB_AMS)
        elif base == '简历.docx':
            add(C, rel, '文书与模板', '个人简历.docx')
        else:
            mm = re.match(r'recitation(\d+)(Student)?(?:\s*\(\d+\))?\.(docx|pdf)$', base)
            if not mm:
                raise SystemExit('BAD AMS %s' % rel)
            n, st, ext = int(mm.group(1)), bool(mm.group(2)), '.' + mm.group(3)
            name = f'recitation{n}' + ('Student' if st else '') + ext
            dk = f'数据结构|recitation{n}|' + ('Student' if st else 'TA')
            add(C, rel, '习题与答案', name, subdir=SUB_AMS, dedupe_key=dk)

# 数据结构：Practice/Practice Exams（CSE214 英文模拟卷）
SUB_PE = 'Practice/Practice Exams'
_pe_map = {
    'Study Sheet.docx': ('笔记与复习', 'Study_Sheet.docx', '', ''),
    'final.doc': ('试卷', 'Final_试卷.doc', '模拟', '数据结构|模拟|Final'),
    'finalans.doc': ('答案与解析', 'Final_答案.doc', '模拟', '数据结构|模拟|Final'),
    'midterm1.doc': ('试卷', 'Midterm1_试卷.doc', '模拟', '数据结构|模拟|Midterm1'),
    'midterm1ans.doc': ('答案与解析', 'Midterm1_答案.doc', '模拟', '数据结构|模拟|Midterm1'),
    'midterm1practice.htm': ('试卷', 'Midterm1_Practice_试卷.htm', '模拟', '数据结构|模拟|Midterm1Practice'),
    'midterm1practiceans.htm': ('答案与解析', 'Midterm1_Practice_答案.htm', '模拟', '数据结构|模拟|Midterm1Practice'),
    'midterm2.doc': ('试卷', 'Midterm2_试卷.doc', '模拟', '数据结构|模拟|Midterm2'),
    'midterm2ans.doc': ('答案与解析', 'Midterm2_答案.doc', '模拟', '数据结构|模拟|Midterm2'),
    'midterm2practice.htm': ('试卷', 'Midterm2_Practice_试卷.htm', '模拟', '数据结构|模拟|Midterm2Practice'),
    'midterm2practiceans.htm': ('答案与解析', 'Midterm2_Practice_答案.htm', '模拟', '数据结构|模拟|Midterm2Practice'),
}
for m in _all_ms:
    if m['course'] == '数据结构' and m['relpath'].startswith('Practice/Practice Exams/'):
        base = os.path.basename(m['relpath'])
        typ, nm, period, dk = _pe_map[base]
        add(C, m['relpath'], typ, nm, period=period, subdir=SUB_PE, dedupe_key=dk)

# 数据结构：实验代码与实验报告
_DS_REP = {1: '顺序表', 2: '单链表', 3: '栈应用括号匹配',
           4: '二叉树的遍历及相关应用', 5: 'Huffman编码的设计与应用',
           6: '图的深度优先搜索', 7: '图的最小生成树', 8: '最短路径',
           9: '线性表查找', 10: '哈希查找', 11: '快速排序'}
for m in _all_ms:
    if m['course'] != '数据结构' or not m['relpath'].startswith('数据结构实验代码/'):
        continue
    rel = m['relpath']
    base = os.path.basename(rel)
    if rel == '数据结构实验代码/README.md':
        add(C, rel, '代码与项目', 'README.md', subdir='数据结构实验代码')
    elif m['ext'] == '.doc':
        mm = re.search(r'实验(\d+)', base)
        if not mm:
            raise SystemExit('BAD LAB DOC %s' % rel)
        n = int(mm.group(1))
        add(C, rel, '作业与实验', f'实验{n}_{_DS_REP[n]}_实验报告.doc',
            subdir='数据结构实验代码')
    else:
        add(C, rel, '代码与项目', base, subdir=os.path.dirname(rel))


# 数据结构：2005/2007 两份中文命名试卷（Fin_* 同考试的另一格式）
dsexam('安徽大学2005_-2006学年第1学期《数据结构》期末考试试卷(A卷).doc', '试卷',
       '2005-2006学年_第一学期_期末_数据结构_A卷_试卷.doc',
       year='2005-2006', term='第一学期', period='期末', paper='A卷')
dsexam('安徽大学2007_—2008_学年第2学期《数据结构》考试试卷(A卷).doc', '试卷',
       '2007-2008学年_第二学期_期末_数据结构_A卷_试卷.doc',
       year='2007-2008', term='第二学期', period='期末', paper='A卷')

# 数据结构：PPT电子书版（思维导图）
for m in _all_ms:
    if m['course'] == '数据结构' and m['relpath'].startswith('PPT电子书版/'):
        stem = os.path.splitext(os.path.basename(m['relpath']))[0].strip()
        stem = re.sub(r'\s+', '_', stem)
        add(C, m['relpath'], '笔记与复习', stem + '_思维导图.emmx')


def main():
    d = json.load(open(INP, encoding='utf-8'))
    ms = d['materials']
    out = {}
    used = set()
    for m in ms:
        key = (m['course'], m['relpath'])
        if key not in OV:
            raise SystemExit('UNMAPPED: %s | %s | %s' % (m['id'], m['course'], m['relpath']))
        out[m['id']] = dict(OV[key])
        used.add(key)
    unused = set(OV) - used
    if unused:
        raise SystemExit('UNUSED OV: %r' % list(unused)[:10])

    notes = (
        '跨学院共享课程按 subdir/types 细分；代码/实验目录保留原相对目录（subdir），不拆散 include 与工程结构。'
        '试卷年份/学期优先按正文与文件名核对，能明确为期末者归期末；未标注期次的普通试卷归「其他」或按期末推断。'
        '复变函数与复变函数与数理方程视为两门不同课程，未做 course_map 合并。'
        '数据结构：Fin_* 系列多为中文命名同一考试的另一格式（doc→pdf）副本，保留并同 dedupe_key；'
        'Fin_20-21_A_Paper 与 2020-2021数据结构期末A卷 同内容（正文逐句比对），后者保留，前者标 duplicate_of；'
        '2022-2023 B 卷/答案、2020-2021(2)期中卷分别标 duplicate_of 主条目；'
        'AMS归档 下的作业/recitation/unit 与主目录同名文件经正文比对均有差异（作业学期 AUTUM→SPRI、部分 recitation 答案/表格行不同、unit 多/少若干页），'
        '按「不同版本保留两条」全部保留，仅用 dedupe_key 归组，不标 duplicate_of；'
        'SBI Practice/Practice Exams 与作业保留原目录 subdir；'
        '其他学院参考试卷中 2018-2019 A(1).pdf 与 Fin_18-19_A_Paper 正文完全不同（同标 A 卷），均保留且 dedupe_key 区分；'
        'Fin_13-14_B_Paper&Key 与 其他学院参考试卷/2013-2014（2）数据结构试卷（A）.doc 正文逐句一致（90 句全同），'
        '但一处标 B 卷第一学期、一处标 A 卷第二学期，按不确定均保留，待人工复核。'
        '离散数学：根目录 2022-2023 期末 A 卷 docx、2019-2020 A 卷 pdf、2010-2011 A 卷 doc 分别与目录内副本/定稿重复，'
        '保留目录内版本并标 duplicate_of；2009-2011 年 doc 与 pdf 为同考试不同格式，均保留；'
        '通用资料/第01-18周 PDF 文本高度重复（Final/非最终/不同周），按原周次与版本保留，不做 duplicate_of；'
        '方世昌习题解答两份扫描版未验证内容是否同一扫描，均保留并同 dedupe_key；'
        '离散a卷1/2.pdf 为无文本扫描件，年份未知待复核。'
        '操作系统：1.doc/3.doc、2.doc/4.doc 按题干与答案核对配成试卷1/2；通用资料/资料/1(期末神秘文件).docx 与 '
        'Practice/excercise/1.docx 内容大体同源但后者加中文翻译，均保留；yexiaol.pptx 实为 pthread 代码示例课件。'
        '计算机网络：2026-2027 期中官方版（图片）与考生回忆版（文字）均保留；复习资料/final.doc/pdf 与 '
        '计网_202501131633_24424.pdf 为图片扫描件、无文本层，暂分别按期末试卷/复习资料归类，待人工复核；'
        '2025-2026 期中试卷保留 -v2 版本标记。'
        '复变函数：期末/2018期中、2020期中答案、2021期中 正文为大学物理（电场/高斯定理）内容，疑为来源仓库存放错位，'
        '文件名按实际内容标大学物理，仍留在复变函数课程下待复核；2019期中答案与 2019-2020 复变期中A卷可能配对但未逐题验证；'
        '23夏复变期末光电两份文本完全相同，保留含 5 张图的较大文件，较小无图版标 duplicate_of；'
        '许振朋讲义 CF3 两份文本/图片数略有差异，均保留并以版本2区分；'
        '2018-2019数理方法期末试卷（7页，含手写解答）与 18-19期末A（6页，纯试卷）为同考试不同内容，均保留；'
        '期末/一张试卷 6 张图片经逐张查看为两份试卷（4 页期末卷 ba7d/fa02/de9f/794a 与 2021-2022 二学期期中 2 页 QQ48/QQ43），已分别命名并归档到期中/期末。'
        '复变函数与数理方程：2024-2025-1 复变期中A卷.docx（正文题头为复变函数与积分变换）与 2024 集电回忆版 md 均为'
        '同校同期期中但内容/题头不同，均保留待复核。'
        '工程制图：自动化类 A 卷答案原文件名含教师姓名，命名时已去除。'
        '需人工复核：数据结构 Fin_13-14_B vs 其他学院 (2)A 卷型/学期冲突；计算机网络 final/计网_20250113 扫描内容；'
        '复变函数 2018/2020/2021 期中错放物理、2019期中答案配对；离散数学 离散a卷1/2 年份；'
        '数据结构 通用资料/AMS归档/复习材料/简历.docx 含个人姓名手机号邮箱等 PII。'
    )
    result = {
        'batch': d['batch'],
        'notes': notes,
        'course_map': {},
        'materials': out,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=1)

    by_type = collections.Counter(v['type'] for v in out.values())
    keys = collections.Counter(v['dedupe_key'] for v in out.values() if v['dedupe_key'])
    dups = [(mid, v['duplicate_of']) for mid, v in out.items() if v['duplicate_of']]
    print('items', len(out))
    print('types', dict(by_type))
    print('dedupe_key items', sum(keys.values()), 'groups', len(keys),
          'multi_groups', sum(1 for v in keys.values() if v > 1))
    print('duplicate_of', len(dups), dups)

    seen = {}
    collisions = []
    for m in ms:
        v = out[m['id']]
        if v['duplicate_of']:
            continue
        p = (m['course'], v['type'], v['volume'], v['period'], v['subdir'], v['name'].lower())
        if p in seen:
            collisions.append((p, seen[p], m['id'], m['relpath']))
        seen[p] = (m['id'], m['relpath'])
    print('collisions', len(collisions))
    for c in collisions[:40]:
        print('COLL', c)


if __name__ == '__main__':
    main()
