# -*- coding: utf-8 -*-
"""public-general 批次（公共课：大学物理、大学英语与四六级、思政与军事理论、通识选修，463 条）精细化整理映射。

用法:
    python -I normalization/tools/public-general.py
输出:
    normalization/batches/public-general.json
说明:
    - 只读取 normalization/batches_input/public-general.json，不修改其他文件。
    - 大学物理A 并入大学物理（course_map），并按 上册/下册/通用 拆分 volume。
    - 思政综合保持统一课程名，用 subdir 区分 习概/毛概/马原/近代史/军事理论/形势与政策。
    - 试卷统一按「学年_学期_期中/期末_课程代号_卷型_试卷/答案」命名；同一输出路径冲突时自动追加 _v2、_v3。
    - dedupe_key 记录同一考试身份；仅在正文/页面完全一致的高度确定重复上标记 duplicate_of。
"""
import json
import os
import re
import sys
import collections

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IN_PATH = os.path.join(ROOT, 'normalization', 'batches_input', 'public-general.json')
OUT_PATH = os.path.join(ROOT, 'normalization', 'batches', 'public-general.json')

COURSE_MAP = {
    '公共课/大学物理|大学物理A': '大学物理',
    # 思政综合保持统一课程名，具体小课程用 subdir 区分（习概/毛概/马原/近代史/军事理论/形势与政策/通用）
    '公共课/思政与军事理论|思政综合': '思政综合',
}
CATEGORY = '公共课'


def E(type_, name, volume='', period='', year='', subdir='', key='', dup=''):
    return {
        'type': type_,
        'volume': volume,
        'period': period,
        'year': year,
        'subdir': subdir,
        'name': name,
        'dedupe_key': key,
        'duplicate_of': dup,
    }


# ---------------------------------------------------------------- 通用命名解析

def norm_title(t):
    return t.replace('—', '-').replace('–', '-').replace('－', '-')


def parse_year(title):
    t = norm_title(title)
    m = re.search(r'(?<!\d)(20\d{2})\s*-\s*(20\d{2})', t)
    if m:
        return m.group(1) + '-' + m.group(2)
    m = re.search(r'(?<!\d)(20\d{2})\s*-\s*(\d{2})(?!\d)', t)
    if m:
        yy = m.group(2)
        return m.group(1) + '-' + ('20' + yy if int(yy) < 50 else '19' + yy)
    m = re.search(r'(?<!\d)(\d{2})\s*-\s*(\d{2})(?!\d)', t)
    if m:
        return '20' + m.group(1) + '-20' + m.group(2)
    m = re.search(r'(?<!\d)(20\d{2})(?!\d)', t)
    if m:
        return m.group(1)
    return ''


def parse_term(title):
    t = title.replace(' ', '')
    m = re.search(r'第([12一二])学期', t)
    if m:
        return '第二学期' if m.group(1) in '2二' else '第一学期'
    m = re.search(r'(?<!\d)(?:\d{4}-\d{4}|\d{2}-\d{2})\(([12])\)', t)
    if m:
        return '第一学期' if m.group(1) == '1' else '第二学期'
    m = re.search(r'-(0?[12])(?=\D|$)', t)
    if m:
        return '第一学期' if int(m.group(1)) == 1 else '第二学期'
    return ''


def parse_period(title, relpath=''):
    if '期中' in title:
        return '期中'
    if '期末' in title:
        return '期末'
    if '模拟' in title:
        return '模拟'
    if '期中' in relpath:
        return '期中'
    if '期末' in relpath:
        return '期末'
    return ''


def parse_paper(title):
    t = title
    m = re.search(r'[（(]\s*([AB])\s*[）)]\s*卷', t)
    if m:
        return m.group(1) + '卷'
    m = re.search(r'】\s*\d{4}\s*([AB])', t)
    if m:
        return m.group(1) + '卷'
    m = re.search(r'试卷\s*([AB])(?=\D|$)', t)
    if m:
        return m.group(1) + '卷'
    m = re.search(r'([AB])\s*试卷', t)
    if m:
        return m.group(1) + '卷'
    m = re.search(r'([AB])\s*卷', t)
    if m:
        return m.group(1) + '卷'
    return ''


def parse_kind(title):
    """返回 paper / answer / both。"""
    if re.search(r'含答案|(?:和|及|与|\+)(?:其)?(?:参考)?答案', title):
        return 'both'
    if re.search(r'参考答案|答案|评分标准|解析', title):
        return 'answer'
    return 'paper'


def parse_code(title):
    t = title
    t = re.sub(r'[（(]\s*[AB]\s*[）)]\s*卷', '', t)
    t = re.sub(r'试卷\s*[AB]', '', t)
    t = re.sub(r'[AB]\s*试卷', '', t)
    t = re.sub(r'[AB]\s*卷', '', t)
    t = re.sub(r'】\s*\d{4}\s*[AB]', '】', t)
    if re.search(r'(?:大物|大学物理|普通物理|物理)\s*[（(]?\s*B', t):
        return '大物B'
    if re.search(r'(?:大物|大学物理|普通物理|物理)\s*[（(]?\s*A', t):
        return '大物A'
    return '大物'


def build_exam_name(year, term, period, code, paper, kind, ext):
    parts = []
    if year:
        parts.append(f'{year}学年' if '-' in year else f'{year}年')
    if term:
        parts.append(term)
    if period:
        parts.append(period)
    if code:
        parts.append(code)
    if paper:
        parts.append(paper)
    parts.append({'paper': '试卷', 'answer': '答案', 'both': '试卷及答案'}[kind])
    return '_'.join(parts) + ext


# ---------------------------------------------------------------- 大学物理（含并入的 大学物理A）

PHY_NONEXAM = {
    # 大纲 / README
    ('2023年1022大学物理A（上）大纲', '.docx'): E('课件', '2023年1022大学物理A（上）大纲.docx', '上册'),
    ('2023年1022大学物理A（下）大纲', '.docx'): E('课件', '2023年1022大学物理A（下）大纲.docx', '下册'),
    ('README', '.md'): E('其他', 'README.md', '通用'),
    ('Readme', '.md'): E('其他', 'README.md', '上册'),
    # 公式和笔记
    ('二十章(1)', '.pdf'): E('笔记与复习', '第二十章_笔记.pdf', '下册'),
    ('十九章(2)', '.pdf'): E('笔记与复习', '第十九章_笔记.pdf', '下册'),
    ('十八章(2)', '.pdf'): E('笔记与复习', '第十八章_笔记.pdf', '下册'),
    ('十六章(2)', '.pdf'): E('笔记与复习', '第十六章_笔记.pdf', '下册'),
    ('大物下期中公式', '.pdf'): E('笔记与复习', '大学物理下_期中公式.pdf', '下册'),
    # 大学物理B上 电子课件
    ('第一章 质点运动学', '.ppt'): E('课件', '第01章_质点运动学_课件.ppt', '上册'),
    ('第七章 狭义相对论力学基础', '.ppt'): E('课件', '第07章_狭义相对论力学基础_课件.ppt', '上册'),
    ('爱因斯坦火车', '.swf'): E('课件', '第07章_狭义相对论力学基础_爱因斯坦火车.swf', '上册'),
    ('第三章 功能原理和机械能守恒定律', '.ppt'): E('课件', '第03章_功能原理和机械能守恒定律_课件.ppt', '上册'),
    ('第九章 波动学基础', '.ppt'): E('课件', '第09章_波动学基础_课件.ppt', '上册'),
    ('第二章 牛顿运动定律', '.ppt'): E('课件', '第02章_牛顿运动定律_课件.ppt', '上册'),
    ('Xuanjin_1', '.rm'): E('课件', '第05章_角动量守恒与刚体的定轴转动_Xuanjin_1.rm', '上册'),
    ('Xuanjin_3', '.rm'): E('课件', '第05章_角动量守恒与刚体的定轴转动_Xuanjin_3.rm', '上册'),
    ('第五章 角动量守恒与刚体的定轴转动', '.ppt'): E('课件', '第05章_角动量守恒与刚体的定轴转动_课件.ppt', '上册'),
    ('第八章 振动学基础', '.ppt'): E('课件', '第08章_振动学基础_课件.ppt', '上册'),
    ('第六章 理想流体的基本规律', '.ppt'): E('课件', '第06章_理想流体的基本规律_课件.ppt', '上册'),
    ('第十一章 气体动理论', '.ppt'): E('课件', '第11章_气体动理论_课件.ppt', '上册'),
    ('第十章 热力学基础', '.ppt'): E('课件', '第10章_热力学基础_课件.ppt', '上册'),
    ('第四章 动量定理与动量守恒定律', '.ppt'): E('课件', '第04章_动量定理与动量守恒定律_课件.ppt', '上册'),
    ('机械振动', '.ppt'): E('课件', '机械振动_课件.ppt', '上册'),
    ('机械波', '.ppt'): E('课件', '机械波_课件.ppt', '上册'),
    ('气体动理论基础(一）', '.ppt'): E('课件', '气体动理论基础（一）_课件.ppt', '上册'),
    ('气体动理论基础(二）', '.ppt'): E('课件', '气体动理论基础（二）_课件.ppt', '上册'),
    ('热力学（一）', '.ppt'): E('课件', '热力学（一）_课件.ppt', '上册'),
    ('热力学（二）', '.ppt'): E('课件', '热力学（二）_课件.ppt', '上册'),
    ('质点动力学（一）', '.ppt'): E('课件', '质点动力学（一）_课件.ppt', '上册'),
    ('质点动力学（二）', '.ppt'): E('课件', '质点动力学（二）_课件.ppt', '上册'),
    ('质点动力学（三）', '.ppt'): E('课件', '质点动力学（三）_课件.ppt', '上册'),
    ('质点动力学（四）', '.ppt'): E('课件', '质点动力学（四）_课件.ppt', '上册'),
    ('质点动力学（五）', '.ppt'): E('课件', '质点动力学（五）_课件.ppt', '上册'),
    ('质点运动学（一）', '.ppt'): E('课件', '质点运动学（一）_课件.ppt', '上册'),
    ('质点运动学（二）', '.ppt'): E('课件', '质点运动学（二）_课件.ppt', '上册'),
    ('质点运动学（三）', '.ppt'): E('课件', '质点运动学（三）_课件.ppt', '上册'),
    # 课件与参考书（另一套课件，标记 v2）
    ('10第十章 热力学基础10', '.ppt'): E('课件', '第10章_热力学基础_课件_v2.ppt', '上册'),
    ('11第十一章 气体动理论8', '.ppt'): E('课件', '第11章_气体动理论_课件_v2.ppt', '上册'),
    ('1第一章 质点运动学4', '.ppt'): E('课件', '第01章_质点运动学_课件_v2.ppt', '上册'),
    ('2第二章 牛顿运动定律4', '.ppt'): E('课件', '第02章_牛顿运动定律_课件_v2.ppt', '上册'),
    ('3第三章 功能原理和机械能守恒定律4', '.ppt'): E('课件', '第03章_功能原理和机械能守恒定律_课件_v2.ppt', '上册'),
    ('4第四章 动量定理与动量守恒定律4', '.ppt'): E('课件', '第04章_动量定理与动量守恒定律_课件_v2.ppt', '上册'),
    ('8第八章 振动学基础4', '.ppt'): E('课件', '第08章_振动学基础_课件_v2.ppt', '上册'),
    ('9第九章 波动学基础14', '.ppt'): E('课件', '第09章_波动学基础_课件_v2.ppt', '上册'),
    # 物理实验考试 / 力学笔记
    ('2025-2026-2大学物理实验操作考试试卷', '.pdf'): E(
        '试卷', '2025-2026学年_第二学期_大学物理实验操作考试_试卷.pdf', '通用', '', '2025-2026', '',
        '大学物理实验操作考试|2025-2026|第二学期||'),
    ('大学物理专业力学知识点-总结', '.doc'): E('笔记与复习', '大学物理_力学知识点总结.doc', '上册'),
    ('电场磁场比较2', '.pdf'): E('笔记与复习', '电场磁场比较2.pdf', '下册'),
}

PHY_REL_NONEXAM = {
    '大学物理（下）/历年物理试卷.pdf': E('试卷', '大学物理下_历年试卷汇编.pdf', '下册'),
    '大学物理（下）/参考答案.pdf': E('答案与解析', '大学物理下_历年试卷参考答案.pdf', '下册'),
}

# 覆盖项：relpath -> dict（只改写给定字段）
PHY_OV = {
    '历年试卷/2011-2012大物B试卷和答案.pdf': {
        'code': '大物B', 'paper': '', 'kind': 'both',
        'name': '2011-2012学年_大物B_试卷及答案.pdf',
        'key': '大物B|2011-2012|||',
    },
    '大学物理下/2006.doc': {'year': '2006', 'term': '', 'code': '大物', 'period': ''},
    '大学物理下/2007.doc': {'year': '2007', 'term': '', 'code': '大物', 'period': ''},
    '大学物理下/2009.doc': {'year': '2009', 'term': '', 'code': '大物', 'period': ''},
    '大学物理下/1_大学物理A(下)期末考试试卷20201214.docx': {
        'year': '2020-2021', 'term': '第一学期', 'period': '期末', 'code': '大物A', 'kind': 'paper',
    },
    '大物下/期中/19大物期中.doc': {'year': '2019-2020'},
    '大物下/期中/19大物下期中答案.jpg': {'year': '2019-2020', 'kind': 'answer'},
    '大物下/期中/19大物下期中答案2.jpg': {'year': '2019-2020', 'kind': 'answer'},
    '大物下/期中/大学物理(A)2019-2020秋季期中考试试卷(1).pdf': {
        'dup': '__DUP__大物下/期中/19-20《大学物理 A(下)》 期中考试试卷.pdf',
    },
    '大学物理A（下）/期中试卷/2024-2025(1)大学物理A(下)期中考试试卷(1).pdf': {
        'dup': '__DUP__大学物理下/期中/2024-2025年大学物理A(下)期中考试试卷.pdf',
    },
    '大学物理A（下）/期中试卷/2024-2025(1)大学物理A(下)期中考试试卷参考答案及评分标准 (1).pdf': {
        'dup': '__DUP__大学物理下/期中/2024-2025年大学物理A(下)期中考试答案.pdf',
    },
    '大学物理下/2024期末.pdf': {
        'dup': '__DUP__大学物理下/期末/2024-2025年大学物理A(下) 期末考试试卷.pdf',
    },
    '大学物理下/2024期末答案.pdf': {
        'dup': '__DUP__大学物理下/期末/2024-2025年大学物理A(下) 期末考试答案.pdf',
    },
    '大学物理下/大学物理A下21-22学年试卷A.doc': {'period': '期末'},
    '大学物理下/大学物理A下21-22试卷B.doc': {'period': '期末'},
    '大学物理下/大学物理A下21-22试卷B答案.docx': {'period': '期末', 'kind': 'answer'},
}

PHY_VOL_PREFIXES = [
    ('上（大一下）/', '上册'), ('大学物理A（上）/', '上册'), ('大学物理上/', '上册'),
    ('大物上/', '上册'), ('大学物理B上/', '上册'), ('课件与参考书/', '上册'),
    ('大学物理（上）/', '上册'), ('笔记/', '上册'),
    ('下（大二上）/', '下册'), ('大学物理A（下）/', '下册'), ('大学物理下/', '下册'),
    ('大物下/', '下册'), ('公式和笔记/', '下册'), ('大学物理（下）/', '下册'),
]
PHY_UP_PREFIXES = ('上（大一下）/', '大学物理A（上）/', '大学物理上/', '大物上/', '大学物理（上）/')
PHY_DOWN_PREFIXES = ('下（大二上）/', '大学物理A（下）/', '大学物理下/', '大物下/', '大学物理（下）/')
PHY_DEFAULT_A_PREFIXES = (
    '上（大一下）/', '下（大二上）/', '大学物理A（上）/', '大学物理A（下）/',
    '大学物理上/', '大学物理下/', '大物上/', '大物下/', '大学物理（上）/',
    '大学物理（下）/',
)


def map_physics_common(m, id_by_course_rel):
    t = m['title'].strip()
    ext = m['ext']
    rp = m['relpath']

    if rp in PHY_REL_NONEXAM:
        return PHY_REL_NONEXAM[rp]
    if (t, ext) in PHY_NONEXAM:
        return dict(PHY_NONEXAM[(t, ext)])

    # 试卷 / 答案
    vol = '通用'
    for pref, v in PHY_VOL_PREFIXES:
        if rp.startswith(pref):
            vol = v
            break
    if rp.startswith('古早试卷/'):
        if re.search(r'[（(]上[）)]|[AB]上|物理上', t):
            vol = '上册'
        elif re.search(r'[（(]下[）)]|[AB]下|物理下', t):
            vol = '下册'

    year = parse_year(t)
    if year and re.fullmatch(r'20\d{2}', year):
        if rp.startswith(PHY_UP_PREFIXES) and int(year) >= 2018:
            year = f'{int(year) - 1}-{year}'
        elif rp.startswith(PHY_DOWN_PREFIXES) and int(year) >= 2018:
            year = f'{year}-{int(year) + 1}'

    term = parse_term(t)
    if not term:
        if rp.startswith(PHY_UP_PREFIXES):
            term = '第二学期'
        elif rp.startswith(PHY_DOWN_PREFIXES):
            term = '第一学期'

    period = parse_period(t, rp)
    if rp.startswith('大学物理（上）/'):
        period = '期末'
    paper = parse_paper(t)
    kind = parse_kind(t)
    code = parse_code(t)
    if code == '大物' and rp.startswith(PHY_DEFAULT_A_PREFIXES):
        code = '大物A'

    info = {'year': year, 'term': term, 'period': period, 'paper': paper, 'kind': kind, 'code': code}
    ov = dict(PHY_OV.get(rp, {}))
    if 'dup' in ov and ov['dup'].startswith('__DUP__'):
        target_rp = ov['dup'][len('__DUP__'):]
        ov['dup'] = id_by_course_rel[('大学物理', target_rp)]
    info.update({k: v for k, v in ov.items() if k != 'dup'})

    type_ = '答案与解析' if info['kind'] == 'answer' else '试卷'
    name = info.get('name') or build_exam_name(
        info['year'], info['term'], info['period'], info['code'], info['paper'], info['kind'], ext)
    key = info.get('key')
    if key is None:
        key_code = info['code']
        if vol == '上册':
            key_code += '上'
        elif vol == '下册':
            key_code += '下'
        key = '|'.join([key_code, info['year'], info['term'], info['period'], info['paper']])
    return E(type_, name, vol, info['period'], info['year'], '', key, ov.get('dup', ''))


# ---------------------------------------------------------------- 大学物理A（并入 大学物理）

PHY_A_TABLE = {
    ('README', '.md'): E('其他', 'README_大学物理A.md', '通用'),
    ('1-1', '.docx'): E('习题与答案', '作业1-1_答案.docx', '下册'),
    ('1', '.docx'): E('习题与答案', '作业1_习题.docx', '下册'),
    ('2-1（不用交', '.docx'): E('习题与答案', '作业2-1_答案.docx', '下册'),
    ('2（不用交', '.docx'): E('习题与答案', '作业2_习题.docx', '下册'),
    ('数媒 第一学期讲义', '.pdf'): E('课件', '数媒_第一学期讲义.pdf', '通用'),
    ('测试', '.docx'): E('习题与答案', '大学物理A下_测试题.docx', '下册'),
    ('测试1（需要掌握', '.docx'): E('习题与答案', '大学物理A下_测试1_重点题.docx', '下册'),
    ('测试答案', '.pdf'): E('习题与答案', '大学物理A下_测试答案.pdf', '下册'),
    ('第一章', '.pdf'): E('课件', '第01章_物理量与矢量_课件.pdf', '上册'),
    ('第三四章作业', '.pdf'): E('习题与答案', '第3-4章_作业.pdf', '上册'),
    ('第三四章作业答案', '.pdf'): E('习题与答案', '第3-4章_作业答案.pdf', '上册'),
    ('第二章作业', '.pdf'): E('习题与答案', '第2章_作业.pdf', '上册'),
    ('第二章作业答案', '.pdf'): E('习题与答案', '第2章_作业答案.pdf', '上册'),
    ('第五章作业', '.pdf'): E('习题与答案', '第5章_作业.pdf', '上册'),
    ('六七章答案', '.pdf'): E('习题与答案', '第6-7章_作业答案.pdf', '上册'),
    ('力学练习题', '.docx'): E('习题与答案', '力学练习题.docx', '上册'),
    ('六七章作业', '.doc'): E('习题与答案', '第6-7章_作业.doc', '上册'),
    ('6-9章知识点1', '.pdf'): E('笔记与复习', '第6-9章_知识点.pdf', '上册'),
    ('电磁知识点1', '.docx'): E('笔记与复习', '电磁学_知识点.docx', '下册'),
    ('19章-26章内容总结', '.docx'): E('笔记与复习', '第19-26章_内容总结.docx', '下册'),
    ('24章以前', '.pptx'): E('课件', '第24章以前_课件.pptx', '下册'),
    ('中文版波动光学', '.pdf'): E('课件', '波动光学_课件.pdf', '下册'),
    ('14-15章测试', '.docx'): E('习题与答案', '第14-15章_测试.docx', '下册'),
    ('光', '.pptx'): E('课件', '光学_课件.pptx', '下册'),
    ('光2', '.pptx'): E('课件', '光学2_课件.pptx', '下册'),
    ('电场一题', '.pdf'): E('习题与答案', '电场一题.pdf', '下册'),
    ('第14章 electric charge and electric field', '.pdf'): E('课件', '第14章_electric_charge_and_electric_field_课件.pdf', '下册'),
    ('第15章', '.pdf'): E('课件', '第15章_课件.pdf', '下册'),
    ('第16章 electric potential', '.pdf'): E('课件', '第16章_electric_potential_课件.pdf', '下册'),
    ('第17章', '.pdf'): E('课件', '第17章_课件.pdf', '下册'),
    ('第19章', '.pptx'): E('课件', '第19章_课件.pptx', '下册'),
    ('第20章 source of magnetic field', '.pptx'): E('课件', '第20章_source_of_magnetic_field_课件.pptx', '下册'),
    ('第21章', '.pptx'): E('课件', '第21章_课件.pptx', '下册'),
    ('第24章 the nature and propagation of light', '.pptx'): E('课件', '第24章_the_nature_and_propagation_of_light_课件.pptx', '下册'),
    ('第25章', '.pptx'): E('课件', '第25章_课件.pptx', '下册'),
    ('第26章', '.pptx'): E('课件', '第26章_课件.pptx', '下册'),
    ('西尔斯当代大学物理（上册）ppt', '.rar'): E('课件', '西尔斯当代大学物理_上册_课件.rar', '上册'),
    ('西尔斯当代大学物理（下册后半部分）ppt', '.rar'): E('课件', '西尔斯当代大学物理_下册后半部分_课件.rar', '下册'),
    ('西尔斯当代大学物理（下册）ppt', '.rar'): E('课件', '西尔斯当代大学物理_下册_课件.rar', '下册'),
}

# ---------------------------------------------------------------- 大学物理实验A

PHY_LAB_TABLE = {
    ('README', '.md'): E('其他', 'README.md'),
    ('Hall_Effect', '.xlsx'): E('作业与实验', 'Hall_Effect_实验数据.xlsx'),
    ('伏安特性', '.docx'): E('作业与实验', '伏安特性_实验报告.docx'),
    ('伏安特性曲线', '.docx'): E('作业与实验', '伏安特性曲线_实验报告.docx'),
    ('伏安特性曲线', '.xlsx'): E('作业与实验', '伏安特性曲线_实验数据.xlsx'),
    ('大物实验第一学期讲义', '.pdf'): E('课件', '大物实验_第一学期讲义.pdf'),
    ('实验图', '.docx'): E('作业与实验', '实验图.docx'),
    ('惠斯通电桥', '.docx'): E('作业与实验', '惠斯通电桥_实验报告.docx'),
    ('数媒第二学期物理实验讲义', '.pdf'): E('课件', '数媒_第二学期物理实验讲义.pdf'),
    ('数电实验报告2', '.pdf'): E('作业与实验', '数电实验报告2.pdf'),
    ('线代RF模型', '.xlsx'): E('作业与实验', '线代RF模型_数据.xlsx'),
    ('霍尔效应', '.docx'): E('作业与实验', '霍尔效应_实验报告.docx'),
}

# ---------------------------------------------------------------- 大学英语（35）

ENG_TABLE = {
    ('2021-2022英一期中', '.pdf'): E('试卷', '2021-2022学年_第一学期_期中_大英一_试卷.pdf', '第一册', '期中', '2021-2022', '', '大英一|2021-2022|第一学期|期中|'),
    ('2024-2025英二期中B卷', '.pdf'): E('试卷', '2024-2025学年_第二学期_期中_大英二_B卷_试卷.pdf', '第二册', '期中', '2024-2025', '', '大英二|2024-2025|第二学期|期中|B卷'),
    ('2025-2026英一期末A卷', '.pdf'): E('试卷', '2025-2026学年_第一学期_期末_大英一_A卷_试卷.pdf', '第一册', '期末', '2025-2026', '', '大英一|2025-2026|第一学期|期末|A卷'),
    ('2025-2026英二期中', '.pdf'): E('试卷', '2025-2026学年_第二学期_期中_大英二_试卷.pdf', '第二册', '期中', '2025-2026', '', '大英二|2025-2026|第二学期|期中|'),
    ('README', '.md'): E('其他', 'README.md', '通用'),
    ('大二下期末英语听力汇总', '.md'): E('笔记与复习', '大二下期末英语听力汇总.md', '第四册'),
    ('大二下期末英语听力汇总', '.pdf'): E('笔记与复习', '大二下期末英语听力汇总.pdf', '第四册'),
    ('大二下英语期中听力', '.docx'): E('笔记与复习', '大二下英语期中听力.docx', '第四册'),
    ('大二下英语期中听力说明', '.md'): E('笔记与复习', '大二下英语期中听力说明.md', '第四册'),
    ('期末听力', '.pdf'): E('试卷', '大学英语_期末听力_试卷.pdf', '通用', '期末', '', '', '大学英语|||期末|'),
    ('大学英语救命宝典（22年第二学期考试上分技总结）', '.md'): E('经验与攻略', '大学英语救命宝典_22年第二学期考试上分技总结.md', '通用'),
    ('U校园-新一代大学英语(提高篇)综合教程1-(全)', '.docx'): E('教材', '新一代大学英语提高篇_综合教程1.docx', '第一册'),
    ('大学英语（1）学习建议 (1)', '.docx'): E('经验与攻略', '大学英语1_学习建议.docx', '第一册'),
    ('英三', '.pdf'): E('试卷', '大英三_试卷.pdf', '第三册', '', '', '', '大英三|||'),
    ('英四20-21期末', '.pdf'): E('试卷', '2020-2021学年_第二学期_期末_大英四_试卷.pdf', '第四册', '期末', '2020-2021', '', '大英四|2020-2021|第二学期|期末|'),
    ('英语A(Ⅰ)20-21期末(1)', '.docx'): E('试卷', '2020-2021学年_第一学期_期末_英语A1_试卷.docx', '第一册', '期末', '2020-2021', '', '英语A1|2020-2021|第一学期|期末|'),
    ('英语A（Ⅰ）第一学期期末考试 2010-2011', '.doc'): E('试卷', '2010-2011学年_第一学期_期末_英语A1_试卷.doc', '第一册', '期末', '2010-2011', '', '英语A1|2010-2011|第一学期|期末|'),
    ('英语A（Ⅱ）20-21期末', '.docx'): E('试卷', '2020-2021学年_第二学期_期末_英语A2_试卷.docx', '第二册', '期末', '2020-2021', '', '英语A2|2020-2021|第二学期|期末|'),
    ('英语A（Ⅲ）20-21 期末', '.pdf'): E('试卷', '2020-2021学年_第一学期_期末_英语A3_试卷.pdf', '第三册', '期末', '2020-2021', '', '英语A3|2020-2021|第一学期|期末|'),
    ('英语试卷', '.docx'): E('试卷', '大学英语_试卷.docx', '通用'),
    ('资料-2016-2017-1大学英语（一）期末题型及分值', '.doc'): E('笔记与复习', '2016-2017学年_第一学期_期末_大学英语一_题型及分值.doc', '第一册', '', '2016-2017'),
    ('194pre2nd二稿', '.pptx'): E('作业与实验', '194pre2nd_二稿.pptx', '通用'),
    ('92LS final instructions', '.pdf'): E('其他', '92LS_final_instructions.pdf', '通用'),
    ('Globalization', '.doc'): E('作业与实验', 'Globalization_作文.doc', '通用'),
    ('Symbols', '.jpg'): E('笔记与复习', 'Symbols_符号英文对照表.jpg', '通用'),
    ('Why move to city', '.doc'): E('作业与实验', 'Why_move_to_city_作文.doc', '通用'),
    ('text', '.doc'): E('作业与实验', 'text_作文.doc', '通用'),
    ('Example Paragraph', '.pdf'): E('课件', 'week13_Example_Paragraph_课件.pdf', '通用'),
    ('Illustration Paragraph Topics', '.jpg'): E('课件', 'week13_Illustration_Paragraph_Topics_课件.jpg', '通用'),
    ('Paragraph EX', '.png'): E('课件', 'week13_Paragraph_EX_课件.png', '通用'),
    ('Professional  Illustration', '.pdf'): E('课件', 'week13_Professional_Illustration_课件.pdf', '通用'),
    ('Transition EX', '.jpg'): E('课件', 'week13_Transition_EX_课件.jpg', '通用'),
    ('战地一游戏介绍', '.pptx'): E('作业与实验', '战地一游戏介绍.pptx', '通用'),
    ('第二次pre', '.pptx'): E('作业与实验', '第二次pre.pptx', '通用'),
    ('赛马娘', '.pptx'): E('作业与实验', '赛马娘.pptx', '通用'),
}

# ---------------------------------------------------------------- 综合英语（13）

GEN_ENG_TABLE = {
    ('IELTS Cambridge 13', '.pdf'): E('教材', 'IELTS_Cambridge_13.pdf'),
    ('IELTS Cambridge 13_test4_listening', '.pdf'): E('试卷', 'IELTS_Cambridge_13_Test4_Listening_试卷.pdf', '', '模拟', '', '', 'IELTS|Cambridge13|Test4|模拟|Listening'),
    ('Moving to Banford City 1', '.mp3'): E('其他', 'IELTS_Speaking_Moving_to_Banford_City_1.mp3'),
    ('Moving to Banford City 2', '.mp3'): E('其他', 'IELTS_Speaking_Moving_to_Banford_City_2.mp3'),
    ('Moving to Banford_audioscript', '.pdf'): E('笔记与复习', 'IELTS_Speaking_Moving_to_Banford_听力原文.pdf'),
    ('Visit to Branley Castle', '.pdf'): E('笔记与复习', 'IELTS_Speaking_Visit_to_Branley_Castle_听力原文.pdf'),
    ('a useful website', '.txt'): E('其他', 'IELTS_Speaking_a_useful_website.txt'),
    ('IELTS Speaking', '.pptx'): E('课件', 'IELTS_Speaking_课件.pptx'),
    ('Jay Chou', '.mp3'): E('其他', 'IELTS_Speaking_Jay_Chou.mp3'),
    ('mother', '.mp3'): E('其他', 'IELTS_Speaking_mother.mp3'),
    ('IELTS Writing', '.pptx'): E('课件', 'IELTS_Writing_课件.pptx'),
    ('Writing', '.pdf'): E('笔记与复习', 'IELTS_Writing_句子写作_笔记.pdf'),
    ('writing questions', '.docx'): E('习题与答案', 'IELTS_Writing_写作题目.docx'),
}

# ---------------------------------------------------------------- 思政与军事理论

SHEXIANG_UP_TABLE = {
    ('习思想练习题(2)', '.pdf'): E('习题与答案', '习思想练习题.pdf'),
    ('README', '.md'): E('其他', 'README.md'),
    ('习概23版知识点梳理', '.doc'): E('笔记与复习', '习概23版_知识点梳理.doc'),
    ('习概笔记2024', '.pdf'): E('笔记与复习', '习概_笔记2024.pdf'),
    ('习 概', '.zip'): E('习题与答案', '习概练习题合集.zip'),
    ('习金句', '.docx'): E('笔记与复习', '习金句.docx'),
}

SHEXIANG_DOWN_TABLE = {
    ('README', '.md'): E('其他', 'README.md'),
    ('习中特论文', '.doc'): E('作业与实验', '习中特论文.doc'),
    ('习中特论文', '.pdf'): E('作业与实验', '习中特论文.pdf'),
    ('附件1.习中特下_实践教学参考选题·2025', '.docx'): E('作业与实验', '习中特下_实践教学参考选题_2025.docx'),
    ('附件2.习中特实践报告（论文）实施方案', '.docx'): E('作业与实验', '习中特_实践报告论文_实施方案.docx'),
    ('附件3.“习金句、亲思想”课堂实践教学', '.docx'): E('作业与实验', '习金句亲思想_课堂实践教学.docx'),
    ('习金句', '.docx'): E('笔记与复习', '习金句.docx'),
    ('习金句', '.pdf'): E('笔记与复习', '习金句.pdf'),
}

MILITARY_TABLE = {
    ('Readme', '.md'): E('其他', 'README.md'),
    ('军事理论题库b', '.pdf'): E('习题与答案', '军事理论题库B.pdf'),
    ('军事理论课题库', '.docx'): E('习题与答案', '军事理论课题库.docx'),
    ('军事理论题库(25级)', '.docx'): E('习题与答案', '军事理论题库_25级.docx'),
    ('军事理论（同济版）', '.docx'): E('教材', '军事理论_同济版.docx'),
    ('军理已排序试题（23级）', '.pdf'): E('习题与答案', '军理_已排序试题_23级.pdf'),
    ('军事理论考试复习题目', '.doc'): E('习题与答案', '军事理论考试复习题目.doc'),
    ('安徽大学军事单元题库(1)', '.docx'): E('习题与答案', '安徽大学军事单元题库.docx'),
    ('安徽大学军事单元题库改良版', '.docx'): E('习题与答案', '安徽大学军事单元题库_改良版.docx'),
    ('智慧树军事理论期末考试答案2018', '.pdf'): E('答案与解析', '2018年_期末_智慧树军事理论_答案.pdf', '', '期末', '2018', '', '智慧树军事理论|2018||期末|'),
    ('570604562080713军理字母排序版(1)', '.pdf'): E('习题与答案', '军理_字母排序版.pdf'),
    ('军事理论1', '.doc'): E('习题与答案', '军事理论1_习题与答案.doc'),
    ('军事理论2', '.doc'): E('习题与答案', '军事理论2_习题与答案.doc'),
    ('军事理论知识', '.doc'): E('笔记与复习', '军事理论知识_笔记.doc'),
    ('奇葩考题', '.doc'): E('习题与答案', '奇葩考题.doc'),
}
MILITARY_REL = {
    'Practice/安徽大学军事理论考试题库.doc': E('习题与答案', '安徽大学军事理论考试题库.doc'),
    '安徽大学军事理论考试题库.doc': E('习题与答案', '安徽大学军事理论考试题库_v2.doc'),
    '安徽大学军事题库（排序版）.docx': E('习题与答案', '安徽大学军事题库_排序版.docx'),
    '安徽大学军事题库（排序版）__2.docx': E('习题与答案', '安徽大学军事题库_排序版_v2.docx'),
}

# 思政综合（保持统一课程名，用 subdir 区分小课程）
ZHENGZONG_TABLE = {
    ('习概', '.zip'): E('笔记与复习', '习概资料合集.zip', subdir='习概'),
    ('习金句，亲思想作业', '.docx'): E('作业与实验', '习金句亲思想_作业.docx', subdir='习概'),
    ('习概', '.pdf'): E('习题与答案', '习概客观题题库.pdf', subdir='习概'),
    ('题库', '.txt'): E('习题与答案', '军事理论_题库.txt', subdir='军事理论'),
    ('题库使用说明', '.txt'): E('其他', '题库使用说明.txt', subdir='军事理论'),
    ('评时事，用思想', '.docx'): E('作业与实验', '评时事用思想_课程论文.docx', subdir='形势与政策'),
    ('习(1)', '.docx'): E('习题与答案', '习概_单选题题库_含答案.docx', subdir='习概'),
    ('毛概考试题库[最全整理] (1)(1)(1)', '.doc'): E('习题与答案', '毛概考试题库_最全整理.doc', subdir='毛概'),
    ('毛概题库 2', '.pdf'): E('习题与答案', '毛概题库2.pdf', subdir='毛概'),
    ('第三章练习题', '.docx'): E('习题与答案', '马原_第三章练习题.docx', subdir='马原'),
    ('第二章练习题', '.docx'): E('习题与答案', '马原_第二章练习题.docx', subdir='马原'),
    ('第五章练习题', '.docx'): E('习题与答案', '马原_第五章练习题.docx', subdir='马原'),
    ('第六、七章练习题', '.docx'): E('习题与答案', '马原_第六七章练习题.docx', subdir='马原'),
    ('第四章练习题', '.docx'): E('习题与答案', '马原_第四章练习题.docx', subdir='马原'),
    ('绪论和第一章练习题', '.docx'): E('习题与答案', '马原_绪论和第一章练习题.docx', subdir='马原'),
    ('马原考试题库', '.pdf'): E('习题与答案', '马原考试题库.pdf', subdir='马原'),
    ('24级人工智能马原随堂测试题目', '.jpg'): E('习题与答案', '马原_随堂测试题目_24级人工智能.jpg', subdir='马原'),
    ('README', '.md'): E('其他', 'README.md'),
    ('习概机考部分真题', '.pdf'): E('习题与答案', '习概_机考部分真题.pdf', subdir='习概'),
    ('毛概机考易错多选题（真题）', '.pdf'): E('习题与答案', '毛概_机考易错多选题_真题.pdf', subdir='毛概'),
    ('马原复习题库', '.pdf'): E('习题与答案', '马原复习题库.pdf', subdir='马原'),
    ('09-10第2学期毛中特A卷参考答案', '.doc'): E('答案与解析', '2009-2010学年_第二学期_毛中特_A卷_答案.doc', '', '', '2009-2010', '毛概', '毛中特|2009-2010|第二学期||A卷'),
    ('09-10第2学期毛中特A卷试卷', '.rtf'): E('试卷', '2009-2010学年_第二学期_毛中特_A卷_试卷.rtf', '', '', '2009-2010', '毛概', '毛中特|2009-2010|第二学期||A卷'),
    ('2012-2013学年第1学期复习参考题', '.doc'): E('习题与答案', '2012-2013学年_第一学期_毛概_复习参考题.doc', '', '', '2012-2013', '毛概'),
    ('2012-2013学年第2学期复习参考题', '.doc'): E('习题与答案', '2012-2013学年_第二学期_毛概_复习参考题.doc', '', '', '2012-2013', '毛概'),
    ('2013-2014学年第1学期复习参考题', '.doc'): E('习题与答案', '2013-2014学年_第一学期_毛概_复习参考题.doc', '', '', '2013-2014', '毛概'),
    ('A卷', '.doc'): E('试卷', '毛概_A卷_试卷.doc', subdir='毛概', key='毛概||||A卷', dup='REL:毛概/毛概A卷.doc'),
    ('B卷', '.doc'): E('试卷', '毛概_B卷_试卷.doc', subdir='毛概', key='毛概||||B卷', dup='REL:毛概/毛概B卷.doc'),
    ('《毛泽东思想和中国特色社会主义理论体系概论》复习提纲', '.doc'): E('笔记与复习', '毛概_复习提纲.doc', subdir='毛概'),
    ('安徽大学2013年毛概复习资料', '.doc'): E('笔记与复习', '安徽大学2013年毛概复习资料.doc', subdir='毛概'),
    ('安徽大学试卷摸板A卷', '.doc'): E('文书与模板', '安徽大学试卷模板_A卷.doc', subdir='毛概'),
    ('毛概', '.zip'): E('笔记与复习', '毛概资料合集.zip', subdir='毛概'),
    ('毛概A卷', '.doc'): E('试卷', '毛概_A卷_试卷.doc', subdir='毛概', key='毛概||||A卷'),
    ('毛概B卷', '.doc'): E('试卷', '毛概_B卷_试卷.doc', subdir='毛概', key='毛概||||B卷'),
    ('毛概征文', '.docx'): E('作业与实验', '毛概征文.docx', subdir='毛概'),
    ('毛概期末考试试题及答案(1)', '.doc'): E('试卷', '毛概_期末_试卷及答案.doc', '', '期末', '', '毛概', '毛概|||期末|', 'REL:毛概/毛概期末考试试题及答案.doc'),
    ('毛概期末考试试题及答案', '.doc'): E('试卷', '毛概_期末_试卷及答案.doc', '', '期末', '', '毛概', '毛概|||期末|'),
    ('毛邓三A卷答案', '.doc'): E('答案与解析', '毛邓三_A卷_答案.doc', subdir='毛概', key='毛邓三||||A卷'),
    ('毛邓三B卷答案', '.doc'): E('答案与解析', '毛邓三_B卷_答案.doc', subdir='毛概', key='毛邓三||||B卷'),
    ('【分享倌】2023习概提纲', '.pdf'): E('笔记与复习', '习概提纲_2023.pdf', subdir='习概'),
    ('【分享倌】2024 习概提纲', '.pdf'): E('笔记与复习', '习概提纲_2024.pdf', subdir='习概'),
    ('习思想笔记', '.md'): E('笔记与复习', '习思想笔记.md', subdir='习概'),
    ('习概各章小结_2', '.pdf'): E('笔记与复习', '习概各章小结_2.pdf', subdir='习概'),
    ('习概多选题', '.docx'): E('习题与答案', '习概多选题.docx', subdir='习概'),
    ('习近平新时代中国特色社会主义思想概论复习提纲（2023下半年）', '.pdf'): E('笔记与复习', '习近平新时代中国特色社会主义思想概论_复习提纲_2023下半年.pdf', subdir='习概'),
    ('二十大', '.docx'): E('笔记与复习', '二十大.docx', subdir='通用'),
    ('二十大', '.md'): E('笔记与复习', '二十大.md', subdir='通用'),
    ('毛中特随堂考试复习题', '.docx'): E('习题与答案', '毛中特_随堂考试复习题.docx', subdir='毛概'),
    ('毛概2021版8~14章', '.pdf'): E('习题与答案', '毛概2021版_8-14章.pdf', subdir='毛概'),
    ('毛概2021版大题', '.pdf'): E('习题与答案', '毛概2021版_大题.pdf', subdir='毛概'),
    ('毛概2021（前七章）', '.pdf'): E('习题与答案', '毛概2021版_前七章.pdf', subdir='毛概'),
    ('第 三 章  复习题', '.docx'): E('习题与答案', '毛概_第三章复习题.docx', subdir='毛概'),
    ('第 六、七章复习题及答案', '.docx'): E('习题与答案', '毛概_第六七章复习题及答案.docx', subdir='毛概'),
    ('第一章  毛泽东思想及其历史地位', '.docx'): E('习题与答案', '毛概_第一章_毛泽东思想及其历史地位_复习题.docx', subdir='毛概'),
    ('第九章复习题', '.docx'): E('习题与答案', '毛概_第九章复习题.docx', subdir='毛概'),
    ('第二章复习题及答案', '.docx'): E('习题与答案', '毛概_第二章复习题及答案.docx', subdir='毛概'),
    ('第八章复习题', '.docx'): E('习题与答案', '毛概_第八章复习题.docx', subdir='毛概'),
    ('第十章复习题', '.docx'): E('习题与答案', '毛概_第十章复习题.docx', subdir='毛概'),
    ('第四、五章复习题及答案', '.docx'): E('习题与答案', '毛概_第四五章复习题及答案.docx', subdir='毛概'),
    ('1至4章机考复习题', '.docx'): E('习题与答案', '毛概_1至4章机考复习题.docx', subdir='毛概'),
    ('5至7章复习题(1)', '.docx'): E('习题与答案', '毛概_5至7章复习题.docx', subdir='毛概'),
    ('8至14章复习题(1)', '.doc'): E('习题与答案', '毛概_8至14章复习题.doc', subdir='毛概'),
    ('前言选择', '.docx'): E('习题与答案', '毛概_前言选择题.docx', subdir='毛概'),
    ('毛概题库', '.docx'): E('习题与答案', '毛概题库.docx', subdir='毛概'),
    ('逻辑提纲与复习提要·2018版教材', '.pdf'): E('笔记与复习', '毛概_逻辑提纲与复习提要_2018版教材.pdf', subdir='毛概'),
    ('毛概考试题库[最全整理] (1)(1)(1) (1)', '.doc'): E('习题与答案', '毛概考试题库_最全整理_v2.doc', subdir='毛概'),
    ('毛泽东思想和中国特色社会主义理论体系概论_20240623180153', '.pdf'): E('笔记与复习', '毛泽东思想和中国特色社会主义理论体系概论_期末复习.pdf', subdir='毛概'),
    ('（单选题）“新思想”教材配套练习题 导  论-17章', '.docx'): E('习题与答案', '新思想教材配套练习题_单选题_导论-17章.docx', subdir='习概'),
    ('2020.6试卷（修改稿）-邓娟', '.doc'): E('试卷', '2019-2020学年_第二学期_期末_近代史纲要_试卷.doc', '', '期末', '2019-2020', '近代史', '近代史纲要|2019-2020|第二学期|期末|'),
    ('史纲书', '.pdf'): E('教材', '近代史纲要_教材.pdf', subdir='近代史'),
}

MAO_COURSE_TABLE = {
    ('多选题练习题', '.docx'): E('习题与答案', '毛概_多选题练习题.docx'),
    ('最新版毛概考试题库[最全整理]', '.doc'): E('习题与答案', '最新版毛概考试题库_最全整理.doc'),
    ('README', '.md'): E('其他', 'README.md'),
    ('对教学制度的一些思考', '.docx'): E('作业与实验', '对教学制度的一些思考_课程论文.docx'),
    ('毛泽东选集(1-7卷)(6,7静火)', '.pdf'): E('教材', '毛泽东选集_1-7卷.pdf'),
}

MARX_TABLE = {
    ('README', '.md'): E('其他', 'README.md'),
    ('##2024秋季学期-“马克思主义基本原理”期末复习知识点及主要“原理”汇总(页码版）', '.docx'): E(
        '笔记与复习', '2024秋季学期_马原_期末复习知识点及主要原理汇总_页码版.docx'),
    ('马克思主义原理', '.zip'): E('习题与答案', '马原_练习题合集.zip'),
    ('马基-判断题(1)', '.docx'): E('习题与答案', '马基_判断题.docx'),
    ('马基-单选题修改(1)', '.docx'): E('习题与答案', '马基_单选题.docx'),
    ('马基-多选题(1)', '.docx'): E('习题与答案', '马基_多选题.docx'),
}

ELECTIVE_TABLES = {
    '大学化学': {
        ('大化18-19A卷', '.doc'): E('试卷', '2018-2019学年_大化_A卷_试卷.doc', '', '', '2018-2019', '', '大化|2018-2019|||A卷'),
        ('大化18-19A卷答案', '.pdf'): E('答案与解析', '2018-2019学年_大化_A卷_答案.pdf', '', '', '2018-2019', '', '大化|2018-2019|||A卷'),
    },
    '民歌鉴赏': {
        ('民歌鉴赏题库2.0', '.docx'): E('习题与答案', '民歌鉴赏_题库2.0.docx'),
    },
    '知识产权法': {
        ('《知识产权法》课程结课试题', '.md'): E('试卷', '知识产权法_课程结课试题.md'),
        ('《知识产权法》课程结课试题', '.pdf'): E('试卷', '知识产权法_课程结课试题.pdf'),
    },
    '绘画赏析与启智疗愈': {
        ('绘画赏析与启智疗愈期末复习(1)', '.doc'): E('笔记与复习', '绘画赏析与启智疗愈_期末复习.doc'),
        ('说明', '.md'): E('其他', '说明.md'),
    },
    '音乐鉴赏': {
        ('超星-音乐鉴赏题库（自用）', '.docx'): E('习题与答案', '超星_音乐鉴赏题库_自用.docx'),
        ('音乐鉴赏说明', '.md'): E('其他', '音乐鉴赏说明.md'),
    },
}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    inp = json.load(open(IN_PATH, encoding='utf-8'))
    mats = inp['materials']
    by_course_rel = {(m['course'], m['relpath']): m for m in mats}
    assert len(by_course_rel) == len(mats)
    id_by_course_rel = {k: v['id'] for k, v in by_course_rel.items()}

    result = {}
    unmatched = []
    for m in mats:
        course = m['course']
        cat = m['category']
        t = m['title'].strip()
        ext = m['ext']
        rp = m['relpath']
        if cat == '公共课/大学物理' and course == '大学物理':
            v = map_physics_common(m, id_by_course_rel)
        elif course == '大学物理A':
            v = PHY_A_TABLE.get((t, ext))
        elif course == '大学物理实验A':
            v = PHY_LAB_TABLE.get((t, ext))
        elif course == '大学英语':
            v = ENG_TABLE.get((t, ext))
        elif course == '综合英语':
            v = GEN_ENG_TABLE.get((t, ext))
        elif course == '中国近现代史纲要':
            v = E('其他', 'README.md') if t == 'README' and ext == '.md' else None
        elif course == '习近平新时代中国特色社会主义思想概论（上）':
            if re.fullmatch(r'[0-9a-f]{32}', t) and ext == '.jpg':
                v = {'__skip_pic__': True}  # 批量编号处理
            else:
                v = SHEXIANG_UP_TABLE.get((t, ext))
        elif course == '习近平新时代中国特色社会主义思想概论（下）':
            v = SHEXIANG_DOWN_TABLE.get((t, ext))
        elif course == '军事理论':
            v = MILITARY_REL.get(rp) or MILITARY_TABLE.get((t, ext))
        elif course == '思政综合':
            v = ZHENGZONG_TABLE.get((t, ext))
        elif course == '毛泽东思想和中国特色社会主义理论体系概论':
            v = MAO_COURSE_TABLE.get((t, ext))
        elif course == '马克思主义基本原理':
            v = MARX_TABLE.get((t, ext))
        elif cat == '公共课/通识选修':
            v = ELECTIVE_TABLES.get(course, {}).get((t, ext))
        else:
            v = None
        if v is None:
            unmatched.append((m['id'], course, rp, t))
            continue
        # 解析 REL: 形式的 duplicate_of
        if v.get('duplicate_of', '').startswith('REL:'):
            target_rp = v['duplicate_of'][4:]
            v = dict(v)
            v['duplicate_of'] = id_by_course_rel[(course, target_rp)]
        result[m['id']] = v

    # 习思想（上）16 张透题图片统一编号
    pic_mats = [m for m in mats if m['course'] == '习近平新时代中国特色社会主义思想概论（上）'
                and re.fullmatch(r'[0-9a-f]{32}', m['title'].strip()) and m['ext'] == '.jpg']
    pic_mats.sort(key=lambda x: x['relpath'])
    for idx, m in enumerate(pic_mats, 1):
        result[m['id']] = E('习题与答案', f'习概_透题_{idx:02d}.jpg')

    if unmatched:
        print('UNMATCHED', len(unmatched))
        for u in unmatched[:50]:
            print(u)
        raise SystemExit(1)

    # 同一输出路径冲突处理（跳过 duplicate_of）
    def mapped_course(m):
        return COURSE_MAP.get(f"{m['category']}|{m['course']}", m['course'])

    seen = collections.Counter()
    for m in mats:
        v = result[m['id']]
        if v['duplicate_of']:
            continue
        path_key = (mapped_course(m), v['type'], v['volume'], v['period'], v['subdir'], v['name'].lower())
        seen[path_key] += 1
        n = seen[path_key]
        if n > 1:
            base, ext = os.path.splitext(v['name'])
            # 仅当扩展名与 os.path.splitext 一致时按既有 stem 加后缀
            newname = f'{base}_v{n}{ext}'
            while (mapped_course(m), v['type'], v['volume'], v['period'], v['subdir'], newname.lower()) in seen:
                n += 1
                newname = f'{base}_v{n}{ext}'
            v['name'] = newname
            seen[(mapped_course(m), v['type'], v['volume'], v['period'], v['subdir'], newname.lower())] += 1

    out_materials = {m['id']: result[m['id']] for m in mats}
    out = {
        'batch': 'public-general',
        'notes': (
            '大学物理A 并入大学物理（course_map）；大学物理按 上册/下册/通用 拆分 volume，'
            '物理实验资料按课件/作业与实验归置。试卷统一命名为「学年_学期_期中/期末_课程代号_卷型_试卷/答案」，'
            '同考试多版本用 dedupe_key 分组并保留，仅对正文/页面完全一致的高度确定重复标记 duplicate_of。'
            '大学英语保留大学英语与综合英语两门课名，按册别/题型归置；IELTS 听力 mp3 等归其他并在文件名保留 IELTS 主题。'
            '思政综合保持统一课程名，用 subdir 区分 习概/毛概/马原/近代史/军事理论/形势与政策/通用。'
            '通识选修按各小课程与类型整理。'
        ),
        'course_map': COURSE_MAP,
        'materials': out_materials,
    }
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    json.dump(out, open(OUT_PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('written', OUT_PATH, 'count', len(out_materials))
    # 统计
    tc = collections.Counter(v['type'] for v in out_materials.values())
    print('types', dict(tc))
    print('dups', [(k, v['duplicate_of']) for k, v in out_materials.items() if v['duplicate_of']])
    dk = collections.defaultdict(list)
    for mid, v in out_materials.items():
        if v['dedupe_key']:
            dk[v['dedupe_key']].append(mid)
    multi = {k: v for k, v in dk.items() if len(v) > 1}
    print('dedupe_groups>1', len(multi))


if __name__ == '__main__':
    main()
