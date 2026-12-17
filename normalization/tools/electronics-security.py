# -*- coding: utf-8 -*-
"""Generate normalization/batches/electronics-security.json for batch electronics-security."""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INP = os.path.join(ROOT, 'normalization', 'batches_input', 'electronics-security.json')
OUT = os.path.join(ROOT, 'normalization', 'batches', 'electronics-security.json')

inp = json.load(open(INP, encoding='utf-8'))
mats = inp['materials']
by_id = {m['id']: m for m in mats}
out = {}


def ext_of(m):
    e = m['ext']
    return '' if e == '(none)' else e.lower()


def put(m, typ, name, volume='', period='', year='', subdir='', dk='', dup=''):
    mid = m['id']
    assert mid not in out, ('duplicate id', mid)
    e = ext_of(m)
    if e and not name.lower().endswith(e.lower()):
        name = name + e
    # basic sanity
    assert name and name.strip() == name
    for ch in '<>:"/\\|?*':
        assert ch not in name, (mid, name)
    assert not name.startswith('.') and not name.endswith('.')
    subdir = (subdir or '').strip('/')
    assert '..' not in subdir.split('/')
    out[mid] = {
        'type': typ, 'volume': volume, 'period': period, 'year': year,
        'subdir': subdir, 'name': name, 'dedupe_key': dk, 'duplicate_of': dup,
    }


def ename(year, term, period, course, paper, suffix, ext):
    parts = []
    if year:
        parts.append(f'{year}学年' if re.match(r'^\d{4}-\d{4}$', year) else f'{year}年')
    if term:
        parts.append(term)
    if period:
        parts.append(period)
    parts.append(course)
    if paper:
        parts.append(paper)
    parts.append(suffix)
    return '_'.join(parts) + ext


def edk(course, year, term, period, paper):
    return '|'.join([course, year, term, period, paper])


def course_items(cat, course):
    return [m for m in mats if m['category'] == cat and m['course'] == course]


def by_rel(arr):
    d = {m['relpath']: m for m in arr}
    assert len(d) == len(arr), 'relpath not unique'
    return d


def take(d, key):
    assert key in d, ('missing relpath', key)
    return d.pop(key)

# =====================================================================
# 学科基础/电路与模电数电
# =====================================================================
CAT1 = '学科基础/电路与模电数电'

# ---- 数字电子技术 (70) ----
arr = course_items(CAT1, '数字电子技术')
d = by_rel(arr)
c = '数字电子技术'

def shudian_demo(m, typ, year, term, period, paper, suffix, dkpaper=None):
    put(m, typ, ename(year, term, period, c, paper, suffix, ext_of(m)),
        period=period, year=year, dk=edk(c, year, term, period, dkpaper if dkpaper is not None else (paper or '试卷')))

# 2020-2021 第二学期 期末 A/B
shudian_demo(take(d, '2020-2021-2-数电期末考试（A卷）答案及评分标准-.pdf'), '答案与解析', '2020-2021', '第二学期', '期末', 'A卷', '答案')
shudian_demo(take(d, '2020-2021-2-数电期末考试（B卷）答案及评分标准-.pdf'), '答案与解析', '2020-2021', '第二学期', '期末', 'B卷', '答案')
shudian_demo(take(d, '2020-2021.2《数字电路与逻辑设计》期末试卷（A卷）.pdf'), '试卷', '2020-2021', '第二学期', '期末', 'A卷', '试卷')
shudian_demo(take(d, '2020-2021.2《数字电路与逻辑设计》期末试卷（B卷）.pdf'), '试卷', '2020-2021', '第二学期', '期末', 'B卷', '试卷')
# reviews
m = take(d, '20200716数电复习二.doc')
put(m, '笔记与复习', f'{c}_复习二_20200716.doc')
m = take(d, '20200716数电复习二.pdf')
put(m, '笔记与复习', f'{c}_复习二_20200716.pdf')
m = take(d, '数电复习二.pdf')
put(m, '笔记与复习', f'{c}_复习二.pdf')
# 2020级 == 2021-2022 第一学期 期末 A/B
shudian_demo(take(d, '2020级《数字电路与逻辑设计》期末考试A卷.pdf'), '试卷', '2021-2022', '第一学期', '期末', 'A卷', '试卷')
shudian_demo(take(d, '2020级《数字电路与逻辑设计》期末考试A卷答案及评分标准.pdf'), '答案与解析', '2021-2022', '第一学期', '期末', 'A卷', '答案')
shudian_demo(take(d, '2020级《数字电路与逻辑设计》期末考试B卷.pdf'), '试卷', '2021-2022', '第一学期', '期末', 'B卷', '试卷')
shudian_demo(take(d, '2020级《数字电路与逻辑设计》期末考试B卷答案及评分标准(2).pdf'), '答案与解析', '2021-2022', '第一学期', '期末', 'B卷', '答案')
shudian_demo(take(d, '2021-2022-1-《数字电路与逻辑设计》期中试题及其答案.pdf'), '试卷', '2021-2022', '第一学期', '期中', '', '试卷及答案')
shudian_demo(take(d, '2022-2021数电期中试卷及答案.pdf'), '试卷', '2021-2022', '第二学期', '期中', '', '试卷及答案')
shudian_demo(take(d, '【数电·期中】2021-2无答案.pdf'), '试卷', '2021-2022', '第二学期', '期中', '', '试卷')
shudian_demo(take(d, '数电期中考试卷（2022.04）.pdf'), '试卷', '2021-2022', '第二学期', '期中', '', '试卷_版本2')
shudian_demo(take(d, '2022-2023-1-2021级《数字电路与逻辑设计》期中考试评分标准.pdf'), '答案与解析', '2022-2023', '第一学期', '期中', '', '答案')
shudian_demo(take(d, '2022-2023-1-2021级《数字电路与逻辑设计》期中考试试卷.pdf'), '试卷', '2022-2023', '第一学期', '期中', '', '试卷')
m = take(d, '2022-2023第一学期数字电路与逻辑设计期末考试-考情总览.pdf')
put(m, '其他', f'2022-2023学年_第一学期_期末_{c}_考情总览.pdf', period='', year='2022-2023')
shudian_demo(take(d, '2023-2024-1-2022级电子-《数字电路与逻辑设计》期中考试试卷.pdf'), '试卷', '2023-2024', '第一学期', '期中', '', '试卷')
shudian_demo(take(d, '2023-2024-1-2022级电子-《数字电路与逻辑设计》期中考试试卷评分标准.pdf'), '答案与解析', '2023-2024', '第一学期', '期中', '', '答案')
shudian_demo(take(d, '2024-2025-1-《数字电路与逻辑设计》期中评分标准.pdf'), '答案与解析', '2024-2025', '第一学期', '期中', '', '答案')
shudian_demo(take(d, '2024-2025-1-《数字电路与逻辑设计》期中试卷.pdf'), '试卷', '2024-2025', '第一学期', '期中', '', '试卷')
m = take(d, '2025数电期末试卷（回忆版）.md')
put(m, '试卷', f'2025年_期末_{c}_试卷_回忆版.md', period='期末', year='2025',
    dk=edk(c, '2025', '', '期末', '试卷'))
m = take(d, 'README.md')
put(m, '其他', 'README.md')
m = take(d, '从二进制到现代计算机.pdf')
put(m, '其他', '从二进制到现代计算机.pdf')
shudian_demo(take(d, '历年试卷/数字电子技术09-10A卷.pdf'), '试卷', '2009-2010', '', '期末', 'A卷', '试卷')
shudian_demo(take(d, '历年试卷/数字电子技术11-12B卷.doc'), '试卷', '2011-2012', '', '期末', 'B卷', '试卷')
m = take(d, '往年期中试题.docx')
put(m, '试卷', f'{c}_往年期中试题.docx', period='期中', dk=edk(c, '', '', '期中', '往年期中试题'))
m = take(d, '数字电路 各章要点总结和习题解答.pptx')
put(m, '课件', f'{c}_各章要点总结和习题解答_课件.pptx')
m = take(d, '数字电路.pdf')
put(m, '笔记与复习', f'{c}_手写笔记.pdf')
m = take(d, '数字电路与逻辑设计学习指导及习题详解.pdf')
put(m, '教材', '数字电路与逻辑设计学习指导及习题详解.pdf')
m = take(d, '数字电路与逻辑设计课后习题解答.pdf')
put(m, '习题与答案', '数字电路与逻辑设计_课后习题解答.pdf')
m = take(d, '数电复习笔记.pdf')
put(m, '笔记与复习', f'{c}_复习笔记.pdf')
m = take(d, '数电期中复习题.pdf')
put(m, '习题与答案', f'{c}_期中复习题.pdf')
m = take(d, '数电期末复习ppt.pdf')
put(m, '笔记与复习', f'{c}_期末复习.pdf', year='')
# 2010-2011 .. 2014-2015
shudian_demo(take(d, '期末-10-11《脉冲与数字电路》期末试题.doc'), '试卷', '2010-2011', '', '期末', 'A卷', '试卷')
shudian_demo(take(d, '期末-11-12第二学期数字电路A卷试卷.doc'), '试卷', '2011-2012', '第二学期', '期末', 'A卷', '试卷')
shudian_demo(take(d, '期末-12-13数字电路期末A卷试卷.pdf'), '试卷', '2012-2013', '', '期末', 'A卷', '试卷')
shudian_demo(take(d, '期末-12-13第二学期数字电路A卷试卷.doc'), '试卷', '2012-2013', '第二学期', '期末', 'A卷', '试卷')
shudian_demo(take(d, '期末-13-14第二学期数字电路A卷试卷.doc'), '试卷', '2013-2014', '第二学期', '期末', 'A卷', '试卷')
shudian_demo(take(d, '期末-14-15物联网第二学期数字电路A卷试卷.doc'), '试卷', '2014-2015', '第二学期', '期末', 'A卷', '试卷_物联网', dkpaper='A卷_物联网')
shudian_demo(take(d, '期末-14-15第二学期数字电路A卷试卷.doc'), '试卷', '2014-2015', '第二学期', '期末', 'A卷', '试卷')
m = take(d, '期末-数字电路复习一.pdf')
put(m, '笔记与复习', f'{c}_复习一.pdf')
m = take(d, '期末-数字电路复习三试卷.pdf')
put(m, '试卷', f'{c}_期末复习三_试卷.pdf', period='模拟', dk=edk(c, '', '', '模拟', '复习三'))
m = take(d, '期末-数字电路复习三试卷（带答案）.pdf')
put(m, '试卷', f'{c}_期末复习三_试卷及答案.pdf', period='模拟', dk=edk(c, '', '', '模拟', '复习三'))
m = take(d, '期末-数字电路复习二.doc')
put(m, '笔记与复习', f'{c}_期末复习二.doc')
m = take(d, '期末-数字电路复习二试卷（带答案）.doc')
put(m, '试卷', f'{c}_期末复习二_试卷及答案.doc', period='模拟', dk=edk(c, '', '', '模拟', '复习二'))
m = take(d, '期末-数字电路复习四试卷(带答案).pdf')
put(m, '试卷', f'{c}_期末复习四_试卷及答案.pdf', period='模拟', dk=edk(c, '', '', '模拟', '复习四'))
m = take(d, '期末-数字电路复习四试卷.pdf')
put(m, '试卷', f'{c}_期末复习四_试卷.pdf', period='模拟', dk=edk(c, '', '', '模拟', '复习四'))
# 2022-2023 第一学期 期末 A/B
for fname, typ, paper, suffix in [
    ('期末/2022-2023-1-2021级《数字电路与逻辑设计》期末考试A卷.pdf', '试卷', 'A卷', '试卷'),
    ('期末/2022-2023-1-2021级《数字电路与逻辑设计》期末考试A卷答案及评分标准.pdf', '答案与解析', 'A卷', '答案'),
    ('期末/2022-2023-1-2021级《数字电路与逻辑设计》期末考试B卷.pdf', '试卷', 'B卷', '试卷'),
    ('期末/2022-2023-1-2021级《数字电路与逻辑设计》期末考试B卷答案及评分标准.pdf', '答案与解析', 'B卷', '答案'),
    ('期末/2023-2024-1-《数字电路与逻辑设计》期末考试试卷A卷 (1).pdf', '试卷', 'A卷', '试卷'),
    ('期末/2023-2024-1-《数字电路与逻辑设计》期末考试试卷A卷评分标准.pdf', '答案与解析', 'A卷', '答案'),
    ('期末/2023-2024-1-《数字电路与逻辑设计》期末考试试卷B卷.pdf', '试卷', 'B卷', '试卷'),
    ('期末/2023-2024-1-《数字电路与逻辑设计》期末考试试卷B卷评分标准.pdf', '答案与解析', 'B卷', '答案'),
]:
    yr = '2022-2023' if '2022-2023' in fname else '2023-2024'
    shudian_demo(take(d, fname), typ, yr, '第一学期', '期末', paper, suffix)
for i in (1, 2):
    m = take(d, f'期末复习{i}.jpg')
    put(m, '笔记与复习', f'{c}_期末复习{i}.jpg')
# 王红课件
ppt_map = {
    '0.绪论_数字电子技术概况.pdf': '第00章_绪论_数字电子技术概况_课件.pdf',
    '1.第一章_信息和编码.pdf': '第01章_信息和编码_课件.pdf',
    '2.第二章_逻辑代数基础.pdf': '第02章_逻辑代数基础_课件.pdf',
    '3.第三章_门电路.pdf': '第03章_门电路_课件.pdf',
    '4.第四章_组合逻辑电路.pdf': '第04章_组合逻辑电路_课件.pdf',
    '5.第五章_触发器.pdf': '第05章_触发器_课件.pdf',
    '6.第六章_时序逻辑电路.pdf': '第06章_时序逻辑电路_课件.pdf',
    '7.第七章_半导体存储器.pdf': '第07章_半导体存储器_课件.pdf',
    '8.第八章_可编程逻辑器件.pdf': '第08章_可编程逻辑器件_课件.pdf',
    '10.第十章_脉冲波形的产生和整形.pdf': '第10章_脉冲波形的产生和整形_课件.pdf',
    '11.第十一章_数-模和模-数转换.pdf': '第11章_数-模和模-数转换_课件.pdf',
}
for fn, nn in ppt_map.items():
    m = take(d, '课件与参考书/数字电子技术基础清华大学王红课件/' + fn)
    put(m, '课件', nn, subdir='清华大学王红课件')
assert not d, d.keys()

# ---- 数字逻辑 (40) ----
arr = course_items(CAT1, '数字逻辑')
d = by_rel(arr)
c = '数字逻辑'

def sl_demo(m, typ, year, term, period, suffix, paper='', dkpaper=None):
    put(m, typ, ename(year, term, period, c, paper, suffix, ext_of(m)),
        period=period, year=year, dk=edk(c, year, term, period, dkpaper if dkpaper is not None else (paper or '试卷')))

for yr in ['2018-2019', '2019-2020', '2020-2021', '2021-2022', '2022-2023']:
    paper = 'A卷' if yr == '2022-2023' else ''
    if yr == '2022-2023':
        # handled explicitly below because of multiple versions
        continue
    sl_demo(take(d, f'{yr}年数字逻辑期末试卷.pdf'), '试卷', yr, '', '期末', '试卷') if f'{yr}年数字逻辑期末试卷.pdf' in d else None
    sl_demo(take(d, f'{yr}年数字逻辑期末试卷答案.pdf'), '答案与解析', yr, '', '期末', '答案') if f'{yr}年数字逻辑期末试卷答案.pdf' in d else None
# above conditional is clumsy; handle all explicitly
# (reset not needed; the 4 years exist for 2018-2021; 2021-2022 also)
assert '2018-2019年数字逻辑期末试卷.pdf' not in d
sl_demo(take(d, '2020-2021数字逻辑期中试卷.pdf'), '试卷', '2020-2021', '', '期中', '试卷')
sl_demo(take(d, '2021-2022 数字逻辑期中考试答案.pdf'), '答案与解析', '2021-2022', '', '期中', '答案')
sl_demo(take(d, '2021-2022 数字逻辑期中试卷.pdf'), '试卷', '2021-2022', '', '期中', '试卷')
sl_demo(take(d, '2022-2023 数字逻辑期中试卷.pdf'), '试卷', '2022-2023', '', '期中', '试卷')
m = take(d, '2022-2023-1《数字逻辑》复习大纲.pdf')
put(m, '笔记与复习', f'2022-2023学年_第一学期_{c}_复习大纲.pdf', year='2022-2023')
sl_demo(take(d, '2022-2023年数字逻辑期末试卷.pdf'), '试卷', '2022-2023', '第一学期', '期末', '试卷', 'A卷')
sl_demo(take(d, '2022-2023-1《数字逻辑》期末试卷-A-修正版.pdf'), '试卷', '2022-2023', '第一学期', '期末', '试卷_修正版', 'A卷')
sl_demo(take(d, '2022-2023年数字逻辑期末试卷答案.pdf'), '答案与解析', '2022-2023', '第一学期', '期末', '答案', 'A卷')
sl_demo(take(d, '2022-2023-1《数字逻辑》期末试卷-A-参考答案及评分标准.pdf'), '答案与解析', '2022-2023', '第一学期', '期末', '答案_评分标准', 'A卷')
m = take(d, '2022复习与习题.pptx')
put(m, '课件', f'{c}_2022复习与习题_课件.pptx')
m = take(d, '2023-2024-1《数字逻辑》复习大纲.pdf')
put(m, '笔记与复习', f'2023-2024学年_第一学期_{c}_复习大纲.pdf', year='2023-2024')
sl_demo(take(d, '2023-2024-1《数字逻辑》期末试卷-A-答案及评分标准.pdf'), '答案与解析', '2023-2024', '第一学期', '期末', '答案', 'A卷')
sl_demo(take(d, '2025-2026数字逻辑期中试卷.pdf'), '试卷', '2025-2026', '', '期中', '试卷')
m = take(d, 'Practice/期末练习.pdf')
put(m, '习题与答案', f'{c}_期末练习.pdf')
m = take(d, 'README.md')
put(m, '其他', 'README.md')
m = take(d, '《数字逻辑》期末试卷-样卷.pdf')
put(m, '试卷', f'{c}_期末样卷_试卷.pdf', period='期末', dk=edk(c, '', '', '期末', '样卷'))
m = take(d, '作业/数逻实验/实验3 数据选择器及应用.pdf')
put(m, '课件', '实验三_数据选择器及应用_课件.pdf')
m = take(d, '作业/数逻实验/组合逻辑电路设计.docx')
put(m, '作业与实验', f'{c}_组合逻辑电路设计.docx')
m = take(d, '同步时序逻辑电路.pptx')
put(m, '课件', f'{c}_同步时序逻辑电路_课件.pptx')
m = take(d, '同步时序逻辑电路的分析.pptx')
put(m, '课件', f'{c}_同步时序逻辑电路的分析_课件.pptx')
m = take(d, '实验一  74LS00应用.pptx')
put(m, '课件', '实验一_74LS00应用_课件.pptx')
m = take(d, '实验三  数据选择器及应用.pdf')
put(m, '课件', '实验三_数据选择器及应用_课件_2022秋.pdf')
m = take(d, '实验二  编码器和译码器及应用.pptx')
put(m, '课件', '实验二_编码器和译码器及应用_课件.pptx')
m = take(d, '实验五  同步计数器.pdf')
put(m, '课件', '实验五_同步计数器_课件.pdf')
m = take(d, '实验六  集成移位寄存器应用.pdf')
put(m, '课件', '实验六_集成移位寄存器应用_课件.pdf')
m = take(d, '实验四  触发器及应用.pdf')
put(m, '课件', '实验四_触发器及应用_课件.pdf')
m = take(d, '数字逻辑1.docx')
put(m, '习题与答案', f'{c}_习题与解答.docx')
m = take(d, '数字逻辑期末考试题.doc')
put(m, '试卷', f'{c}_期末考试题.doc', period='期末', dk=edk(c, '', '', '期末', '试卷'))
m = take(d, '组合逻辑电路例题.doc')
put(m, '习题与答案', f'{c}_组合逻辑电路例题.doc')
m = take(d, '组合逻辑电路分析与设计习题解答.pptx')
put(m, '课件', f'{c}_组合逻辑电路分析与设计习题解答_课件.pptx')
m = take(d, '组合逻辑电路的设计-题目.pptx')
put(m, '课件', f'{c}_组合逻辑电路的设计_题目_课件.pptx')
m = take(d, '通用资料/数字逻辑中英文单词对照.pdf')
put(m, '笔记与复习', f'{c}_中英文单词对照.pdf')
assert not d, d.keys()

# ---- 模拟电子技术 (4) ----
arr = course_items(CAT1, '模拟电子技术')
d = by_rel(arr)
c = '模拟电子技术'
m = take(d, '2023-2024集成电路学院电子线路期末试卷个人回忆版.pdf')
put(m, '试卷', f'2023-2024学年_期末_{c}_试卷_回忆版.pdf', period='期末', year='2023-2024', dk=edk(c, '2023-2024', '', '期末', '试卷'))
m = take(d, '历年试卷/模拟电子技术19-20期中.pdf')
put(m, '试卷', ename('2019-2020', '', '期中', c, '', '试卷', '.pdf'), period='期中', year='2019-2020', dk=edk(c, '2019-2020', '', '期中', '试卷'))
m = take(d, '历年试卷/模拟电子技术19-20期中答案.pdf')
put(m, '答案与解析', ename('2019-2020', '', '期中', c, '', '答案', '.pdf'), period='期中', year='2019-2020', dk=edk(c, '2019-2020', '', '期中', '试卷'))
m = take(d, '集成电路学院-电子线路2025-2026年期末试卷_0_1768803390325.pdf')
put(m, '试卷', ename('2025-2026', '', '期末', c, '', '试卷', '.pdf'), period='期末', year='2025-2026', dk=edk(c, '2025-2026', '', '期末', '试卷'))
assert not d, d.keys()

# ---- 电路 (44) ----
arr = course_items(CAT1, '电路')
d = by_rel(arr)
c = '电路'

def dl_demo(m, typ, year, term, period, paper, suffix, dkpaper=None):
    put(m, typ, ename(year, term, period, c, paper, suffix, ext_of(m)),
        period=period, year=year, dk=edk(c, year, term, period, dkpaper if dkpaper is not None else (paper or '试卷')))

m = take(d, '2012-2013电路分析基础(1).pdf')
put(m, '试卷', ename('2012-2013', '', '期末', c, '', '试卷', '.pdf'), period='期末', year='2012-2013', dk=edk(c, '2012-2013', '', '期末', '试卷'))
m = take(d, '《电路》作业题目和答案.docx')
put(m, '习题与答案', f'{c}_作业题目和答案.docx')
dl_demo(take(d, '【电路·期中】2021-2无答案..pdf'), '试卷', '2021-2022', '第二学期', '期中', '', '试卷')
dl_demo(take(d, '期中/期中-20-21第二学期电路分析期中答案.pdf'), '答案与解析', '2020-2021', '第二学期', '期中', '', '答案')
dl_demo(take(d, '期中/期中-20-21第二学期电路分析期中试卷.pdf'), '试卷', '2020-2021', '第二学期', '期中', '', '试卷')
m = take(d, '期中/期中-试题.pdf')
put(m, '试卷', f'{c}_期中试卷.pdf', period='期中', dk=edk(c, '', '', '期中', '试卷'))
dl_demo(take(d, '期末/2021-2022-2-电路试卷a-期末考试.pdf'), '试卷', '2021-2022', '第二学期', '期末', 'A卷', '试卷')
m = take(d, '电路分析基础期末试卷/【电路·期末】2022-2A..pdf')
put(m, '试卷', ename('2021-2022', '第二学期', '期末', c, 'A卷', '试卷_版本2', '.pdf'), period='期末', year='2021-2022', dk=edk(c, '2021-2022', '第二学期', '期末', 'A卷'))
m = take(d, '电路分析基础期末试卷/【电路·期末】2022-2B..pdf')
put(m, '试卷', ename('2021-2022', '第二学期', '期末', c, 'B卷', '试卷', '.pdf'), period='期末', year='2021-2022', dk=edk(c, '2021-2022', '第二学期', '期末', 'B卷'))
m = take(d, '电路分析基础期末试卷/参考答案.pdf')
put(m, '答案与解析', f'{c}_期末参考答案.pdf', period='期末')
# explicit exam list
for rel, typ, yr, term, paper, suffix in [
    ('期末/期末-09-10第一学期B卷试卷.pdf', '试卷', '2009-2010', '第一学期', 'B卷', '试卷'),
    ('期末/期末-10-11第二学期B卷试卷.pdf', '试卷', '2010-2011', '第二学期', 'B卷', '试卷'),
    ('期末/期末-12-13第一学期A卷试卷.pdf', '试卷', '2012-2013', '第一学期', 'A卷', '试卷'),
    ('期末/期末-13-14第二学期A卷答案.doc', '答案与解析', '2013-2014', '第二学期', 'A卷', '答案'),
    ('期末/期末-13-14第二学期A卷试卷.doc', '试卷', '2013-2014', '第二学期', 'A卷', '试卷'),
    ('期末/期末-13-14第二学期B卷答案.doc', '答案与解析', '2013-2014', '第二学期', 'B卷', '答案'),
    ('期末/期末-13-14第二学期B卷试卷.doc', '试卷', '2013-2014', '第二学期', 'B卷', '试卷'),
    ('期末/期末-14-15第一学期A卷答案.pdf', '答案与解析', '2014-2015', '第一学期', 'A卷', '答案'),
    ('期末/期末-14-15第一学期A卷试卷.pdf', '试卷', '2014-2015', '第一学期', 'A卷', '试卷'),
    ('期末/期末-15-16第一学期A卷试卷.pdf', '试卷', '2015-2016', '第一学期', 'A卷', '试卷'),
    ('期末/期末-16-17第二学期A卷试卷.pdf', '试卷', '2016-2017', '第二学期', 'A卷', '试卷'),
    ('期末/期末-18-19第一学期A卷答案.doc', '答案与解析', '2018-2019', '第一学期', 'A卷', '答案'),
    ('期末/期末-18-19第一学期A卷试卷.pdf', '试卷', '2018-2019', '第一学期', 'A卷', '试卷'),
]:
    dl_demo(take(d, rel), typ, yr, term, '期末', paper, suffix)
# 电路实验abcefh卷 jpg (19 files)
set_name = {
    'a': 'A', 'b': 'B', 'c': 'C', 'e': 'E', 'f': 'F', 'h': 'H',
}
lab_imgs = [k for k in d if k.startswith('电路实验abcefh卷/')]
for rel in sorted(lab_imgs):
    m = take(d, rel)
    parts = rel.split('/')
    s = parts[1]
    fn = parts[2]
    tag = {'a': 'A', 'b': 'B', 'c': 'C', 'e': 'E', 'f': 'F', 'h': 'H'}[s]
    fn = fn.lstrip('-')
    fn = re.sub(r'\.+([A-Za-z0-9]+)$', r'.\1', fn)
    put(m, '试卷', fn, period='其他', subdir=f'电路实验试卷/{tag}卷',
        dk=edk(c, '电路实验', '', '其他', f'{tag}卷'))
m = take(d, '电路实验复习.docx')
put(m, '笔记与复习', '电路实验复习.docx')
m = take(d, '电路知识总结.pdf')
put(m, '笔记与复习', f'{c}_知识总结.pdf')
assert not d, d.keys()

# ---- 电路与模拟电子技术 (34) ----
arr = course_items(CAT1, '电路与模拟电子技术')
d = by_rel(arr)
c = '电路与模拟电子技术'
m = take(d, 'README.md')
put(m, '其他', 'README.md')
m = take(d, '其他学院参考试卷/2015 线性电子线路A卷.pdf')
put(m, '试卷', ename('2014-2015', '', '期末', '线性电子线路', 'A卷', '试卷', '.pdf'),
    period='期末', year='2014-2015', subdir='其他学院参考试卷', dk=edk('线性电子线路', '2014-2015', '', '期末', 'A卷'))
m = take(d, '其他学院参考试卷/模拟电子技术基础模拟综合试卷十套(附答案).pdf')
put(m, '试卷', '模拟电子技术基础_模拟综合试卷十套_试卷及答案.pdf', period='模拟', subdir='其他学院参考试卷',
    dk=edk('模拟电子技术基础', '', '', '模拟', '综合试卷十套'))
for idx in ('1', '2'):
    m = take(d, f'其他学院参考试卷/试卷-16-17电子线路模拟试卷{idx}（IOT）.doc')
    put(m, '试卷', ename('2016-2017', '', '模拟', '电子线路', f'模拟试卷{idx}_IOT', '试卷', '.doc'),
        period='模拟', year='2016-2017', subdir='其他学院参考试卷',
        dk=edk('电子线路', '2016-2017', '', '模拟', f'模拟试卷{idx}_IOT'))
    m = take(d, f'其他学院参考试卷/试卷-16-17电子线路模拟试卷{idx}（IOT）答案.doc')
    put(m, '答案与解析', ename('2016-2017', '', '模拟', '电子线路', f'模拟试卷{idx}_IOT', '答案', '.doc'),
        period='模拟', year='2016-2017', subdir='其他学院参考试卷',
        dk=edk('电子线路', '2016-2017', '', '模拟', f'模拟试卷{idx}_IOT'))
m = take(d, '其他学院参考试卷/试卷-电子线路.docx')
put(m, '试卷', '电子线路_试卷.docx', period='其他', subdir='其他学院参考试卷',
    dk=edk('电子线路', '', '', '其他', '试卷'))
# 本学院实验PPT
ben_ppt = {
    '实验一ppt.pptx': '实验一_课件.pptx',
    '实验二——基尔霍夫定理和叠加定理.pptx': '实验二_基尔霍夫定理和叠加定理_课件.pptx',
    '实验三——戴维南定理验证.pptx': '实验三_戴维南定理验证_课件.pptx',
    '实验四-典型电信号的观察与测试.pptx': '实验四_典型电信号的观察与测试_课件.pptx',
    '实验五-一阶RC电路的零输入响应与零状态响应.pptx': '实验五_一阶RC电路的零输入响应与零状态响应_课件.pptx',
    '实验六-RLC元件阻抗特性的测试.pptx': '实验六_RLC元件阻抗特性的测试_课件.pptx',
    '实验七-RC电路频率特性的研究.ppt': '实验七_RC电路频率特性的研究_课件.ppt',
    '实验八-RLC串联谐振电路特性的测试.pptx': '实验八_RLC串联谐振电路特性的测试_课件.pptx',
}
for fn, nn in ben_ppt.items():
    m = take(d, '本学院实验PPT/' + fn)
    put(m, '课件', nn, subdir='本学院实验PPT')
# 电路·模拟电子技术实验 ppt
net_ppt = {
    '电路与电子技术实验课1-2.pptx': '实验1-2_电路与电子技术实验_课件.pptx',
    '电路与电子技术实验课3(单独章节初版).pptx': '实验3_电路与电子技术实验_课件.pptx',
    '电路与电子技术实验课4(单独章节).pptx': '实验4_电路与电子技术实验_课件.pptx',
    '电路与电子技术实验课5更新.pptx': '实验5_电路与电子技术实验_课件.pptx',
    '电路与电子技术实验6.pptx': '实验6_电路与电子技术实验_课件.pptx',
}
for fn, nn in net_ppt.items():
    m = take(d, '电路·模拟电子技术实验/' + fn)
    put(m, '课件', nn, subdir='电路模拟电子技术实验')
# 作业答案
for rel, chap in [
    ('第一至第三章习题解答.pdf', '第一至第三章'),
    ('第四章习题解答.pdf', '第四章'),
    ('第七章习题解答.pdf', '第七章'),
    ('第八章习题解答.pdf', '第八章'),
    ('第十、十一章习题解答.pdf', '第十、十一章'),
]:
    m = take(d, '电路与模拟电子技术/电路与模电作业答案/' + rel)
    put(m, '习题与答案', f'{chap}_习题解答.pdf', subdir='电路与模电作业答案')
# exams
def dianlu_mo(m, typ, yr, term, paper, suffix, version=''):
    nm = ename(yr, term, '期末', c, paper, suffix + version, ext_of(m))
    put(m, typ, nm, period='期末', year=yr, dk=edk(c, yr, term, '期末', paper))

m = take(d, '电路与模拟电子技术/电路与电子技术2019-2020（2）A试卷.pdf')
dianlu_mo(m, '试卷', '2019-2020', '第二学期', 'A卷', '试卷')
m = take(d, '电路与模拟电子技术/电路与电子技术2019-2020（2）A试卷 (2).pdf')
dianlu_mo(m, '试卷', '2019-2020', '第二学期', 'A卷', '试卷', '_版本2')
m = take(d, '电路与模拟电子技术/电路与电子技术2021-2022（2）B试卷.pdf')
dianlu_mo(m, '试卷', '2021-2022', '第二学期', 'B卷', '试卷')
m = take(d, '电路与模拟电子技术/电路与电子技术2021-2022（2）B试卷 (1).pdf')
dianlu_mo(m, '试卷', '2021-2022', '第二学期', 'B卷', '试卷', '_版本2')
m = take(d, '电路与模拟电子技术/电路与电子技术2021-2022（2）B试卷（答案）.doc')
dianlu_mo(m, '答案与解析', '2021-2022', '第二学期', 'B卷', '答案')
m = take(d, '电路与模拟电子技术/电路与电子技术2021-2022（2）B试卷（答案）.pdf')
dianlu_mo(m, '答案与解析', '2021-2022', '第二学期', 'B卷', '答案')
m = take(d, '电路与模拟电子技术/电路与电子技术2024-2025（1）B试卷-V3.pdf')
dianlu_mo(m, '试卷', '2024-2025', '第一学期', 'B卷', '试卷_V3')
m = take(d, '电路与模拟电子技术/电路与电子技术2024-2025（1）B试卷（答案）V2.doc')
dianlu_mo(m, '答案与解析', '2024-2025', '第一学期', 'B卷', '答案_V2')
assert not d, d.keys()

# ---- 电路模电大物实验 (17) ----
arr = course_items(CAT1, '电路模电大物实验')
d = by_rel(arr)
c = '电路模电大物实验'
m = take(d, '大学物理下/大物实验下.pdf')
put(m, '教材', '大学物理实验_下册.pdf', volume='下册')
m = take(d, '大学物理下/大物实验考题.jpg')
put(m, '试卷', '大学物理实验_考题.jpg', volume='下册', period='其他',
    dk=edk('大学物理实验', '', '', '其他', '考题'))
m = take(d, '大学物理下/实验21 声速的测量.pdf')
put(m, '作业与实验', '实验21_声速的测量.pdf', volume='下册')
m = take(d, '大学物理下/实验31 迈克耳孙干涉仪的调整与使用.pdf')
put(m, '作业与实验', '实验31_迈克耳孙干涉仪的调整与使用.pdf', volume='下册')
m = take(d, '大学物理下/弗兰克赫兹实验/Franck_Hertz_experiment.m')
put(m, '代码与项目', 'Franck_Hertz_experiment.m', volume='下册', subdir='弗兰克赫兹实验')
m = take(d, '大学物理下/弗兰克赫兹实验/弗兰克赫兹实验.docx')
put(m, '作业与实验', '弗兰克赫兹实验.docx', volume='下册', subdir='弗兰克赫兹实验')
m = take(d, '大学物理下/霍尔效应/Hall_effect_1.m')
put(m, '代码与项目', 'Hall_effect_1.m', volume='下册', subdir='霍尔效应')
m = take(d, '大学物理下/霍尔效应/Hall_effect_2.m')
put(m, '代码与项目', 'Hall_effect_2.m', volume='下册', subdir='霍尔效应')
m = take(d, '大学物理下/霍尔效应/霍尔效应实验表格.docx')
put(m, '作业与实验', '霍尔效应实验表格.docx', volume='下册', subdir='霍尔效应')
m = take(d, '大物实验报告上.pdf')
put(m, '作业与实验', '大学物理实验报告_上册.pdf', volume='上册')
# 电子线路实验测试 B/D
for yr, paper, ext_tag in [('2023-2024', 'B卷', '.md'), ('2024-2025', 'D卷', '.md')]:
    ym = 'B' if paper == 'B卷' else 'D'
    rel = f'安徽大学 {yr.replace("-", "—")} 学年第 1 学期集成电路学院《电子线路实验》测试（{ym}）'
    m = take(d, rel + '.md')
    put(m, '试卷', f'{yr}学年_第一学期_电子线路实验_测试_{paper}_试卷.md', volume='通用',
        period='其他', year=yr, dk=edk('电子线路实验', yr, '第一学期', '其他', paper))
    m = take(d, rel + '.pdf')
    put(m, '试卷', f'{yr}学年_第一学期_电子线路实验_测试_{paper}_试卷.pdf', volume='通用',
        period='其他', year=yr, dk=edk('电子线路实验', yr, '第一学期', '其他', paper))
m = take(d, '模电实验-差分放大电路.pdf')
put(m, '作业与实验', '模电实验_差分放大电路.pdf', volume='通用')
m = take(d, '电子线路考试图.png')
put(m, '其他', '电子线路考试图.png', volume='通用')
m = take(d, '电路实验-RC电路频率特性的研究.pdf')
put(m, '作业与实验', '电路实验_RC电路频率特性的研究.pdf', volume='通用')
assert not d, d.keys()

# =====================================================================
# 学院专业课/电子信息与集成电路
# =====================================================================
CAT2 = '学院专业课/电子信息与集成电路'

# ---- DSP (18) ----
arr = course_items(CAT2, 'DSP')
d = by_rel(arr)
c = 'DSP'
png_names = {
    '17-18/11C347CA14D02167D3E0B2328A62AE06.png': ('2017-2018学年_期末_DSP_A卷_试卷_含答案截图.png', 'A卷'),
    '17-18/87A95829D81BE1FF62D92968F6ABC686.png': ('2017-2018学年_期末_DSP_试卷2_含答案截图.png', '试卷2'),
    '17-18/E366611F8F98CFD008C3EA8BD0076602.png': ('2017-2018学年_期末_DSP_试卷3_含答案截图.png', '试卷3'),
}
for rel, (nn, pk) in png_names.items():
    m = take(d, rel)
    put(m, '试卷', nn, period='期末', year='2017-2018', dk=edk(c, '2017-2018', '', '期末', pk))
m = take(d, '19-20期末.pdf')
put(m, '试卷', ename('2019-2020', '', '期末', c, '', '试卷', '.pdf'), period='期末', year='2019-2020', dk=edk(c, '2019-2020', '', '期末', '试卷'))
for rel, typ, yr, paper, suffix in [
    ('2020年之前的/数字信号处理 2009-2010A卷+答案.doc', '试卷', '2009-2010', 'A卷', '试卷及答案'),
    ('2020年之前的/数字信号处理 2009-2010B卷+答案.doc', '试卷', '2009-2010', 'B卷', '试卷及答案'),
    ('2020年之前的/数字信号处理 2011-2012A卷.doc', '试卷', '2011-2012', 'A卷', '试卷'),
    ('2020年之前的/数字信号处理 2011-2012A卷答案.pdf', '答案与解析', '2011-2012', 'A卷', '答案'),
    ('2020年之前的/数字信号处理 2011-2012B卷.doc', '试卷', '2011-2012', 'B卷', '试卷'),
    ('2020年之前的/数字信号处理 2011-2012B卷答案.pdf', '答案与解析', '2011-2012', 'B卷', '答案'),
]:
    m = take(d, rel)
    put(m, typ, ename(yr, '', '期末', c, paper, suffix, ext_of(m)), period='期末', year=yr,
        dk=edk(c, yr, '', '期末', paper))
m = take(d, '23-24期末dsp.pdf')
put(m, '试卷', ename('2023-2024', '', '期末', c, '', '试卷', '.pdf'), period='期末', year='2023-2024', dk=edk(c, '2023-2024', '', '期末', '试卷'))
m = take(d, '23-24dsp期末答案.pdf')
put(m, '答案与解析', ename('2023-2024', '', '期末', c, '', '答案', '.pdf'), period='期末', year='2023-2024', dk=edk(c, '2023-2024', '', '期末', '试卷'))
m = take(d, '数字信号处理期末试题及答案.doc')
put(m, '试卷', f'{c}_期末试题及答案.doc', period='期末', dk=edk(c, '', '', '期末', '试题及答案'))
for i in range(1, 6):
    m = take(d, f'数字信号处理试卷（未知年份）/{i}.jpg')
    put(m, '试卷', f'第{i}页.jpg', period='期末', subdir='未知年份期末试卷_含答案',
        dk=edk(c, '', '', '期末', '未知年份'))
assert not d, d.keys()

# ---- DSP实验 (35) ----
arr = course_items(CAT2, 'DSP实验')
d = by_rel(arr)
c = 'DSP实验'
code_exts = {'.m', '.mlx', '.py'}
for rel in sorted(d.keys()):
    m = d[rel]
    parts = rel.split('/')
    sub = parts[0]
    fn = parts[1]
    if m['ext'].lower() in code_exts:
        put(m, '代码与项目', fn, subdir=sub)
    else:
        put(m, '作业与实验', fn, subdir=sub)
d.clear()

# ---- FPGA (11) ----
arr = course_items(CAT2, 'FPGA')
d = by_rel(arr)
c = 'FPGA'
m = take(d, '2017年EDA试卷最终版.doc')
put(m, '试卷', '2017年_EDA_试卷.doc', period='其他', year='2017', dk=edk(c, '2017', '', '其他', 'EDA试卷'))
m = take(d, 'FPGA.pdf')
put(m, '试卷', f'{c}_试卷_含手写答案.pdf', period='其他', dk=edk(c, '', '', '其他', '试卷'))
m = take(d, 'FPGA22-23期中.pdf')
put(m, '试卷', ename('2022-2023', '', '期中', c, '', '试卷', '.pdf'), period='期中', year='2022-2023', dk=edk(c, '2022-2023', '', '期中', '试卷'))
m = take(d, 'FPGA期中复习.pdf')
put(m, '笔记与复习', f'{c}_期中复习.pdf')
# latex修复版
for rel, typ, yr, paper, suffix in [
    ('latex修复版/FPGA2022-2023学年第2学期.pdf', '试卷', '2022-2023', 'A卷', '试卷_修复版'),
    ('latex修复版/答案FPGA2022-2023学年第2学期.pdf', '答案与解析', '2022-2023', 'A卷', '答案_修复版'),
    ('latex修复版/fpga 22-23期末.pdf', '试卷', '2022-2023', 'A卷', '试卷'),
    ('latex修复版/FPGA2024-2025学年第2学期.pdf', '试卷', '2024-2025', 'A卷', '试卷_修复版'),
    ('latex修复版/答案FPGA2024-2025学年第2学期.pdf', '答案与解析', '2024-2025', 'A卷', '答案_修复版'),
    ('latex修复版/fpga24-25期末.pdf', '试卷', '2024-2025', 'A卷', '试卷'),
    ('latex修复版/24-25fpga期末answer.pdf', '答案与解析', '2024-2025', 'A卷', '答案'),
]:
    m = take(d, rel)
    put(m, typ, ename(yr, '第二学期', '期末', c, paper, suffix, ext_of(m)), period='期末', year=yr,
        dk=edk(c, yr, '第二学期', '期末', paper))
assert not d, d.keys()

# ---- 专业英语 (11) ----
arr = course_items(CAT2, '专业英语')
d = by_rel(arr)
c = '专业英语'
for rel, typ, yr, term, period, paper, suffix in [
    ('2021-2022学年第2学期-专业英语期末考试-A卷-参考答案.doc', '答案与解析', '2021-2022', '第二学期', '期末', 'A卷', '答案'),
    ('2021-2022学年第2学期-专业英语期末考试-A卷.doc', '试卷', '2021-2022', '第二学期', '期末', 'A卷', '试卷'),
    ('2021-2022学年第2学期-专业英语期末考试-B卷-参考答案.doc', '答案与解析', '2021-2022', '第二学期', '期末', 'B卷', '答案'),
    ('2021-2022学年第2学期-专业英语期末考试-B卷.doc', '试卷', '2021-2022', '第二学期', '期末', 'B卷', '试卷'),
    ('2024专业英语期末试卷.pdf', '试卷', '2024', '', '期末', '', '试卷'),
    ('2026-2027学年第1学期-专业英语期中考试-参考答案.docx', '答案与解析', '2026-2027', '第一学期', '期中', '', '答案'),
    ('2026-2027学年第1学期-专业英语期中考试.pdf', '试卷', '2026-2027', '第一学期', '期中', '', '试卷'),
]:
    m = take(d, rel)
    put(m, typ, ename(yr, term, period, c, paper, suffix, ext_of(m)), period=period, year=yr,
        dk=edk(c, yr, term, period, paper or '试卷'))
m = take(d, '专业英语-词汇复习.pdf')
put(m, '笔记与复习', f'{c}_词汇复习.pdf')
m = take(d, '专业英语-词汇梳理.pdf')
put(m, '笔记与复习', f'{c}_词汇梳理.pdf')
m = take(d, '专业英语练习.doc')
put(m, '习题与答案', f'{c}_练习.doc')
m = take(d, '新手必备-电子工程师英语专业词汇.pdf')
put(m, '教材', '新手必备-电子工程师英语专业词汇.pdf')
assert not d, d.keys()

# ---- 信息论 (3) ----
arr = course_items(CAT2, '信息论')
d = by_rel(arr)
c = '信息论'
for rel, yr in [('16-17期末.pdf', '2016-2017'), ('22-23期末.pdf', '2022-2023')]:
    m = take(d, rel)
    put(m, '试卷', ename(yr, '', '期末', c, '', '试卷', '.pdf'), period='期末', year=yr, dk=edk(c, yr, '', '期末', '试卷'))
m = take(d, '《信息理论基础》复习2023.docx')
put(m, '笔记与复习', '信息理论基础_复习2023.docx', year='2023')
assert not d, d.keys()

# ---- 半导体制造工艺 (2) ----
arr = course_items(CAT2, '半导体制造工艺')
d = by_rel(arr)
c = '半导体制造工艺'
m = take(d, '半导体制造工艺-某年期中试卷（部分）.md')
put(m, '试卷', f'{c}_某年期中试卷及答案_部分.md', period='期中', dk=edk(c, '某年', '', '期中', '试卷'))
m = take(d, '安徽大学2022-2023学年第二学期《半导体器件工艺》期末考试试卷（A卷）.pdf')
put(m, '试卷', ename('2022-2023', '第二学期', '期末', c, 'A卷', '试卷', '.pdf'), period='期末', year='2022-2023',
    dk=edk(c, '2022-2023', '第二学期', '期末', 'A卷'))
assert not d, d.keys()

# ---- 半导体器件物理 (11) ----
arr = course_items(CAT2, '半导体器件物理')
d = by_rel(arr)
c = '半导体器件物理'
for rel, typ, yr, term, period, paper, suffix in [
    ('1_3_2024-2025-1《半导体器件物理》期末考试 (A) (1).docx', '试卷', '2024-2025', '第一学期', '期末', 'A卷', '试卷'),
    ('1_3_2024-2025-1《半导体器件物理》期末考试 (B) (1).docx', '试卷', '2024-2025', '第一学期', '期末', 'B卷', '试卷'),
    ('2023-2024-1 《半导体器件物理》期末考试.docx', '试卷', '2023-2024', '第一学期', '期末', '', '试卷'),
    ('2023-2024-1 《半导体器件物理》期末考试B卷.docx', '试卷', '2023-2024', '第一学期', '期末', 'B卷', '试卷'),
    ('2024-2025-1《半导体器件物理》期末考试答案A.docx', '答案与解析', '2024-2025', '第一学期', '期末', 'A卷', '答案'),
    ('2024-2025-1《半导体器件物理》期末考试答案B.docx', '答案与解析', '2024-2025', '第一学期', '期末', 'B卷', '答案'),
    ('2024-2025《半导体器件物理》期中考试.pdf', '试卷', '2024-2025', '', '期中', '', '试卷'),
    ('2024-2025《半导体器件物理》期中考试答案.pdf', '答案与解析', '2024-2025', '', '期中', '', '答案'),
]:
    m = take(d, rel)
    put(m, typ, ename(yr, term, period, c, paper, suffix, ext_of(m)), period=period, year=yr,
        dk=edk(c, yr, term, period, paper or '试卷'))
m = take(d, '21级半导体器件物理随堂测合集.pdf')
put(m, '习题与答案', f'{c}_21级随堂测合集.pdf')
m = take(d, '22级半导体器件物理期末考试试卷.pdf')
put(m, '试卷', f'{c}_22级期末考试试卷.pdf', period='期末', dk=edk(c, '22级', '', '期末', '试卷'))
m = take(d, '22级集电3班第一次随堂测试.jpg')
put(m, '试卷', f'{c}_22级集电3班第一次随堂测试.jpg', period='其他',
    dk=edk(c, '22级', '', '其他', '第一次随堂测试'))
assert not d, d.keys()

# ---- 半导体器件课设 (2) ----
arr = course_items(CAT2, '半导体器件课设')
d = by_rel(arr)
c = '半导体器件课设'
m = take(d, '2024-2025-1年课程设计答辩题目.pdf')
put(m, '作业与实验', f'2024-2025学年_第一学期_{c}_答辩题目.pdf', year='2024-2025')
m = take(d, 'README.md')
put(m, '其他', 'README.md')
assert not d, d.keys()

# ---- 半导体物理 (2) ----
arr = course_items(CAT2, '半导体物理')
d = by_rel(arr)
c = '半导体物理'
m = take(d, '2025半导体物理期末试卷（回忆版）.md')
put(m, '试卷', f'2025年_期末_{c}_试卷_回忆版.md', period='期末', year='2025', dk=edk(c, '2025', '', '期末', '试卷'))
m = take(d, '半导体物理学题库.pdf')
put(m, '习题与答案', '半导体物理学题库.pdf')
assert not d, d.keys()

# ---- 单片机原理 (3) ----
arr = course_items(CAT2, '单片机原理')
d = by_rel(arr)
c = '单片机原理'
m = take(d, '2025年单片机期末-个人回忆版.md')
put(m, '试卷', f'2025年_期末_{c}_试卷_回忆版.md', period='期末', year='2025', dk=edk(c, '2025', '', '期末', '试卷'))
for rel, suffix in [
    ('2026-2027第一学期单片机原理期中试卷-部分-原图.jpg', '试卷_部分_原图'),
    ('2026-2027第一学期单片机原理期中试卷（部分）.md', '试卷_部分'),
]:
    m = take(d, rel)
    put(m, '试卷', ename('2026-2027', '第一学期', '期中', c, '', suffix, ext_of(m)),
        period='期中', year='2026-2027', dk=edk(c, '2026-2027', '第一学期', '期中', '试卷'))
assert not d, d.keys()

# ---- 工程制图 (2) ----
arr = course_items(CAT2, '工程制图')
d = by_rel(arr)
c = '工程制图'
m = take(d, '工程制图试卷.rar')
put(m, '试卷', '工程制图试卷.rar', period='其他', dk='')
m = take(d, '说明.md')
put(m, '其他', '工程制图_试卷来源说明.md')
assert not d, d.keys()

# ---- 微波技术 (3) ----
arr = course_items(CAT2, '微波技术')
d = by_rel(arr)
c = '微波技术'
m = take(d, '2023年微波期中考试题.pdf')
put(m, '试卷', f'2023年_期中_{c}_试卷.pdf', period='期中', year='2023', dk=edk(c, '2023', '', '期中', '试卷'))
m = take(d, '微波习题答案.pdf')
put(m, '习题与答案', f'{c}_习题答案.pdf')
m = take(d, '微波技术试卷汇总.pdf')
put(m, '试卷', f'{c}_试卷汇总.pdf', period='其他', dk=edk(c, '', '', '其他', '试卷汇总'))
assert not d, d.keys()

# ---- 晶体学基础 (12) ----
arr = course_items(CAT2, '晶体学基础')
d = by_rel(arr)
c = '晶体学基础'
m = take(d, '2023-2024晶体学基础期末个人回忆版.pdf')
put(m, '试卷', ename('2023-2024', '', '期末', c, '', '试卷_回忆版', '.pdf'), period='期末', year='2023-2024',
    dk=edk(c, '2023-2024', '', '期末', '试卷'))
for suffix in ('.md', '.pdf'):
    m = take(d, f'2024《晶体学基础》考试期中试卷部分回忆版（微电子）{suffix}')
    put(m, '试卷', ename('2024', '', '期中', c, '', '试卷_部分回忆版', suffix), period='期中', year='2024',
        dk=edk(c, '2024', '', '期中', '试卷'))
m = take(d, 'W13 晶体结构.pdf')
put(m, '课件', f'第13周_晶体结构_课件.pdf')
m = take(d, '晶体学第三章.pdf')
put(m, '课件', f'{c}_第三章_课件.pdf')
m = take(d, '第一章 量子力学基础（上）.pdf')
put(m, '课件', '第01章_量子力学基础_上_课件.pdf')
m = take(d, '第二章 量子力学基础.pdf')
put(m, '课件', '第02章_量子力学基础_课件.pdf')
m = take(d, '第一章量子力学基础  课后作业习题-供参考.docx')
put(m, '习题与答案', '第01章_量子力学基础_课后作业习题.docx')
m = take(d, '第二章 量子力学基础下 课后作业习题.docx')
put(m, '习题与答案', '第02章_量子力学基础下_课后作业习题.docx')
m = take(d, '第三章作业及答案.docx')
put(m, '习题与答案', '第03章_作业及答案.docx')
m = take(d, '第四章 随堂测试+答案.docx')
put(m, '习题与答案', '第04章_随堂测试及答案.docx')
m = take(d, '量子力学期末复习.pdf')
put(m, '笔记与复习', '量子力学_期末复习.pdf')
assert not d, d.keys()

# ---- 硬件描述语言与FPGA应用 (6) ----
arr = course_items(CAT2, '硬件描述语言与FPGA应用')
d = by_rel(arr)
c = '硬件描述语言与FPGA应用'
for rel, typ, yr, term, paper, suffix in [
    ('2021-2022（2）硬件描述语言与FPGA应用（A卷）.pdf', '试卷', '2021-2022', '第二学期', 'A卷', '试卷'),
    ('2021-2022（2）硬件描述语言与FPGA应用（A卷）答案及评分标准.pdf', '答案与解析', '2021-2022', '第二学期', 'A卷', '答案'),
    ('2023-2024（1）硬件描述语言与FPGA应用期末卷（A卷）.pdf', '试卷', '2023-2024', '第一学期', 'A卷', '试卷'),
    ('2023-2024（1）硬件描述语言与FPGA应用期末卷（A卷）答案解析.pdf', '答案与解析', '2023-2024', '第一学期', 'A卷', '答案'),
    ('2023-2024（1）硬件描述语言与FPGA应用期末卷（B卷）.pdf', '试卷', '2023-2024', '第一学期', 'B卷', '试卷'),
    ('2023-2024（1）硬件描述语言与FPGA应用期末卷（B卷）答案解析 .pdf', '答案与解析', '2023-2024', '第一学期', 'B卷', '答案'),
]:
    m = take(d, rel)
    put(m, typ, ename(yr, term, '期末', c, paper, suffix, ext_of(m)), period='期末', year=yr,
        dk=edk(c, yr, term, '期末', paper))
assert not d, d.keys()

# ---- 集成电路学院资料 (2) ----
arr = course_items(CAT2, '集成电路学院资料')
d = by_rel(arr)
m = take(d, '佳课宝典.pdf')
put(m, '经验与攻略', '佳课宝典_选课指导.pdf')
m = take(d, '小猪想逃离内卷.pdf')
put(m, '经验与攻略', '小猪想逃离内卷.pdf')
assert not d, d.keys()

# ---- 电磁场与电磁波 (46) ----
arr = course_items(CAT2, '电磁场与电磁波')
d = by_rel(arr)
c = '电磁场与电磁波'
m = take(d, '2025电磁场期末试卷（回忆版）.md')
put(m, '试卷', f'2025年_期末_{c}_试卷_回忆版.md', period='期末', year='2025', dk=edk(c, '2025', '', '期末', '试卷'))
# PPT（王坤坤班）
ppt_map = {
    '2025/电子科技大学,电磁场与电磁波2.1-2.4.1.pdf': '第02章_2.1-2.4.1_课件.pdf',
    '2025/第一章 矢量分析.pdf': '第01章_矢量分析_课件.pdf',
    '2025/第一章+习题.pdf': '第01章_矢量分析_习题_课件.pdf',
    '2025/第三章 静态场及其边值问题的解2023.pdf': '第03章_静态场及其边值问题的解_2025_课件.pdf',
    '2025/第二章 电磁场的基本规律.pdf': '第02章_电磁场的基本规律_课件.pdf',
    '2025/第五章 均匀平面波在无界媒质中的传播2023.pdf': '第05章_均匀平面波在无界媒质中的传播_2025_课件.pdf',
    '2025/第四章 时变电磁场2023.pdf': '第04章_时变电磁场_2025_课件.pdf',
    '2026/电磁场与电磁波第四章.pdf': '第04章_电磁场与电磁波_2026_课件.pdf',
    '2026/第三章 静态场及其边值问题的解.pdf': '第03章_静态场及其边值问题的解_2026_课件.pdf',
    '2026/第五章 电磁波分析基础.pdf': '第05章_电磁波分析基础_2026_课件.pdf',
}
for fn, nn in ppt_map.items():
    m = take(d, 'PPT（王坤坤班）/' + fn)
    put(m, '课件', nn, subdir='PPT（王坤坤班）')
# 例题 (18)
for rel in sorted([k for k in d if k.startswith('例题/')]):
    m = take(d, rel)
    fn = rel.split('/')[-1].replace('  ', ' ').strip()
    fn = re.sub(r'(\d)-(\d) (\d)', r'\1-\2_\3', fn)
    fn = re.sub(r'(\d\.\d+) (\d)', r'\1_\2', fn)
    fn = fn.replace(' ', '_')
    put(m, '习题与答案', fn, subdir='例题')
m = take(d, '教材相关/电磁场与电磁波习题答案（第4版）(谢处方).pdf')
put(m, '习题与答案', f'{c}_习题答案_第4版_谢处方.pdf')
# 期中
for suffix in ('.doc', '.pdf'):
    m = take(d, f'期中/21-22电磁场期中{suffix}')
    put(m, '答案与解析', ename('2021-2022', '第二学期', '期中', c, '', '答案', suffix), period='期中', year='2021-2022',
        dk=edk(c, '2021-2022', '第二学期', '期中', '答案'))
m = take(d, '期中/21-23 电磁场期中.pdf')
put(m, '试卷', ename('2021-2022', '第二学期', '期中', c, '', '试卷', '.pdf'), period='期中', year='2021-2022',
    dk=edk(c, '2021-2022', '第二学期', '期中', '试卷'))
m = take(d, '期中/24-25电磁波 期中.pdf')
put(m, '试卷', ename('2024-2025', '第二学期', '期中', c, '', '试卷', '.pdf'), period='期中', year='2024-2025',
    dk=edk(c, '2024-2025', '第二学期', '期中', '试卷'))
m = take(d, '期中/24电磁场期中.pdf')
put(m, '试卷', ename('2024', '', '期中', c, '', '试卷', '.pdf'), period='期中', year='2024',
    dk=edk(c, '2024', '', '期中', '试卷'))
# 期末
m = take(d, '期末/17-18电磁场.pdf')
put(m, '试卷', ename('2017-2018', '', '期末', c, '', '试卷', '.pdf'), period='期末', year='2017-2018',
    dk=edk(c, '2017-2018', '', '期末', '试卷'))
m = take(d, '期末/19-20电磁场AB.docx')
put(m, '试卷', ename('2019-2020', '第一学期', '期末', c, 'AB卷', '试卷', '.docx'), period='期末', year='2019-2020',
    dk=edk(c, '2019-2020', '第一学期', '期末', 'AB卷'))
m = take(d, '期末/19-20第2学期.pdf')
put(m, '试卷', ename('2019-2020', '第二学期', '期末', c, 'A卷', '试卷', '.pdf'), period='期末', year='2019-2020',
    dk=edk(c, '2019-2020', '第二学期', '期末', 'A卷'))
m = take(d, '期末/2014-2015安徽大学电磁场与电磁波试卷.pdf')
put(m, '答案与解析', ename('2014-2015', '', '期末', c, '', '答案', '.pdf'), period='期末', year='2014-2015',
    dk=edk(c, '2014-2015', '', '期末', '试卷'))
m = take(d, '期末/安徽大学2018-2019学年第1学期《电磁场与电磁波》考试试卷(A卷).pdf')
put(m, '试卷', ename('2018-2019', '第一学期', '期末', c, 'A卷', '试卷', '.pdf'), period='期末', year='2018-2019',
    dk=edk(c, '2018-2019', '第一学期', '期末', 'A卷'))
m = take(d, '期末/安徽大学2018-2019学年第1学期《电磁场与电磁波》考试试卷及答案(B卷).pdf')
put(m, '试卷', ename('2018-2019', '第一学期', '期末', c, 'B卷', '试卷及答案', '.pdf'), period='期末', year='2018-2019',
    dk=edk(c, '2018-2019', '第一学期', '期末', 'B卷'))
m = take(d, '期末/安徽大学2019-2020年电磁场与电磁波第1学期期末试卷.pdf')
put(m, '试卷', ename('2019-2020', '第一学期', '期末', c, '', '试卷', '.pdf'), period='期末', year='2019-2020',
    dk=edk(c, '2019-2020', '第一学期', '期末', '试卷'))
m = take(d, '电磁场与电磁波大作业--调研报告.zip')
put(m, '作业与实验', f'{c}_大作业_调研报告.zip')
m = take(d, '试卷/期中/2022-2023第二学期期中考试-电磁场与电磁波-期中试卷1_202605082214_29174(1).pdf')
put(m, '试卷', ename('2022-2023', '第二学期', '期中', c, '', '试卷', '.pdf'), period='期中', year='2022-2023',
    dk=edk(c, '2022-2023', '第二学期', '期中', '试卷'))
m = take(d, '试卷/期中/2022-2023第二学期期中考试-电磁场与电磁波-期中试卷参考答案及评分标准(1)_202605082214_52827(1).pdf')
put(m, '答案与解析', ename('2022-2023', '第二学期', '期中', c, '', '答案', '.pdf'), period='期中', year='2022-2023',
    dk=edk(c, '2022-2023', '第二学期', '期中', '试卷'))
m = take(d, '试卷/期末/2021-2022-02电磁场理论A卷 (2).pdf')
put(m, '试卷', ename('2021-2022', '第二学期', '期末', c, 'A卷', '试卷', '.pdf'), period='期末', year='2021-2022',
    dk=edk(c, '2021-2022', '第二学期', '期末', 'A卷'))
assert not d, d.keys()

# ---- 通信电子线路 (14) ----
arr = course_items(CAT2, '通信电子线路')
d = by_rel(arr)
c = '通信电子线路'
m = take(d, 'Readme.md')
put(m, '其他', 'README.md')
m = take(d, '《通信电子线路2016-2017B》.pdf')
put(m, '试卷', ename('2016-2017', '', '期末', c, 'B卷', '试卷', '.pdf'), period='期末', year='2016-2017',
    dk=edk(c, '2016-2017', '', '期末', 'B卷'))
m = take(d, '安徽大学2023-2024学年第2学期《通信电子线路》期中考试.pdf')
put(m, '试卷', ename('2023-2024', '第二学期', '期中', c, '', '试卷', '.pdf'), period='期中', year='2023-2024',
    dk=edk(c, '2023-2024', '第二学期', '期中', '试卷'))
m = take(d, '本专业期末考试试题.pdf')
put(m, '试卷', ename('2023', '', '期末', c, '', '试卷', '.pdf'), period='期末', year='2023',
    dk=edk(c, '2023', '', '期末', '试卷'))
m = take(d, '课堂测试下.pdf')
put(m, '试卷', f'{c}_课堂测试下.pdf', period='其他', dk=edk(c, '', '', '其他', '课堂测试下'))
m = take(d, '课堂测试及答案.docx')
put(m, '试卷', f'{c}_课堂测试及答案.docx', period='其他', dk=edk(c, '', '', '其他', '课堂测试'))
m = take(d, '通信电子12-13A卷.doc')
put(m, '试卷', ename('2012-2013', '第一学期', '期末', c, 'A卷', '试卷', '.doc'), period='期末', year='2012-2013',
    dk=edk(c, '2012-2013', '第一学期', '期末', 'A卷'))
m = take(d, '通信电子考卷12-13B.doc')
put(m, '试卷', ename('2012-2013', '第一学期', '期末', c, 'B卷', '试卷', '.doc'), period='期末', year='2012-2013',
    dk=edk(c, '2012-2013', '第一学期', '期末', 'B卷'))
m = take(d, '通信电子线路期中模拟试卷.pdf')
put(m, '试卷', f'{c}_期中模拟试卷.pdf', period='模拟', dk=edk(c, '', '', '模拟', '期中模拟试卷'))
m = take(d, '通信电子线路期中试卷.pdf')
put(m, '试卷', ename('2021-2022', '第二学期', '期中', c, 'A卷', '试卷', '.pdf'), period='期中', year='2021-2022',
    dk=edk(c, '2021-2022', '第二学期', '期中', 'A卷'))
m = take(d, '通信电子线路期中试卷.jpg')
put(m, '试卷', ename('2021-2022', '第二学期', '期中', c, 'A卷', '试卷_含手写答案', '.jpg'), period='期中', year='2021-2022',
    dk=edk(c, '2021-2022', '第二学期', '期中', 'A卷'))
m = take(d, '通信电子线路题库-答案版.doc')
put(m, '习题与答案', f'{c}_复习题库_答案版.doc')
m = take(d, '通信电子线路.doc')
put(m, '习题与答案', f'{c}_复习题库.doc', dup='m_21ba619ca4713ed9')
m = take(d, '高频电子线路试题带答案.pdf')
put(m, '试卷', f'{c}_试题及答案.pdf', period='其他', dk=edk(c, '', '', '其他', '试题及答案'))
assert not d, d.keys()

# ---- 线性电子线路 (26) ----
arr = course_items(CAT2, '线性电子线路')
d = by_rel(arr)
c = '线性电子线路'
m = take(d, '201-2017电子线路模拟试卷1（IOT）(1)(1).doc')
put(m, '试卷', ename('2016-2017', '', '模拟', c, '模拟试卷1_IOT', '试卷', '.doc'), period='模拟', year='2016-2017',
    dk=edk(c, '2016-2017', '', '模拟', '模拟试卷1_IOT'))
# 2019-2020 A/B
for rel, typ, paper, suffix in [
    ('安徽大学2019-2020学年第1学期线性电子线路试卷ａ卷(1) 1.pdf', '试卷', 'A卷', '试卷'),
    ('期末/安徽大学2019-2020学年第1学期线性电子线路试卷ａ卷(1).pdf', '试卷', 'A卷', '试卷_版本2'),
    ('安徽大学2019-2020学年第1学期线性电子线路试卷ａ卷(1).doc', '试卷', 'A卷', '试卷'),
    ('安徽大学2019-2020学年第1学期线性电子线路试卷ａ卷答案(1).doc', '答案与解析', 'A卷', '答案'),
    ('2019-2020学年第1学期线性电子线路B卷-鲍文霞(1).doc', '试卷', 'B卷', '试卷'),
    ('2019-2020学年第1学期电子线路基础B卷答案(1).docx', '答案与解析', 'B卷', '答案'),
]:
    m = take(d, rel)
    put(m, typ, ename('2019-2020', '第一学期', '期末', c, paper, suffix, ext_of(m)), period='期末', year='2019-2020',
        dk=edk(c, '2019-2020', '第一学期', '期末', paper))
m = take(d, '期中/2022-2023期中.pdf')
put(m, '试卷', ename('2022-2023', '', '期中', c, '', '试卷', '.pdf'), period='期中', year='2022-2023',
    dk=edk(c, '2022-2023', '', '期中', '试卷'))
for idx, rel in [(1, '期末/16-17模拟.pdf'), (2, '期末/16-17模拟2.pdf')]:
    m = take(d, rel)
    put(m, '试卷', ename('2016-2017', '', '模拟', c, f'模拟试卷{idx}', '试卷', '.pdf'), period='模拟', year='2016-2017',
        dk=edk(c, '2016-2017', '', '模拟', f'模拟试卷{idx}'))
for rel, typ, yr, paper, suffix in [
    ('期末/2012-2013电子线路期末/12-13A答案 .doc', '答案与解析', '2012-2013', 'A卷', '答案'),
    ('期末/2012-2013电子线路期末/12-13B答案 .doc', '答案与解析', '2012-2013', 'B卷', '答案'),
    ('期末/2012-2013电子线路期末/12-13模电A.doc', '试卷', '2012-2013', 'A卷', '试卷'),
    ('期末/2012-2013电子线路期末/12-13模电B.doc', '试卷', '2012-2013', 'B卷', '试卷'),
]:
    m = take(d, rel)
    put(m, typ, ename(yr, '', '期末', c, paper, suffix, ext_of(m)), period='期末', year=yr,
        dk=edk(c, yr, '', '期末', paper))
m = take(d, '期末/2013-2014电子线路期末/2014模电（答案）.doc')
put(m, '答案与解析', ename('2013-2014', '', '期末', c, '', '答案', '.doc'), period='期末', year='2013-2014',
    dk=edk(c, '2013-2014', '', '期末', '试卷'))
m = take(d, '期末/复习题2.pdf')
put(m, '习题与答案', f'{c}_复习题2.pdf')
m = take(d, '期末/复习题2参考答案.pdf')
put(m, '习题与答案', f'{c}_复习题2参考答案.pdf')
m = take(d, '期末/模电各章复习题.pdf')
put(m, '习题与答案', f'{c}_模电各章复习题.pdf')
m = take(d, '《模拟电子技术基础》课程各章复习题.doc')
put(m, '习题与答案', '模拟电子技术基础_课程各章复习题.doc')
m = take(d, '《模拟电子技术基础》课程各章复习题 - 副本.doc')
put(m, '习题与答案', '模拟电子技术基础_课程各章复习题_副本.doc')
m = take(d, '《模拟电子技术基础》课程各章复习题.pdf')
put(m, '习题与答案', '模拟电子技术基础_课程各章复习题.pdf')
m = take(d, '复习导图-第1章-二极管.xmind')
put(m, '笔记与复习', f'{c}_复习导图_第1章_二极管.xmind')
m = take(d, '笔记/复习(课上).pdf')
put(m, '笔记与复习', f'{c}_复习_课上.pdf')
m = take(d, '笔记/电子线路.pdf')
put(m, '笔记与复习', f'{c}_电子线路笔记.pdf')
m = take(d, '笔记/电子线路第三章复习(曹宜策写).pdf')
put(m, '笔记与复习', f'{c}_第三章复习.pdf')
m = take(d, '线性电子线路.pdf')
put(m, '试卷', f'{c}_试卷_B卷.pdf', period='其他', dk=edk(c, '', '', '其他', 'B卷'))
assert not d, d.keys()

# ---- 电子线路实验 (24) ----
arr = course_items(CAT2, '电子线路实验')
d = by_rel(arr)
c = '电子线路实验'
m = take(d, 'README.md')
put(m, '其他', 'README.md')
m = take(d, 'hub.ipynb')
put(m, '代码与项目', 'hub.ipynb')
m = take(d, 'latex/logo/ahu1.bmp')
put(m, '代码与项目', 'ahu1.bmp', subdir='latex/logo')
m = take(d, 'latex/课程总结.pdf')
put(m, '作业与实验', '课程总结.pdf', subdir='latex')
m = take(d, 'latex/课程总结.synctex.gz')
put(m, '代码与项目', '课程总结.synctex.gz', subdir='latex')
m = take(d, 'latex/课程总结.tex')
put(m, '代码与项目', '课程总结.tex', subdir='latex')
m = take(d, 'matlab代码/cffdq.xlsx')
put(m, '代码与项目', 'cffdq.xlsx', subdir='matlab代码')
m = take(d, 'matlab代码/untitled2.mlx')
put(m, '代码与项目', 'untitled2.mlx', subdir='matlab代码')
m = take(d, '多级反馈放大器/多级反馈放大器.pdf')
put(m, '作业与实验', '多级反馈放大器.pdf', subdir='多级反馈放大器')
m = take(d, '多级反馈放大器/多级反馈放大器.xlsx')
put(m, '作业与实验', '多级反馈放大器.xlsx', subdir='多级反馈放大器')
m = take(d, '差分放大器/差分放大器.pdf')
put(m, '作业与实验', '差分放大器.pdf', subdir='差分放大器')
m = take(d, '差分放大器/差分放大器.xlsx')
put(m, '作业与实验', '差分放大器.xlsx', subdir='差分放大器')
m = take(d, '差分放大器/设计1.ms14')
put(m, '代码与项目', '设计1.ms14', subdir='差分放大器')
m = take(d, '差分放大器/设计1.ms14 (Security copy)')
put(m, '代码与项目', '设计1.ms14 (security copy)', subdir='差分放大器')
m = take(d, '晶体管单级放大器/实验数据.docx')
put(m, '作业与实验', '实验数据.docx', subdir='晶体管单级放大器')
m = take(d, '晶体管单级放大器/实验数据.xlsx')
put(m, '作业与实验', '实验数据.xlsx', subdir='晶体管单级放大器')
m = take(d, '晶体管单级放大器/模电.opju')
put(m, '代码与项目', '模电.opju', subdir='晶体管单级放大器')
m = take(d, '晶体管单级放大器/波特图.png')
put(m, '作业与实验', '波特图.png', subdir='晶体管单级放大器')
m = take(d, '晶体管单级放大器/波特图2.png')
put(m, '作业与实验', '波特图2.png', subdir='晶体管单级放大器')
m = take(d, '课程总结.md')
put(m, '作业与实验', '课程总结.md')
m = take(d, '集成运放构成的三角波方波发生器/23.docx')
put(m, '作业与实验', '实验报告.docx', subdir='集成运放构成的三角波方波发生器')
m = take(d, '集成运放构成的三角波方波发生器/工作簿1.xlsx')
put(m, '作业与实验', '工作簿1.xlsx', subdir='集成运放构成的三角波方波发生器')
m = take(d, '集成运放构成的三角波方波发生器/设计1.ms14')
put(m, '代码与项目', '设计1.ms14', subdir='集成运放构成的三角波方波发生器')
m = take(d, '集成运放构成的三角波方波发生器/设计1.ms14 (Security copy)')
put(m, '代码与项目', '设计1.ms14 (security copy)', subdir='集成运放构成的三角波方波发生器')
assert not d, d.keys()

# ---- 通信原理 (54) ----
arr = course_items(CAT2, '通信原理')
d = by_rel(arr)
c = '通信原理'
# 2006-2007 A (一1..一13) and B (一14..一26)
for folder, paper, nums, base in [
    ('通信原理2006-2007A卷+答案', 'A卷', list(range(1, 14)), 0),
    ('通信原理2006-2007B卷+答案', 'B卷', [14, 15, 16, 17, 19, 20, 21, 22, 23, 24, 25, 26], 0),
]:
    for n in nums:
        m = take(d, f'{folder}/一{n}.jpg')
        sub = f'2006-2007学年_{paper}_试卷及答案'
        put(m, '试卷', f'第{n:02d}页.jpg', period='期末', year='2006-2007', subdir=sub,
            dk=edk(c, '2006-2007', '第二学期', '期末', paper))
for folder, paper, nums in [
    ('通信原理2012-2013A卷+答案', 'A卷', [1, 2, 3, 4, 5, 6, 7, 8, 9, 11]),
    ('通信原理2012-2013B卷+答案', 'B卷', [12, 14, 15, 16, 17, 18, 19, 20, 21, 22]),
]:
    for n in nums:
        m = take(d, f'{folder}/二{n}.jpg')
        sub = f'2012-2013学年_{paper}_试卷及答案'
        put(m, '试卷', f'第{n:02d}页.jpg', period='期末', year='2012-2013', subdir=sub,
            dk=edk(c, '2012-2013', '第二学期', '期末', paper))
# 2016-2017 A / 2017-2018 B (source headers show these years)
m = take(d, '通信原理2017A卷+答案/安徽大学2017年通信原理期末试卷A.pdf')
put(m, '试卷', ename('2016-2017', '', '期末', c, 'A卷', '试卷', '.pdf'), period='期末', year='2016-2017',
    dk=edk(c, '2016-2017', '', '期末', 'A卷'))
m = take(d, '通信原理2017A卷+答案/安徽大学2017年通信原理期末试卷A答案.pdf')
put(m, '答案与解析', ename('2016-2017', '', '期末', c, 'A卷', '答案', '.pdf'), period='期末', year='2016-2017',
    dk=edk(c, '2016-2017', '', '期末', 'A卷'))
m = take(d, '通信原理2018B卷+答案/2018安徽大学通信原理试卷B.pdf')
put(m, '试卷', ename('2017-2018', '', '期末', c, 'B卷', '试卷', '.pdf'), period='期末', year='2017-2018',
    dk=edk(c, '2017-2018', '', '期末', 'B卷'))
m = take(d, '通信原理2018B卷+答案/2018通信原理试卷答案b.pdf')
put(m, '答案与解析', ename('2017-2018', '', '期末', c, 'B卷', '答案', '.pdf'), period='期末', year='2017-2018',
    dk=edk(c, '2017-2018', '', '期末', 'B卷'))
m = take(d, '1选择题(1).pdf')
put(m, '习题与答案', f'{c}_选择题.pdf')
m = take(d, '2填空题(1).pdf')
put(m, '习题与答案', f'{c}_填空题.pdf')
m = take(d, '21级电子专业通信原理期中.pdf')
put(m, '试卷', f'{c}_21级电子专业期中试卷.pdf', period='期中', dk=edk(c, '21级', '', '期中', '试卷'))
m = take(d, '通信原理期中(1).docx')
put(m, '试卷', ename('2020-2021', '', '期中', c, '', '试卷_含手写答案', '.docx'), period='期中', year='2020-2021',
    dk=edk(c, '2020-2021', '', '期中', '试卷'))
m = take(d, '通信原理期末23-24.pdf')
put(m, '试卷', ename('2023-2024', '', '期末', c, '', '试卷', '.pdf'), period='期末', year='2023-2024',
    dk=edk(c, '2023-2024', '', '期末', '试卷'))
assert not d, d.keys()

# =====================================================================
# 学院专业课/互联网与网络空间安全
# =====================================================================
CAT3 = '学院专业课/互联网与网络空间安全'

# ---- C语言进阶 (3) ----
arr = course_items(CAT3, 'C语言进阶')
d = by_rel(arr)
m = take(d, 'C-Cpp中文帮助文档.chm')
put(m, '教材', 'C-Cpp中文帮助文档.chm')
m = take(d, 'C和指针.pdf')
put(m, '教材', 'C和指针.pdf')
m = take(d, 'C程序设计语言 .pdf')
put(m, '教材', 'C程序设计语言.pdf')
assert not d, d.keys()

# ---- Linux (5) ----
arr = course_items(CAT3, 'Linux')
d = by_rel(arr)
c = 'Linux'
m = take(d, 'Linux-期末考试样卷.pdf')
put(m, '试卷', f'{c}_期末考试样卷_试卷.pdf', period='期末', dk=edk(c, '', '', '期末', '样卷'))
m = take(d, '[图灵程序设计丛书].Linux命令行与shell脚本编程大全.第3版.pdf')
put(m, '教材', 'Linux命令行与shell脚本编程大全_第3版.pdf')
m = take(d, '[图灵程序设计丛书].精通Linux.第2版.pdf')
put(m, '教材', '精通Linux_第2版.pdf')
m = take(d, '《鸟哥的Linux私房菜-基础篇》第四版.pdf')
put(m, '教材', '鸟哥的Linux私房菜_基础篇_第四版.pdf')
m = take(d, '鸟哥的Linux私房菜——服务器篇.pdf')
put(m, '教材', '鸟哥的Linux私房菜_服务器篇.pdf')
assert not d, d.keys()

# ---- 操作系统 (1) ----
arr = course_items(CAT3, '操作系统')
d = by_rel(arr)
m = take(d, 'Linux_Unix系统编程手册.pdf')
put(m, '教材', 'Linux_Unix系统编程手册.pdf')
assert not d, d.keys()

# ---- 汇编语言 (5) ----
arr = course_items(CAT3, '汇编语言')
d = by_rel(arr)
m = take(d, 'Computer-Systems-A-Programmers-Perspective-3rd.pdf')
put(m, '教材', 'Computer_Systems_A_Programmers_Perspective_3rd.pdf')
m = take(d, 'GCC内嵌汇编及AT&T汇编语法.pdf')
put(m, '笔记与复习', 'GCC内嵌汇编及AT&T汇编语法.pdf')
m = take(d, 'x86汇编语言_从实模式到保护模式(完整扫描版).pdf')
put(m, '教材', 'x86汇编语言_从实模式到保护模式_完整扫描版.pdf')
m = take(d, '深入理解计算机系统.pdf')
put(m, '教材', '深入理解计算机系统.pdf')
m = take(d, '琢石成器：  Windows环境下32位汇编语言程序设计.pdf')
put(m, '教材', '琢石成器_Windows环境下32位汇编语言程序设计.pdf')
assert not d, d.keys()

# ---- 网络安全技术 (12) ----
arr = course_items(CAT3, '网络安全技术')
d = by_rel(arr)
c = '网络安全技术'
ch_titles = [
    ('Ch1 网络安全基础.pdf', '第01章_网络安全基础_课件.pdf'),
    ('Ch10 数据库及数据安全.pdf', '第10章_数据库及数据安全_课件.pdf'),
    ('Ch11 电子商务安全.pdf', '第11章_电子商务安全_课件.pdf'),
    ('Ch12 网络安全新技术及解决方案.pdf', '第12章_网络安全新技术及解决方案_课件.pdf'),
    ('Ch2 网络安全技术基础.pdf', '第02章_网络安全技术基础_课件.pdf'),
    ('Ch3 网络安全体系与管理.pdf', '第03章_网络安全体系与管理_课件.pdf'),
    ('Ch4 黑客攻防与检测防御.pdf', '第04章_黑客攻防与检测防御_课件.pdf'),
    ('Ch5 密码与加密技术.pdf', '第05章_密码与加密技术_课件.pdf'),
    ('Ch6 身份认证与访问控制.pdf', '第06章_身份认证与访问控制_课件.pdf'),
    ('Ch7 计算机及手机病毒防范.pdf', '第07章_计算机及手机病毒防范_课件.pdf'),
    ('Ch8 防火墙常用技术.pdf', '第08章_防火墙常用技术_课件.pdf'),
    ('Ch9 操作系统安全.pdf', '第09章_操作系统安全_课件.pdf'),
]
for fn, nn in ch_titles:
    m = take(d, fn)
    put(m, '课件', nn)
assert not d, d.keys()

# ---- 可信计算实验 (9) ----
arr = course_items(CAT3, '可信计算实验')
d = by_rel(arr)
c = '可信计算实验'
m = take(d, 'README.md')
put(m, '其他', 'README.md')
for i in (1, 2, 3, 4):
    m = take(d, f'pak{i}.zip')
    put(m, '代码与项目', f'pak{i}.zip')
m = take(d, '可信计算第一次实验.docx')
put(m, '作业与实验', '可信计算第一次实验.docx')
m = take(d, '可信计算第二次实验.docx')
put(m, '作业与实验', '可信计算第二次实验.docx')
m = take(d, '可信计算第三次实验.docx')
put(m, '作业与实验', '可信计算第三次实验.docx')
m = take(d, '可信计算第四次实验_版本2.docx')
put(m, '作业与实验', '可信计算第四次实验_版本2.docx')
assert not d, d.keys()

# ---- 可信计算理论 (16) ----
arr = course_items(CAT3, '可信计算理论')
d = by_rel(arr)
c = '可信计算理论'
for i, j in [(1, 1), (2, 1), (2, 2), (2, 3), (2, 4), (3, 1), (4, 1), (4, 2), (4, 3), (5, 1), (5, 2), (6, 1), (6, 2)]:
    fn = f'{i}.{j}.pdf'
    m = take(d, fn)
    put(m, '课件', f'第{i}章_{i}.{j}_课件.pdf')
m = take(d, 'CA.pdf')
put(m, '课件', 'CA_课件.pdf')
m = take(d, 'Hmac.pdf')
put(m, '课件', 'Hmac_课件.pdf')
m = take(d, 'TPM-Rev-2.0-Part-1-Architecture-01.38.pdf')
put(m, '教材', 'TPM-Rev-2.0-Part-1-Architecture-01.38.pdf')
assert not d, d.keys()

# ---- UNIX网络编程 (66) ----
arr = course_items(CAT3, 'UNIX网络编程')
d = by_rel(arr)
c = 'UNIX网络编程'
# 讲义
lect = {
    '讲义/第1章绪论.pptx': '第01章_绪论_课件.pptx',
    '讲义/第2章传输控制协议(TCP).pptx': '第02章_传输控制协议TCP_课件.pptx',
    '讲义/第3章套接字.pptx': '第03章_套接字_课件.pptx',
    '讲义/第4章并行服务.pptx': '第04章_并行服务_课件.pptx',
    '讲义/第5章进程间通信.pptx': '第05章_进程间通信_课件.pptx',
    '讲义/第6章同步.pptx': '第06章_同步_课件.pptx',
}
for fn, nn in lect.items():
    m = take(d, fn)
    put(m, '课件', nn)
m = take(d, '实验手册/实验一Linux操作系统安装和使用.pdf')
put(m, '作业与实验', '实验一_Linux操作系统安装和使用.pdf')
m = take(d, '实验手册/实验二发送时间服务器.docx')
put(m, '作业与实验', '实验二_发送时间服务器.docx')
m = take(d, 'experiments/复习函数.txt')
put(m, '笔记与复习', f'{c}_复习函数.txt')
# shared-source overrides
shared_sub = {
    'experiments/2ConcurrentServer/concurrentServer/processVersion/client.c': 'experiments/2ConcurrentServer/concurrentServer/processVersion',
    'experiments/2ConcurrentServer/systemCall/exec1': 'experiments/2ConcurrentServer/systemCall',
    'experiments/2ConcurrentServer/systemCall/fork': 'experiments/2ConcurrentServer/systemCall',
    'experiments/5Synchronization/syn_pv.c': 'experiments/5Synchronization',
}
for rel in sorted(list(d.keys())):
    m = d[rel]
    fn = rel.split('/')[-1]
    if rel == 'experiments/7FTP/README.md':
        put(m, '代码与项目', 'README.md', subdir='experiments/7FTP')
        del d[rel]; continue
    if m['ext'].lower() == '.pptx':
        put(m, '作业与实验', '工作流程图.pptx', subdir=os.path.dirname(rel).replace('\\', '/'))
        del d[rel]; continue
    if m['ext'].lower() == '.webm':
        # two recordings
        if '2fileTransmission' in rel:
            nn = '实验演示录屏_20240927_133516.webm'
        else:
            nn = '实验演示录屏_20240927_133253.webm'
        put(m, '作业与实验', nn, subdir=os.path.dirname(rel).replace('\\', '/'))
        del d[rel]; continue
    # canonical subdir from sources if known, else relpath dirname
    sub = os.path.dirname(rel).replace('\\', '/')
    # use original source directory for known shared items
    if rel in shared_sub:
        sub = shared_sub[rel]
    put(m, '代码与项目', fn, subdir=sub)
    del d[rel]
assert not d, d.keys()

# ---- Web程序设计 (60) ----
arr = course_items(CAT3, 'Web程序设计')
d = by_rel(arr)
c = 'Web程序设计'
# top zips
for fn in ['3-Navicat.zip', '3-Tomcat的安装和使用.zip', '4-JSP+mysql的jar包.zip']:
    m = take(d, fn)
    put(m, '代码与项目', fn)
# JAVA slides
java_map = {
    'JAVA/第1章 标识符和数据类型(补充).pdf': 'Java_第01章_标识符和数据类型_课件.pdf',
    'JAVA/第2章 表达式和流程控制语句（补充）.pdf': 'Java_第02章_表达式和流程控制语句_课件.pdf',
    'JAVA/第3章 数组、向量和字符串（补充）.pdf': 'Java_第03章_数组向量和字符串_课件.pdf',
    'JAVA/第4章 类和对象（补充）.pdf': 'Java_第04章_类和对象_课件.pdf',
    'JAVA/第5 章 Java语言.pdf': 'Java_第05章_Java语言_课件.pdf',
}
for fn, nn in java_map.items():
    m = take(d, fn)
    put(m, '课件', nn)
m = take(d, 'Java Web题库-完整版.docx')
put(m, '习题与答案', 'Java_Web题库_完整版.docx')
# include素材
for fn in ['banner.JPG', 'center.JPG', 'copyright.JPG']:
    m = take(d, 'include指令素材/' + fn)
    put(m, '代码与项目', fn.lower(), subdir='素材/include指令素材')
# 实验和大作业
m = take(d, '实验和大作业/大作业-XXX管理系统.docx')
put(m, '作业与实验', '大作业_XXX管理系统.docx')
for fn in ['实验1 html写注册界面.rar', '实验2 html+css写注册登陆界面.rar', '实验3  鼠标和键盘控制扑克牌.rar']:
    m = take(d, '实验和大作业/' + fn)
    nn = re.sub(r'\s+', '_', fn.strip())
    put(m, '代码与项目', nn)
for fn, nn in [
    ('实验：JDBC实现增删改查.docx', '实验_JDBC实现增删改查.docx'),
    ('实验：Servlet参数解析实验.docx', '实验_Servlet参数解析实验.docx'),
    ('实验：扑克牌游戏的字符串模拟.docx', '实验_扑克牌游戏的字符串模拟.docx'),
    ('实验：编写一个类 .docx', '实验_编写一个类.docx'),
]:
    m = take(d, '实验和大作业/' + fn)
    put(m, '作业与实验', nn)
# slides
slide_map = {
    '第10次课 JSP + MVC.pdf': '第10次课_JSP与MVC_课件.pdf',
    '第1章  绪论.pdf': '第01章_绪论_课件.pdf',
    '第2章 HTML语言.pdf': '第02章_HTML语言_课件.pdf',
    '第3次课 Html语言.pdf': '第03次课_Html语言_课件.pdf',
    '第3章 CSS样式.pdf': '第03章_CSS样式_课件.pdf',
    '第4次课 CSS.pdf': '第04次课_CSS_课件.pdf',
    '第4章 JS.pdf': '第04章_JS_课件.pdf',
    '第5次课 JavaScript.pdf': '第05次课_JavaScript_课件.pdf',
    '第6次课 数据库与Web开发环境的安装与配置.pdf': '第06次课_数据库与Web开发环境的安装与配置_课件.pdf',
    '第6章-jdbc数据库.pdf': '第06章_JDBC数据库_课件.pdf',
    '第7次课 Eclipse与Java基础 + 建立数据库连接.pdf': '第07次课_Eclipse与Java基础_建立数据库连接_课件.pdf',
    '第7章-Servlet技术.docx': '第07章_Servlet技术_课件.docx',
    '第8次课 JDBC进阶+Tomcat+初识Servlet.pdf': '第08次课_JDBC进阶_Tomcat_初识Servlet_课件.pdf',
    '第8章 JSP语言.docx': '第08章_JSP语言_课件.docx',
    '第9次课 Servlet + Request + Response.pdf': '第09次课_Servlet_Request_Response_课件.pdf',
}
for fn, nn in slide_map.items():
    m = take(d, fn)
    put(m, '课件', nn)
m = take(d, '素材/JavaWeb学习.txt')
put(m, '笔记与复习', 'JavaWeb学习资料.txt')
# 素材 assets
for fn in ['ChessBackGround.jpg', 'image.jpg', 'image.png', 'login.jpg', 'mingrisoft.mp4',
           'paris.mp4', 'test.gif', 'test.mp3', 'test.wav', '关灯.png', '图像.jpg', '开灯.png',
           '王宝强.gif', '田园.gif', 'chimes.wav']:
    m = take(d, '素材/' + fn)
    put(m, '代码与项目', fn, subdir='素材')
for i in range(1, 10):
    m = take(d, f'素材/风景/b{i}.jpg')
    put(m, '代码与项目', f'b{i}.jpg', subdir='素材/风景')
assert not d, d.keys()

# ---- 信息安全数学基础 (33) ----
arr = course_items(CAT3, '信息安全数学基础')
d = by_rel(arr)
c = '信息安全数学基础'
pat = re.compile(r'^(?:[^/]+/)?第(\d+)章\s*(.*?)\s*(\d+\.\d+)\s*(.+?)(?:_\d+)?\.pdf$')
for rel in sorted(d.keys()):
    m = d[rel]
    mm = pat.match(rel)
    assert mm, rel
    ch, mid, sec, title = mm.groups()
    nn = f'第{int(ch):02d}章_{sec}_{title}_课件.pdf'
    put(m, '课件', nn)
d.clear()

# ---- 校验全部覆盖 ----
missing = set(by_id) - set(out)
extra = set(out) - set(by_id)
assert not missing, ('missing', len(missing), list(missing)[:5])
assert not extra, ('extra', extra)

payload = {
    'batch': inp['batch'],
    'notes': (
        '按课程分别整理（course_map 为空，未合并课程）；试卷统一为 <学年>学年_<学期>_<期中/期末/模拟>_<课程>_<卷型>_<试卷|答案|试卷及答案>，'
        '同考试多来源/多格式共享 dedupe_key。仅 通信电子线路.doc 与 通信电子线路题库-答案版.doc 经正文比对确认重复'
        '（antiword 提取文本仅相差 1 个空格），保留题库-答案版，另一条标 duplicate_of。'
        '代码/工程保留原始目录结构：UNIX网络编程 experiments/… 全套（源码/可执行/测试数据/录屏/流程图/7FTP 服务端 PDF 均按原目录 subdir）、'
        'Web程序设计 素材/ 与 素材/风景、include指令素材、DSP实验 LAB2–LAB8（代码 .m/.mlx/.py 归代码与项目，报告/导出 PDF/HTML/MD 归作业与实验）、'
        '电子线路实验 各实验子目录与 latex/、matlab代码/，电路模电大物实验 弗兰克赫兹实验/霍尔效应 子目录。'
        '通信原理 2006-2007、2012-2013 的 45 张 jpg 是整份试卷（含答案）逐页照片，归试卷并用 subdir 保留 A/B 卷与页码；'
        '原目录缺页保持原样（2006-2007 B 缺第18页，2012-2013 A 缺第10页、B 缺第13页）。'
        'DSP 17-18 的 3 张 png 是长截图试卷（带答案），归试卷，其中两张无卷标命名 试卷2/试卷3；未知年份 5 张 jpg 为同一份含答案试卷逐页，归试卷。'
        '电路实验abcefh卷 19 张 jpg 为 A/B/C/E/F/H 卷试卷照片，归试卷，subdir 按卷分目录。'
        '电磁场例题 jpg/bmp 归习题与答案；2014-2015「试卷」文件实为参考答案及评分标准，归答案与解析；'
        '21-22电磁场期中 doc/pdf 为参考答案，21-23 文件为 2021-2022 第二学期试卷，均按实际内容归类型。'
        '电子线路实验 .ms14 (Security copy) 为 Multisim 安全副本，保留并保留原后缀格式。'
    ),
    'course_map': {},
    'materials': out,
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(payload, f, ensure_ascii=False, indent=1)
    f.write('\n')
print('wrote', OUT, len(out))
