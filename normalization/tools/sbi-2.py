# -*- coding: utf-8 -*-
"""sbi-2 批次精细化整理映射生成脚本。

读取 normalization/batches_input/sbi-2.json，输出 normalization/batches/sbi-2.json。
只读 raw 中的源文件路径，不修改任何原始文件。
"""
import collections
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INP = os.path.join(ROOT, 'normalization', 'batches_input', 'sbi-2.json')
OUT = os.path.join(ROOT, 'normalization', 'batches', 'sbi-2.json')

BAD_CHARS = set('<>:"/\\|?*')


def base_of(rel):
    return rel.split('/')[-1]


def stem_of(m):
    fn = base_of(m['relpath'])
    ext = m['ext']
    if ext and ext != '(none)':
        return fn[:-len(ext)]
    return fn


def clean_base(s):
    s = s.strip()
    s = s.replace('：', '_').replace('、', '_')
    s = re.sub(r'\s+-\s+', '_', s)
    s = re.sub(r'\s+', '_', s)
    for ch in BAD_CHARS:
        s = s.replace(ch, '_')
    s = re.sub(r'_+', '_', s)
    return s.strip('._ ')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    inp = json.load(open(INP, encoding='utf-8'))
    materials = inp['materials']
    out = {}
    seen = collections.defaultdict(list)

    def put(m, type_, base=None, name=None, subdir='', period='', year='',
            volume='', dedupe_key='', duplicate_of=''):
        if name is None:
            ext = m['ext']
            b = clean_base(base)
            if ext and ext != '(none)':
                e = ext.lower()
                if b.lower().endswith(e):
                    name = b
                else:
                    name = b + e
            else:
                name = b
        # validate
        assert name and name.strip() == name, (m['id'], name)
        assert not any(c in name for c in BAD_CHARS), (m['id'], name)
        assert not name.endswith('.') and not name.startswith('.'), (m['id'], name)
        ext = m['ext']
        if ext and ext != '(none)':
            assert name.lower().endswith(ext.lower()), (m['id'], name, ext)
        for k in (volume, period):
            assert isinstance(k, str) and not any(c in k for c in BAD_CHARS), (m['id'], k)
        assert isinstance(subdir, str) and not any(c in subdir for c in '<>:"\\|?*'), (m['id'], subdir)
        assert '..' not in subdir.split('/') and not subdir.startswith('/'), (m['id'], subdir)
        rec = {
            'type': type_, 'volume': volume, 'period': period, 'year': year,
            'subdir': subdir, 'name': name, 'dedupe_key': dedupe_key,
            'duplicate_of': duplicate_of,
        }
        out[m['id']] = rec
        seen[(m['course'], type_, volume, period, subdir, name.lower())].append(m['relpath'])

    def other_readme(m):
        put(m, '其他', name='课程说明.md', subdir='')

    # ------------------------------------------------------------------
    # MATLAB应用统计版
    # ------------------------------------------------------------------
    def handle_matlab(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        mm = re.match(r'Chapter\s+(\d+)\s+(.+)$', stem)
        if mm:
            base = f'Chapter_{int(mm.group(1)):02d}_{clean_base(mm.group(2))}'
            return put(m, '课件', base=base)
        put(m, '课件', base=clean_base(stem))

    # ------------------------------------------------------------------
    # SJ40102-数学实验设计
    # ------------------------------------------------------------------
    def handle_sj40102(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        if '基于层次分析法' in stem:
            name_base = '基于层次分析法（AHP）的笔记本电脑选购决策模型'
            return put(m, '作业与实验', base=name_base,
                       dedupe_key='SJ40102|AHP|笔记本电脑选购决策模型')
        if stem == 'Introduction to LINGO(1)':
            return put(m, '课件', base='Introduction_to_LINGO_版本2',
                       dedupe_key='SJ40102|课件|Introduction_to_LINGO')
        if stem == 'Introduction to LINGO':
            return put(m, '课件', base='Introduction_to_LINGO',
                       dedupe_key='SJ40102|课件|Introduction_to_LINGO')
        if stem == 'Chapter 1 Foundation of MATLAB (revision)':
            return put(m, '课件', base='Chapter_01_Foundation_of_MATLAB_revision')
        mm = re.match(r'Chapter\s+(\d+)\s+(.+)$', stem)
        if mm:
            return put(m, '课件', base=f'Chapter_{int(mm.group(1)):02d}_{clean_base(mm.group(2))}')
        s = re.sub(r'\s*\(1\)$', '', stem)
        put(m, '课件', base=clean_base(s))

    # ------------------------------------------------------------------
    # SX40001-毕业实习-系统硬件综合实训
    # ------------------------------------------------------------------
    SX_REPORTS = {
        '250915.pdf': ('实验1_运动码表设计_实验报告', 'SX40001|实验1|运动码表设计|实验报告'),
        '匿名文件.pdf': ('实验1_运动码表设计_实验报告_版本2', 'SX40001|实验1|运动码表设计|实验报告'),
        '251020.pdf': ('实验2_MIPS单周期CPU设计_实验报告', 'SX40001|实验2|MIPS单周期CPU设计|实验报告'),
        '251027.pdf': ('实验3_MIPS多周期微程序CPU设计_实验报告', 'SX40001|实验3|MIPS多周期微程序CPU设计|实验报告'),
        '251117.pdf': ('实验4_MIPS多周期硬布线CPU设计_实验报告', 'SX40001|实验4|MIPS多周期硬布线CPU设计|实验报告'),
        '251124.pdf': ('实验5_MIPS单周期24指令+CCAB扩展CPU设计_实验报告', 'SX40001|实验5|MIPS单周期24指令+CCAB扩展CPU设计|实验报告'),
    }
    SX_PPT_NAMES = {
        '1：Tasks and requirements': '1_Tasks_and_requirements',
        '2：Sports watch (digital circuit)': '2_Sports_watch_digital_circuit',
        '3：Single cycle MIPS CPU (8+3 instructions)': '3_Single_cycle_MIPS_CPU_8+3_instructions',
        '4：Multi cycle MIPS CPU (Microprogram Controller)': '4_Multi_cycle_MIPS_CPU_Microprogram_Controller',
        '5：Multi cycle MIPS CPU (Hardwired  Controller，8+3 instructions)': '5_Multi_cycle_MIPS_CPU_Hardwired_Controller_8+3_instructions',
        '6：Single cycle MIPS CPU (24 instructions)': '6_Single_cycle_MIPS_CPU_24_instructions',
        '7：Presentation': '7_Presentation',
        '1、流水线电路设计-刘峰': '1_流水线电路设计-刘峰',
        '汇报': '汇报',
        '第5次实验 MIPS RAM使用说明': '第5次实验_MIPS_RAM使用说明',
    }
    SX_PDF_NAMES = {
        'EduCoder学生使用手册-V2.4.1': 'EduCoder学生使用手册-V2.4.1',
        'logisim器件库使用说明': 'logisim器件库使用说明',
        '单周期硬布线控制器（万能表格法）': '单周期硬布线控制器（万能表格法）',
        '6.1 单周期MIPS CPU数据通路-1': '6.1_单周期MIPS_CPU数据通路-1',
        '6.1 单周期MIPS CPU数据通路-2': '6.1_单周期MIPS_CPU数据通路-2',
        '6.2 多周期MIPS CPU数据通路-1': '6.2_多周期MIPS_CPU数据通路-1',
        '6.2 多周期MIPS CPU数据通路-2': '6.2_多周期MIPS_CPU数据通路-2',
        '6.3单周期MIPS CPU实验(8条指令)': '6.3单周期MIPS_CPU实验(8条指令)',
        '第5次实验 MIPS RAM使用说明': '第5次实验_MIPS_RAM使用说明',
        '实验3任务：单周期24指令硬布线CPU': '实验3任务_单周期24指令硬布线CPU',
    }

    def handle_sx40001(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        fn = base_of(rel)
        stem = stem_of(m)
        parts = rel.split('/')
        if rel.startswith('作业/') and len(parts) >= 2:
            rest = rel[len('作业/'):]
            if '/' in rest:
                subdir = '/'.join(rest.split('/')[:-1])
            else:
                subdir = ''
        elif rel.startswith('通用资料/'):
            rest = rel[len('通用资料/'):]
            if '/' in rest:
                subdir = '/'.join(rest.split('/')[:-1])
            else:
                subdir = ''
        else:
            subdir = ''

        # experiment reports
        if fn in SX_REPORTS:
            base, dk = SX_REPORTS[fn]
            return put(m, '作业与实验', base=base, subdir=subdir, dedupe_key=dk)
        # report template duplicates across experiments
        if fn == '组成原理实验报告模板.docx':
            return put(m, '作业与实验', base='组成原理实验报告模板', subdir=subdir,
                       dedupe_key='SX40001|实验报告模板')
        if fn == 'CCAB输出汇总.docx':
            return put(m, '作业与实验', base='CCAB输出汇总', subdir=subdir)
        if fn == '元件中英文对照表格.docx':
            return put(m, '课件', base='元件中英文对照表格', subdir=subdir)
        # pptx slides
        if m['ext'] == '.pptx':
            base = SX_PPT_NAMES.get(stem) or clean_base(stem)
            return put(m, '课件', base=base, subdir=subdir)
        # remaining pdfs are lecture/guide slides
        if m['ext'] == '.pdf':
            base = SX_PDF_NAMES.get(stem) or clean_base(stem)
            return put(m, '课件', base=base, subdir=subdir)
        # data / engineering files
        dk = ''
        base = clean_base(stem)
        if stem == '250915（2）':
            base = '250915_版本2'
            dk = 'SX40001|实验1|250915表格'
        elif stem == '250915' and m['ext'] == '.xlsx':
            dk = 'SX40001|实验1|250915表格'
        elif stem == '251020' and m['ext'] == '.circ':
            dk = 'SX40001|251020|circ'
        elif stem == 'sort' and m['ext'] == '.asm':
            dk = 'SX40001|sort|asm'
        elif stem == '251123' and m['ext'] == '.circ':
            dk = 'SX40001|251123|circ'
        elif stem == '同步时序电路状态转换表2019-10-27':
            dk = 'SX40001|同步时序电路状态转换表'
        elif stem.startswith('第2次试验资料'):
            base = '第2次试验资料_单周期8+3_CPU'
        elif stem == '微指令自动生成(2019-4-22)':
            base = '微指令自动生成_2019-4-22'
        elif stem == '微程序地址转移逻辑自动生成(2019-10-29)':
            base = '微程序地址转移逻辑自动生成_2019-10-29'
        elif stem == '硬布线控制器状态转换逻辑自动生成(2019-10-29)':
            base = '硬布线控制器状态转换逻辑自动生成_2019-10-29'
        put(m, '代码与项目', base=base, subdir=subdir, dedupe_key=dk)

    # ------------------------------------------------------------------
    # TX43405-社会心理学导论
    # ------------------------------------------------------------------
    def handle_tx43405(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        if stem == '开放性试题':
            return put(m, '习题与答案', base='社会心理学_开放性试题')
        if stem == 'Noise':
            return put(m, '习题与答案', base='社会心理学_开放性试题_参考答案')
        if stem == '社会心理学':
            return put(m, '作业与实验', base='社会心理学_课程论文')
        put(m, '其他', base=clean_base(stem))

    # ------------------------------------------------------------------
    # TX48402-大学艺术
    # ------------------------------------------------------------------
    def handle_tx48402(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        put(m, '课件', base=clean_base(stem_of(m)))

    # ------------------------------------------------------------------
    # YJ40101-应用微积分I
    # ------------------------------------------------------------------
    def handle_yj40101(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        if rel.startswith('Practice/'):
            if stem.startswith('Complete Solutions Manual'):
                return put(m, '教材', base='Single_Variable_Calculus_Early_Transcendentals_7th_Edition_Stewart_Solutions_Manual')
            if '练习册答案' in stem:
                return put(m, '习题与答案', base='微积分I练习册_答案')
            return put(m, '习题与答案', base=clean_base(stem))
        if rel.startswith('试卷/') or rel == '通用资料/Applied Calculus I (B).pdf':
            if stem.startswith('历年期中'):
                return put(m, '试卷', base='2022-2023学年_第一学期_期中_YJ40101_试卷',
                           period='期中', year='2022-2023',
                           dedupe_key='YJ40101|2022-2023|第一学期|期中|')
            if stem.startswith('Applied Calculus I 期末试卷'):
                return put(m, '试卷', base='2022-2023学年_第一学期_期末_YJ40101_试卷',
                           period='期末', year='2022-2023',
                           dedupe_key='YJ40101|2022-2023|第一学期|期末|')
            if stem.startswith('Applied Calculus I (B)'):
                return put(m, '试卷', base='2020-2021学年_第一学期_期末_YJ40101_B卷_试卷',
                           period='期末', year='2020-2021',
                           dedupe_key='YJ40101|2020-2021|第一学期|期末|B卷')
            if stem.startswith('数学石溪期中模拟'):
                if stem.endswith('1(1)'):
                    base = 'YJ40101_期中模拟卷1_版本1'
                else:
                    base = 'YJ40101_期中模拟卷1_版本2'
                return put(m, '试卷', base=base, period='模拟',
                           dedupe_key='YJ40101|||模拟|期中模拟卷1')
            if stem == '石溪模拟卷1':
                return put(m, '试卷', base='YJ40101_石溪模拟卷1', period='模拟',
                           dedupe_key='YJ40101|||模拟|石溪模拟卷1')
            return put(m, '试卷', base=clean_base(stem))
        put(m, '课件', base=clean_base(stem))

    # ------------------------------------------------------------------
    # YJ40102-应用微积分II
    # ------------------------------------------------------------------
    def handle_yj40102(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        if rel.startswith('Practice/'):
            if '练习册答案' in stem:
                return put(m, '习题与答案', base='应用微积分II练习册_答案')
            return put(m, '习题与答案', base=clean_base(stem))
        if rel.startswith('试卷/'):
            if stem.startswith('Applied Calculus II  期末试卷') or stem.startswith('Applied Calculus II 期末试卷'):
                return put(m, '试卷', base='2020-2021学年_第一学期_期末_YJ40102_试卷',
                           period='期末', year='2020-2021',
                           dedupe_key='YJ40102|2020-2021|第一学期|期末|')
            if stem.startswith('Applied Calculus II midterm exam'):
                return put(m, '试卷', base='2022-2023学年_第一学期_期中_YJ40102_试卷',
                           period='期中', year='2022-2023',
                           dedupe_key='YJ40102|2022-2023|第一学期|期中|')
            if stem.startswith('midterm test(II)'):
                return put(m, '试卷', base='YJ40102_期中测试II_试卷', period='期中',
                           dedupe_key='YJ40102|||期中|测试II')
            if stem == '微2期末试卷':
                return put(m, '试卷', base='2022-2023学年_第一学期_期末_YJ40102_A卷_试卷',
                           period='期末', year='2022-2023',
                           dedupe_key='YJ40102|2022-2023|第一学期|期末|A卷')
            return put(m, '试卷', base=clean_base(stem))
        put(m, '课件', base=clean_base(stem))

    # ------------------------------------------------------------------
    # YJ40105-应用线性代数
    # ------------------------------------------------------------------
    def handle_yj40105(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        if rel == '通用资料/Linear Algebra(Spring 2025)/README.md':
            return put(m, '其他', name='说明.md', subdir='Linear_Algebra_Spring_2025')
        if rel.startswith('Practice/'):
            if stem == '答案of Strang':
                return put(m, '习题与答案', base='线代Strang_答案')
            return put(m, '习题与答案', base=clean_base(stem))
        if rel.startswith('通用资料/Linear Algebra(Spring 2025)/'):
            return put(m, '课件', base=stem, subdir='Linear_Algebra_Spring_2025')
        if stem in ('线代Strang', '线代Tucker'):
            return put(m, '教材', base=stem)
        s = re.sub(r'\s+$', '', stem)
        s = s.replace('Chapter', 'Chapter').replace('chapter', 'Chapter')
        put(m, '课件', base=clean_base(s))

    # ------------------------------------------------------------------
    # YJ40106-高阶概率论
    # ------------------------------------------------------------------
    def handle_yj40106(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        if rel.startswith('通用资料/AMS归档/作业/'):
            if stem == '高阶概率论期中':
                return put(m, '试卷', base='2023-2024学年_第二学期_期中_YJ40106_试卷',
                           period='期中', year='2023-2024',
                           dedupe_key='YJ40106|2023-2024|第二学期|期中|')
            return put(m, '习题与答案', base=clean_base(stem))
        if rel.startswith('通用资料/AMS归档/考试大纲/'):
            sub = rel.split('/')[-2]
            # 已按原文件名排序编号由外层统一处理（下面使用序号表）
            put(m, '笔记与复习', base='考试大纲', subdir=sub)
            return
        if rel.startswith('通用资料/AMS归档/课件/'):
            if stem.startswith('概率论基础教程'):
                return put(m, '教材', base='概率论基础教程_SHELDON_M_ROSS')
            return put(m, '课件', base=clean_base(stem))
        put(m, '其他', base=clean_base(stem))

    # 高阶概率论考试大纲图片按原名排序后编号（在循环后补充重命名）
    def assign_numbers(ms, course, prefix_func, only_subdir=None):
        # 用于将同一批图片改为 考试大纲_01.jpg ...
        groups = collections.defaultdict(list)
        for m in ms:
            if only_subdir and only_subdir not in m['relpath']:
                continue
            key = '/'.join(m['relpath'].split('/')[:-1])
            groups[key].append(m)
        for key, lst in groups.items():
            for i, m in enumerate(sorted(lst, key=lambda x: x['relpath'].split('/')[-1]), 1):
                rec = out[m['id']]
                rec['name'] = f'{prefix_func(key)}_{i:02d}{m["ext"]}'

    # ------------------------------------------------------------------
    # YJ40107-应用代数学
    # ------------------------------------------------------------------
    def handle_yj40107(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        if rel.startswith('通用资料/AMS归档/作业/'):
            if stem == 'Applied_Algebra_2025':
                return put(m, '试卷', base='2024-2025学年_第二学期_期中_YJ40107_期中1_试卷',
                           period='期中', year='2024-2025',
                           dedupe_key='YJ40107|2024-2025|第二学期|期中|期中1')
            if stem == 'Applied_Algebra_2025(1)':
                return put(m, '试卷', base='2024-2025学年_第二学期_期中_YJ40107_期中2_试卷',
                           period='期中', year='2024-2025',
                           dedupe_key='YJ40107|2024-2025|第二学期|期中|期中2')
            if stem == 'Midterm solution':
                return put(m, '试卷', base='2025-2026学年_第二学期_期中_YJ40107_试卷及答案',
                           period='期中', year='2025-2026',
                           dedupe_key='YJ40107|2025-2026|第二学期|期中|')
            s = re.sub(r'\(1\)$', '', stem).strip()
            s = s.replace('Exericse', 'Exercise')
            mm = re.match(r'Exercise[- ]?(\d+)\s+solution$', s, re.I)
            if mm:
                n = int(mm.group(1))
                return put(m, '习题与答案', base=f'Exercise_{n:02d}_答案',
                           dedupe_key=f'YJ40107|Exercise|{n:02d}')
            mm = re.match(r'exercise\s+sheet\s+(\d+)$', s, re.I)
            if mm:
                n = int(mm.group(1))
                return put(m, '习题与答案', base=f'Exercise_Sheet_{n:02d}',
                           dedupe_key=f'YJ40107|Exercise|{n:02d}')
            return put(m, '习题与答案', base=clean_base(stem))
        if rel.startswith('通用资料/AMS归档/课件/'):
            if stem in ('Final review', 'review chapter 1'):
                return put(m, '笔记与复习', base=clean_base(stem))
            if stem == 'Numbers, Groups and Codes':
                return put(m, '教材', base='Numbers_Groups_and_Codes')
            if stem == 'lecture 10 (updated)(1)':
                return put(m, '课件', base='lecture_10_更新版',
                           dedupe_key='YJ40107|课件|lecture10')
            if stem == 'lecture 10':
                return put(m, '课件', base='lecture_10',
                           dedupe_key='YJ40107|课件|lecture10')
            if stem == 'week 8 (updated)(1)':
                return put(m, '课件', base='week_8_更新版',
                           dedupe_key='YJ40107|课件|week8')
            if stem == 'week 8':
                return put(m, '课件', base='week_8',
                           dedupe_key='YJ40107|课件|week8')
            s = re.sub(r'\(1\)$', '', stem)
            if s == 'week7_updated':
                s = 'week_07_更新版'
            else:
                s = clean_base(s)
            return put(m, '课件', base=s)
        put(m, '其他', base=clean_base(stem))

    # ------------------------------------------------------------------
    # README-only courses
    # ------------------------------------------------------------------
    def handle_readme_only(m):
        if m['relpath'] == 'README.md':
            return other_readme(m)
        put(m, '其他', base=clean_base(stem_of(m)))

    # ------------------------------------------------------------------
    # YJ40202-面向对象编程概论
    # ------------------------------------------------------------------
    def handle_yj40202(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        if rel.startswith('Practice/Exercise/'):
            return put(m, '代码与项目', base=stem, subdir='Practice/Exercise')
        if rel.startswith('作业/Homework/'):
            if m['ext'] == '.java':
                return put(m, '代码与项目', base=stem, subdir='Homework')
            b = 'HWa02_UML' if stem == 'HWa02UML' else stem.replace(' ', '_')
            return put(m, '作业与实验', base=b, subdir='Homework')
        if rel.startswith('试卷/FinalExam2022/'):
            if stem == '2022 FE A':
                return put(m, '试卷', base='2022_期末_YJ40202_A卷_试卷',
                           period='期末', year='2022',
                           dedupe_key='YJ40202|2022||期末|A卷')
            if stem == '2022 FE B':
                return put(m, '试卷', base='2022_期末_YJ40202_B卷_试卷',
                           period='期末', year='2022',
                           dedupe_key='YJ40202|2022||期末|B卷')
            if stem == 'midterm_update':
                return put(m, '试卷', base='2022_期中_YJ40202_试卷_更新版',
                           period='期中', year='2022',
                           dedupe_key='YJ40202|2022||期中|')
            return put(m, '试卷', base=clean_base(stem))
        if rel.startswith('通用资料/Eclipse/'):
            return put(m, '课件', base=stem, subdir='Eclipse')
        if rel.startswith('通用资料/AMS归档/'):
            if stem.startswith('Lecture'):
                s = re.sub(r'\(1\)$', '', stem)
                s = re.sub(r' 1$', '', s)
                return put(m, '课件', base=clean_base(s))
            if stem.startswith('Abstract_Classes_Notes'):
                return put(m, '笔记与复习', base=stem)
            if stem.startswith('CSE 114 Chapter'):
                return put(m, '笔记与复习', base='CSE114_Chapter_9_to_12_Keywords')
            if stem == 'Midterm 1 Review':
                return put(m, '笔记与复习', base='Midterm_1_Review')
            if stem == '20251221 Practice Questions':
                return put(m, '习题与答案', base='Practice_Questions_20251221')
            if stem == 'FinalPractice':
                return put(m, '习题与答案', base='Final_Practice',
                           dedupe_key='YJ40202|FinalPractice')
            if stem == 'FinalPracticeSolutions':
                return put(m, '习题与答案', base='Final_Practice_Solutions',
                           dedupe_key='YJ40202|FinalPractice')
            if stem.startswith('Homework') and 'Fall2025' in stem:
                return put(m, '习题与答案', base=stem)
            if stem == 'Midterm1Practice':
                return put(m, '习题与答案', base='Midterm1Practice')
            if stem.startswith('SBIAHU CSE 114'):
                return put(m, '习题与答案', base='SBIAHU_CSE114_Fall2025_Quiz_2_Class_2_Solution')
            return put(m, '课件', base=clean_base(stem))
        if rel.startswith('通用资料/'):
            return put(m, '课件', base=clean_base(stem))
        put(m, '其他', base=clean_base(stem))

    # ------------------------------------------------------------------
    # YJ40206-数据库设计与实践
    # ------------------------------------------------------------------
    def handle_yj40206(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        if rel == '通用资料/数据库.md':
            return put(m, '笔记与复习', base='数据库课程重要知识点整理',
                       dedupe_key='YJ40206|复习整理')
        if rel.startswith('通用资料/教材/'):
            return put(m, '教材', base=clean_base(stem))
        if rel.startswith('通用资料/其他资料/'):
            if stem == 'README':
                return put(m, '作业与实验', base='NYC_Collision_Project_Query_Performance_Report',
                           subdir='其他资料')
            if stem.startswith('ISE305 Homework'):
                return put(m, '习题与答案', base=clean_base(stem), subdir='其他资料')
            return put(m, '代码与项目', base=clean_base(stem), subdir='其他资料')
        if rel.startswith('复习资料/'):
            if stem == '复习整理En':
                return put(m, '笔记与复习', base='复习整理En',
                           dedupe_key='YJ40206|复习整理')
            return put(m, '笔记与复习', base=clean_base(stem))
        if rel.startswith('作业/'):
            if rel == '作业/AAA_ISE305 Final Project Specifications.pdf':
                return put(m, '作业与实验', base='AAA_ISE305_Final_Project_Specifications')
            if rel == '作业/L09-Project305.pdf':
                return put(m, '作业与实验', base='L09-Project305')
            if rel.startswith('作业/大作业_project_steamGameLibDB/'):
                sub = '大作业_project_steamGameLibDB'
                if m['ext'] in ('.accdb', '.xlsx', '.zip'):
                    return put(m, '代码与项目', base=clean_base(stem), subdir=sub)
                b = clean_base(stem)
                if stem.startswith('SampleProject'):
                    b = re.sub(r'_\(\d+\)$', '', b)
                    b = re.sub(r'_\d+$', '', b)
                return put(m, '作业与实验', base=b, subdir=sub)
            return put(m, '作业与实验', base=clean_base(stem))
        if rel.startswith('通用资料/'):
            if stem.startswith('Presentation Feedback'):
                return put(m, '其他', base='Presentation_Feedback_From_Ahmad_Esmaili')
            if stem.startswith('Management+Information'):
                return put(m, '教材', base='Management_Information_Systems_Managing_the_Digital_Firm_Global_Edition_17ed')
            return put(m, '课件', base=clean_base(stem))
        put(m, '其他', base=clean_base(stem))

    # ------------------------------------------------------------------
    # YJ40207-信息管理
    # ------------------------------------------------------------------
    def handle_yj40207(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        if rel.startswith('作业/'):
            return put(m, '作业与实验', base=clean_base(stem))
        if rel.startswith('复习资料/'):
            return put(m, '笔记与复习', base='期中复习_浓缩资料')
        if rel.startswith('试卷/24midterm/'):
            page = stem
            put(m, '试卷', base=f'2024_期中_YJ40207_试卷_第{int(page)}页',
                period='期中', year='2024', subdir='24midterm')
            return
        if rel.startswith('试卷/'):
            return put(m, '试卷', base='YJ40207_期中_试卷及答案', period='期中')
        if rel.startswith('通用资料/PPT/'):
            return put(m, '课件', base=clean_base(stem))
        if rel.startswith('通用资料/'):
            if stem.startswith('Management+Information'):
                return put(m, '教材', base='Management_Information_Systems_Managing_the_Digital_Firm_Global_Edition_17ed_Laudon')
            return put(m, '其他', base=clean_base(stem))
        put(m, '其他', base=clean_base(stem))

    # ------------------------------------------------------------------
    # YJ40209-人机交互
    # ------------------------------------------------------------------
    def handle_yj40209(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        if rel.startswith('作业/Assignment/'):
            if stem == 'ass1':
                return put(m, '作业与实验', base='ass1', subdir='Assignment')
            return put(m, '作业与实验', base=clean_base(stem), subdir='Assignment')
        if rel == '作业/HCI Project - May 2026.pdf':
            return put(m, '作业与实验', base='HCI_Project_May_2026')
        if rel.startswith('作业/Project/'):
            return put(m, '作业与实验', base=clean_base(stem), subdir='Project')
        if rel.startswith('复习资料/'):
            return put(m, '笔记与复习', base=clean_base(stem))
        if rel.startswith('通用资料/PPT/'):
            return put(m, '课件', base=clean_base(stem))
        if rel.startswith('通用资料/'):
            if stem.startswith('Interaction Design'):
                return put(m, '教材', base='Interaction_Design_Beyond_Human_Computer_Interaction_6th_Edition')
            if 'Syllabus' in stem:
                return put(m, '其他', base='ISE323_Human_Computer_Interaction_Syllabus')
            # L10 - Prototyping.pdf 与 PPT/L10 - Prototyping v1.pdf 内容相同（仅导出时间不同）
            if stem == 'L10 - Prototyping':
                return put(m, '课件', base='L10_Prototyping',
                           duplicate_of=ID_BY_RELPATH.get('YJ40209-人机交互|通用资料/PPT/L10 - Prototyping v1.pdf', ''))
            return put(m, '课件', base=clean_base(stem))
        put(m, '其他', base=clean_base(stem))

    # ------------------------------------------------------------------
    # YJ40210-用户界面开发
    # ------------------------------------------------------------------
    def handle_yj40210(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        if rel.startswith('Practice/'):
            sub = ''
            if rel.startswith('Practice/Practice02/'):
                sub = 'Practice/Practice02'
            elif rel.startswith('Practice/Practice04/'):
                sub = 'Practice/Practice04'
            elif rel.startswith('Practice/Practice05/'):
                sub = 'Practice/Practice05'
            if rel == 'Practice/Practice02/practice02_IP.pdf':
                return put(m, '习题与答案', base='practice02_IP', subdir=sub)
            if rel == 'Practice/Practice04/practice04_PGCM.pdf':
                return put(m, '习题与答案', base='practice04_PGCM_版本2', subdir=sub,
                           dedupe_key='YJ40210|Practice04|PGCM')
            if rel == 'Practice/practice04_PGCM.pdf':
                return put(m, '习题与答案', base='practice04_PGCM', subdir=sub,
                           dedupe_key='YJ40210|Practice04|PGCM')
            if rel.startswith('Practice/Practice05/'):
                if m['ext'] == '.pdf':
                    return put(m, '课件', base=clean_base(stem), subdir=sub)
                return put(m, '代码与项目', base=clean_base(stem), subdir=sub)
            if rel.startswith('Practice/Practice02/'):
                return put(m, '代码与项目', base=clean_base(stem), subdir=sub)
            return put(m, '习题与答案', base=clean_base(stem))
        if rel.startswith('Quiz/'):
            if stem == 'ISE333_Quiz1_Quiz2_答案解析':
                return put(m, '习题与答案', base='ISE333_Quiz1_Quiz2_答案解析',
                           dedupe_key='YJ40210|Quiz1_Quiz2|解析')
            if rel.startswith('Quiz/output/'):
                return put(m, '习题与答案', base='ISE333_Quiz1_Quiz2_中英双语试题讲解', subdir='Quiz/output',
                           dedupe_key='YJ40210|Quiz1_Quiz2|解析')
            if rel.startswith('Quiz/Quiz1/'):
                if stem.startswith('Quiz1复习'):
                    return put(m, '笔记与复习', base='Quiz1复习_1-3', subdir='Quiz/Quiz1')
                return put(m, '习题与答案', base=clean_base(stem), subdir='Quiz/Quiz1')
            if rel.startswith('Quiz/Quiz2/'):
                return put(m, '习题与答案', base=clean_base(stem), subdir='Quiz/Quiz2')
            return put(m, '习题与答案', base=clean_base(stem))
        if rel.startswith('作业/'):
            if rel == '作业/CourseProject/UID_CourseProject.pdf':
                return put(m, '作业与实验', base='UID_CourseProject', subdir='CourseProject')
            if rel.startswith('作业/CourseProject/submissionForUID/'):
                sub = 'CourseProject/submissionForUID'
                if m['ext'] in ('.m', '.jpg', '.png'):
                    return put(m, '代码与项目', base=clean_base(stem), subdir=sub)
                return put(m, '作业与实验', base=clean_base(stem), subdir=sub)
            return put(m, '作业与实验', base=clean_base(stem))
        if rel.startswith('复习资料/'):
            return put(m, '笔记与复习', base=clean_base(stem))
        if rel.startswith('试卷/'):
            return put(m, '试卷', base='YJ40210_期中_试卷及答案', period='期中')
        if rel.startswith('通用资料/'):
            return put(m, '课件', base=clean_base(stem))
        put(m, '其他', base=clean_base(stem))

    # ------------------------------------------------------------------
    # YJ40211-信息系统中的法律、社会与道德问题
    # ------------------------------------------------------------------
    def handle_yj40211(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        if rel.startswith('作业/Assignment/'):
            return put(m, '作业与实验', base=clean_base(stem), subdir='Assignment')
        if rel.startswith('作业/'):
            return put(m, '作业与实验', base=clean_base(stem))
        if rel.startswith('试卷/'):
            return put(m, '试卷', base='2025-2026学年_第二学期_期中_YJ40211_样卷_试卷',
                       period='期中', year='2025-2026',
                       dedupe_key='YJ40211|2025-2026|第二学期|期中|样卷')
        if rel.startswith('通用资料/Final_Proj/outputs/'):
            return put(m, '作业与实验', base=clean_base(stem), subdir='Final_Proj/outputs',
                       dedupe_key='YJ40211|Final_Proj|中文使用说明' if '中文使用说明' in stem else '')
        if rel.startswith('通用资料/Final_Proj/'):
            return put(m, '作业与实验', base=clean_base(stem), subdir='Final_Proj')
        if rel.startswith('通用资料/courseware/'):
            return put(m, '课件', base=clean_base(stem))
        if rel.startswith('通用资料/'):
            if stem.startswith('A-Gift-of-Fire'):
                return put(m, '教材', base='A_Gift_of_Fire_4th_Edition')
            if stem.startswith('L00_CourseInformation'):
                return put(m, '其他', base='L00_CourseInformation')
            return put(m, '课件', base=clean_base(stem))
        put(m, '其他', base=clean_base(stem))

    # ------------------------------------------------------------------
    # YJ40212-计算机安全基础
    # ------------------------------------------------------------------
    def handle_yj40212(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        if rel.startswith('Practice/') or rel.startswith('Quiz/'):
            return put(m, '习题与答案', base=clean_base(stem))
        if rel.startswith('作业/Assignment/'):
            rest = rel[len('作业/Assignment/'):]
            parts = rest.split('/')
            if len(parts) == 1:
                # SeedLabs Virtual Machine Setup Manual 1.pdf
                return put(m, '作业与实验', base='SeedLabs_Virtual_Machine_Setup_Manual')
            folder = parts[0]
            sub_rest = parts[1:]
            if folder == 'Homework 1 MD5 Collision Attack Lab':
                return put(m, '作业与实验', base='Homework_1_Template',
                           subdir='Homework1_MD5_Collision_Lab',
                           dedupe_key='YJ40212|Homework1|Template')
            hw = folder  # Homework1..Homework7
            if len(sub_rest) == 1:
                fn = sub_rest[0]
                if fn.startswith('Midterm Exam Preparation Guide'):
                    return put(m, '笔记与复习', base='Midterm_Exam_Preparation_Guide', subdir=hw)
                if m['ext'] in ('.docx', '.pdf'):
                    b = clean_base(stem)
                    if hw == 'Homework1' and b == 'Readme':
                        b = 'Homework_1_Readme'
                    b = re.sub(r'^(Homework_\d+_(?:Readme|Template))_\d+$', r'\1', b)
                    dk = ''
                    if m['ext'] in ('.docx', '.pdf') and re.match(r'Homework_\d+_Template$', b):
                        dk = f'YJ40212|{hw}|Template'
                    if hw == 'Homework1' and b == 'Homework_1_Template':
                        dk = 'YJ40212|Homework1|Template'
                    return put(m, '作业与实验', base=b, subdir=hw, dedupe_key=dk)
                # zip / tar / scripts
                return put(m, '代码与项目', base=clean_base(stem), subdir=hw)
            else:
                # nested project labs / outputs
                sub = '/'.join([hw] + sub_rest[:-1])
                return put(m, '代码与项目', base=clean_base(stem), subdir=sub)
        if rel.startswith('复习资料/doc/'):
            if m['ext'] == '.docx':
                return put(m, '笔记与复习', base=clean_base(stem))
            return put(m, '代码与项目', base=clean_base(stem), subdir='doc')
        if rel.startswith('通用资料/PPT/'):
            return put(m, '课件', base=clean_base(stem))
        if rel.startswith('通用资料/'):
            if 'Principles of Computer Security' in stem:
                return put(m, '教材', base='Principles_of_Computer_Security_CompTIA_Security_and_Beyond_5th_Edition')
            if stem.startswith('Syllabus'):
                return put(m, '其他', base='Syllabus_Spring_2026-331')
            return put(m, '课件', base=clean_base(stem))
        put(m, '其他', base=clean_base(stem))

    # ------------------------------------------------------------------
    # YJ40603-经济学概论
    # ------------------------------------------------------------------
    ECO_NOTES = {
        '第一章：绪论': ('第一章_绪论', '第一章'),
        '第一章：绪论': ('第一章_绪论', '第一章'),
        '第二章：需求与供给理论': ('第二章_需求与供给理论', '第二章'),
        '第三章：消费者选择理论': ('第三章_消费者选择理论', '第三章'),
        '第四章    生产理论与分析': ('第四章_生产理论与分析', '第四章'),
        '第五章 成本理论与分析': ('第五章_成本理论与分析', '第五章'),
        '第六章：完全竞争和垄断': ('第六章_完全竞争和垄断', '第六章'),
        'Unit 6 完全竞争和垄断': ('Unit_6_完全竞争和垄断', '第六章'),
        '第七章：垄断性竞争、寡头垄断与进入障碍': ('第七章_垄断性竞争、寡头垄断与进入障碍', '第七章'),
        '第八章：一国收入的衡量': ('第八章_一国收入的衡量', '第八章'),
        '第九章：生活费用的衡量': ('第九章_生活费用的衡量', '第九章'),
        '第十章：生产与增长': ('第十章_生产与增长', '第十章'),
        '第十一章：储蓄、投资和金融体系': ('第十一章_储蓄、投资和金融体系', '第十一章'),
        '第十二章：基本金融工具': ('第十二章_基本金融工具', '第十二章'),
        '第十三章：失业 (Unemployment)': ('第十三章_失业_Unemployment', '第十三章'),
        '第十四章：货币制度 (The Monetary System)': ('第十四章_货币制度_The_Monetary_System', '第十四章'),
        '第十五章：货币增长与通货膨胀': ('第十五章_货币增长与通货膨胀', '第十五章'),
        '第十六章：开放经济的宏观经济学：基本概念': ('第十六章_开放经济的宏观经济学_基本概念', '第十六章'),
        '第十七章_开放经济宏观经济理论_复习资料': ('第十七章_开放经济宏观经济理论_复习资料', '第十七章'),
        '第十八章 总需求与总供给': ('第十八章_总需求与总供给', '第十八章'),
        '名词概念': ('名词概念', '名词概念'),
    }
    ECO_SLIDES = {
        '第一章 绪论（新）': '第一章_绪论_课件',
        '第二章 需求与供给理论': '第二章_需求与供给理论_课件',
        '第三章 消费者选择理论(1)': '第三章_消费者选择理论_课件',
        '第四章 生产理论与分析（新）': '第四章_生产理论与分析_课件',
        '第五章 成本理论与分析（新）': '第五章_成本理论与分析_课件',
        '第六章 完全竞争和垄断（新）': '第六章_完全竞争和垄断_课件',
        '第七章 垄断性竞争、寡头垄断与进入障碍': '第七章_垄断性竞争、寡头垄断与进入障碍_课件',
        '第八章 一国收入的衡量': '第八章_一国收入的衡量_课件',
        '第九章 生活费用的衡量': '第九章_生活费用的衡量_课件',
        '第十章 生产与增长': '第十章_生产与增长_课件',
        '第十一章 储蓄、投资和金融体系': '第十一章_储蓄、投资和金融体系_课件',
        '第十二章 基本金融工具': '第十二章_基本金融工具_课件',
        '第十三章 失业': '第十三章_失业_课件',
        '第十四章 货币制度': '第十四章_货币制度_课件',
        '第十五章 货币增长与通货膨胀': '第十五章_货币增长与通货膨胀_课件',
        '第十六章 开放经济的宏观经济学：基本概念': '第十六章_开放经济的宏观经济学_基本概念_课件',
        '第十七章 开放经济的宏观经济理论': '第十七章_开放经济的宏观经济理论_课件',
        '第十八章 总需求与总供给': '第十八章_总需求与总供给_课件',
        '第十九章 货币政策和财政政策对总需求的影响': '第十九章_货币政策和财政政策对总需求的影响_课件',
    }

    def handle_yj40603(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        if '/笔记/' in rel:
            base, ch = ECO_NOTES.get(stem, (clean_base(stem), stem))
            dk = f'YJ40603|笔记|{ch}' if ch in [f'第{n}章' for n in '一二三四五六七八九十'] or ch == '第六章' else ''
            # use key only when multiple formats/versions exist
            if stem in ECO_NOTES and stem != '名词概念':
                dk = f'YJ40603|笔记|{ch}'
            return put(m, '笔记与复习', base=base, dedupe_key=dk)
        if '/课件/' in rel:
            return put(m, '课件', base=ECO_SLIDES.get(stem, clean_base(stem)))
        if '/作业/' in rel:
            return put(m, '习题与答案', base=clean_base(stem))
        if rel.startswith('通用资料/AMS归档/') and m['ext'] == '.pdf':
            if stem == '微观经济学':
                return put(m, '笔记与复习', base='微观经济学_复习要点')
            return put(m, '课件', base=clean_base(stem))
        put(m, '其他', base=clean_base(stem))

    # ------------------------------------------------------------------
    # ZH40204-计算机图形学
    # ------------------------------------------------------------------
    def handle_zh40204(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        if rel.startswith('作业/HW/'):
            if stem == 'ch4 & ch5 作业':
                base = 'ch4_ch5_作业'
            elif stem == '部分作业参考答案-1':
                base = '部分作业参考答案'
            else:
                base = clean_base(stem)
            return put(m, '习题与答案', base=base, subdir='HW')
        if rel.startswith('作业/实验一/'):
            if m['ext'] == '.docx':
                return put(m, '作业与实验', base='实验一_实验报告', subdir='实验一')
            if stem == 'experiment1':
                return put(m, '代码与项目', base='experiment1', subdir='实验一',
                           dedupe_key='ZH40204|实验一|代码')
            if stem == 'liao_experiment1':
                return put(m, '代码与项目', base='experiment1_版本2', subdir='实验一',
                           dedupe_key='ZH40204|实验一|代码')
            if stem == 'experiment1_result':
                return put(m, '代码与项目', base='experiment1_result', subdir='实验一')
            if stem == 'liao_experiment1_result':
                return put(m, '代码与项目', base='experiment1_版本2_result', subdir='实验一',
                           dedupe_key='ZH40204|实验一|结果图')
            return put(m, '代码与项目', base=clean_base(stem), subdir='实验一')
        if rel.startswith('复习资料/'):
            if stem == '23计算机图形学':
                return put(m, '试卷', base='2023_期末_ZH40204_试卷', period='期末', year='2023',
                           dedupe_key='ZH40204|2023||期末|')
            if '课堂作业' in stem:
                return put(m, '试卷', base='2023_课堂作业与往年考卷', period='其他', year='2023',
                           dedupe_key='ZH40204|2023||其他|课堂作业与往年考卷')
            return put(m, '笔记与复习', base=clean_base(stem))
        if rel.startswith('通用资料/'):
            if stem.startswith('配置VC++'):
                return put(m, '其他', base=stem)
            return put(m, '课件', base=clean_base(stem))
        put(m, '其他', base=clean_base(stem))

    # ------------------------------------------------------------------
    # 常微分方程
    # ------------------------------------------------------------------
    def handle_ode(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        if rel.startswith('通用资料/AMS归档/书本/'):
            s = stem.replace('Ch 1, 2 & 3', 'Ch_1_2_3').replace('Chapter 4 & 5', 'Chapter_4_5')
            return put(m, '教材', base=s)
        # PPT folder
        if stem.startswith('Week 17-5-1-1'):
            return put(m, '课件', base='Week_17-5-1-1')
        if stem.startswith('Week 17-5-2'):
            return put(m, '课件', base='Week_17-5-2')
        if stem.startswith('Week 18 - Power series'):
            return put(m, '课件', base='Week_18_Power_series_Laplace-1')
        if stem.startswith('Week 11 & 12'):
            return put(m, '课件', base='Week_11_12')
        if stem.startswith('Week 4 & 5'):
            return put(m, '课件', base='Week_04_05')
        s0 = re.sub(r'\(\d+\)$', '', stem).strip()
        mm = re.match(r'Week\s+(\d+)\s*-\s*(\d+)', s0)
        if mm:
            return put(m, '课件', base=f'Week_{int(mm.group(1)):02d}_{int(mm.group(2)):02d}')
        mm = re.match(r'Week\s+(\d+)$', s0)
        if mm:
            n = int(mm.group(1))
            return put(m, '课件', base=f'Week_{n:02d}')
        if s0.startswith('4.'):
            return put(m, '课件', base=s0.replace('.', '_', 1).replace(' ', '_'))
        if stem.startswith('4.'):
            return put(m, '课件', base=stem.replace('.', '_', 1).replace(' ', '_'))
        put(m, '课件', base=clean_base(s0))

    # ------------------------------------------------------------------
    # 数学模型及实验
    # ------------------------------------------------------------------
    def handle_mm(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        if m['ext'] in ('.pptx', '.ppt'):
            if stem == 'Python基础 (1)':
                return put(m, '课件', base='Python基础_版本2',
                           dedupe_key='数学模型及实验|课件|Python基础')
            if stem == 'Python基础':
                return put(m, '课件', base='Python基础',
                           dedupe_key='数学模型及实验|课件|Python基础')
            return put(m, '课件', base=clean_base(stem))
        if m['ext'] in ('.csv', '.xlsx'):
            return put(m, '代码与项目', base=clean_base(stem))
        if stem.startswith('实验报告'):
            return put(m, '作业与实验', base=clean_base(stem))
        if stem == '实训任务':
            return put(m, '作业与实验', base='实训任务')
        if stem == '手稿':
            return put(m, '笔记与复习', base='手稿')
        if stem == '工具下载与安装教程':
            return put(m, '其他', base='工具下载与安装教程')
        if stem.startswith('期末实训报告'):
            return put(m, '文书与模板', base='期末实训报告_模板')
        put(m, '其他', base=clean_base(stem))

    # ------------------------------------------------------------------
    # 统计学概论
    # ------------------------------------------------------------------
    def handle_stats(m):
        rel = m['relpath']
        if rel == 'README.md':
            return other_readme(m)
        stem = stem_of(m)
        if m['ext'] == '.r':
            if stem.startswith('第7章'):
                if stem.endswith('(1)'):
                    return put(m, '代码与项目', base='第7章_假设检验与方差分析_版本2',
                               dedupe_key='统计学概论|R代码|第7章')
                return put(m, '代码与项目', base='第7章_假设检验与方差分析',
                           dedupe_key='统计学概论|R代码|第7章')
            if stem == '第4章数据结构与运算':
                return put(m, '代码与项目', base='第4章_数据结构与运算')
            return put(m, '代码与项目', base=clean_base(stem))
        if m['ext'] == '.txt':
            if stem == '抛掷10 次硬币':
                return put(m, '代码与项目', base='抛掷10次硬币')
            return put(m, '代码与项目', base=clean_base(stem))
        if m['ext'] == '.pdf':
            if stem == '第2章 概率统计基础1 (1)':
                return put(m, '课件', base='第2章_概率统计基础1_20260305',
                           dedupe_key='统计学概论|课件|第2章_概率统计基础1')
            if stem == '第2章 概率统计基础1':
                return put(m, '课件', base='第2章_概率统计基础1_20260318',
                           dedupe_key='统计学概论|课件|第2章_概率统计基础1')
            if stem == '第4章 数据结构与运算 (1)':
                return put(m, '课件', base='第4章_数据结构与运算_20260409',
                           dedupe_key='统计学概论|课件|第4章_数据结构与运算')
            if stem == '第4章 数据结构与运算':
                return put(m, '课件', base='第4章_数据结构与运算_20260402',
                           dedupe_key='统计学概论|课件|第4章_数据结构与运算')
            if stem == '第7章 假设检验与方差分析 (1)':
                return put(m, '课件', base='第7章_假设检验与方差分析_20260428',
                           dedupe_key='统计学概论|课件|第7章_假设检验与方差分析')
            if stem == '第7章 假设检验与方差分析 (2)':
                return put(m, '课件', base='第7章_假设检验与方差分析_20260510',
                           dedupe_key='统计学概论|课件|第7章_假设检验与方差分析')
            if stem == '第7章 假设检验与方差分析':
                return put(m, '课件', base='第7章_假设检验与方差分析_20260519',
                           dedupe_key='统计学概论|课件|第7章_假设检验与方差分析')
            return put(m, '课件', base=clean_base(stem))
        put(m, '其他', base=clean_base(stem))

    # ------------------------------------------------------------------
    # 说明与课程评价
    # ------------------------------------------------------------------
    def handle_meta(m):
        rel = m['relpath']
        if rel == 'docs/transfer/README.md':
            return put(m, '文书与模板', base='转学学分兑换与成绩要求', subdir='transfer')
        if rel == 'docs/收录内容.md':
            return put(m, '其他', base='收录内容')
        if rel == 'docs/课程评价/AMS-大二下.md':
            return put(m, '经验与攻略', base='AMS-大二下', subdir='课程评价')
        if rel == 'docs/课程评价/AMS-选修课.md':
            return put(m, '经验与攻略', base='AMS-选修课', subdir='课程评价')
        put(m, '其他', base=clean_base(stem_of(m)))

    handlers = {
        'MATLAB应用统计版': handle_matlab,
        'SJ40102-数学实验设计': handle_sj40102,
        'SX40001-毕业实习-系统硬件综合实训': handle_sx40001,
        'TX43405-社会心理学导论': handle_tx43405,
        'TX48402-大学艺术': handle_tx48402,
        'YJ40101-应用微积分I': handle_yj40101,
        'YJ40102-应用微积分II': handle_yj40102,
        'YJ40105-应用线性代数': handle_yj40105,
        'YJ40106-高阶概率论': handle_yj40106,
        'YJ40107-应用代数学': handle_yj40107,
        'YJ40108-高阶数理统计': handle_readme_only,
        'YJ40202-面向对象编程概论': handle_yj40202,
        'YJ40206-数据库设计与实践': handle_yj40206,
        'YJ40207-信息管理': handle_yj40207,
        'YJ40209-人机交互': handle_yj40209,
        'YJ40210-用户界面开发': handle_yj40210,
        'YJ40211-信息系统中的法律、社会与道德问题': handle_yj40211,
        'YJ40212-计算机安全基础': handle_yj40212,
        'YJ40403-中级学术英语写作': handle_readme_only,
        'YJ40405-高级学术英语写作': handle_readme_only,
        'YJ40602-计量经济学': handle_readme_only,
        'YJ40603-经济学概论': handle_yj40603,
        'ZH40102-实变函数': handle_readme_only,
        'ZH40105-应用随机过程': handle_readme_only,
        'ZH40204-计算机图形学': handle_zh40204,
        '常微分方程': handle_ode,
        '数学模型及实验': handle_mm,
        '统计学概论': handle_stats,
        '说明与课程评价': handle_meta,
    }

    # YJ40209 中用于 duplicate_of 的相对路径 -> id 索引
    ID_BY_RELPATH = {}
    for m in materials:
        ID_BY_RELPATH[f"{m['course']}|{m['relpath']}"] = m['id']

    by_course = collections.defaultdict(list)
    for m in materials:
        by_course[m['course']].append(m)

    for course, ms in by_course.items():
        handler = handlers.get(course)
        if handler is None:
            raise SystemExit(f'No handler for course {course!r}')
        for m in ms:
            handler(m)

    # 高阶概率论考试大纲图片按原文件名排序编号
    yj40106 = by_course['YJ40106-高阶概率论']
    for sub in ('上半学期', '下半学期'):
        imgs = [m for m in yj40106 if f'/考试大纲/{sub}/' in m['relpath']]
        for i, m in enumerate(sorted(imgs, key=lambda x: x['relpath'].split('/')[-1]), 1):
            rec = out[m['id']]
            rec['name'] = f'考试大纲_{i:02d}.jpg'
            rec['subdir'] = sub

    # missing/override check
    missing = set(m['id'] for m in materials) - set(out)
    extra = set(out) - set(m['id'] for m in materials)
    if missing or extra:
        raise SystemExit(f'missing={len(missing)} extra={len(extra)}')

    # collision check (on final names, including post-renames)
    final_seen = collections.defaultdict(list)
    for m in materials:
        r = out[m['id']]
        final_seen[(m['course'], r['type'], r['volume'], r['period'], r['subdir'], r['name'].lower())].append(m['relpath'])
    collisions = {k: v for k, v in final_seen.items() if len(v) > 1}
    if collisions:
        print('COLLISIONS:', len(collisions))
        for k, v in list(collisions.items())[:20]:
            print(' ', k, v)
    else:
        print('No path collisions.')

    # duplicate_of validation
    ids = set(out)
    for mid, rec in out.items():
        dup = rec['duplicate_of']
        if dup and (dup == mid or dup not in ids):
            raise SystemExit(f'bad duplicate_of {mid} -> {dup}')

    # stats
    type_counts = collections.Counter(r['type'] for r in out.values())
    dup_count = sum(1 for r in out.values() if r['duplicate_of'])
    dk_groups = collections.defaultdict(list)
    for mid, r in out.items():
        if r['dedupe_key']:
            dk_groups[r['dedupe_key']].append(mid)
    multi_dk = {k: v for k, v in dk_groups.items() if len(v) > 1}

    result = {
        'batch': 'sbi-2',
        'notes': (
            '石溪学院专业课/选修课 29 门课程共 961 条。课程名保持原课号-课程名（无课号课程保持原名）。'
            '原目录 课件/PPT/courseware→课件，作业/Practice/Quiz/Exercise/Assignment/试卷/复习资料 按内容归入规范 type；'
            '工程、实验代码与数据文件（电路 .circ、汇编 .asm/.hex、MATLAB .m、R 脚本、Excel/Access/CSV、图片、labsetup 等）归 代码与项目 并用 subdir 保留相对目录结构；'
            '各课程 README.md 统一为 其他/课程说明.md；无资料课程仅保留 README 不丢弃。'
            '同考试/同资料多版本（如课件重导、笔记 docx/md、模板 docx/pdf、练习卷版本）使用 dedupe_key 标记并保留；'
            '仅将内容相同的 L10 Prototyping 重复 PDF（YJ40209）标 duplicate_of。'
        ),
        'course_map': {},
        'materials': out,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(result, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print('written', OUT, 'count', len(out))
    print('types:', dict(type_counts.most_common()))
    print('duplicate_of:', dup_count, 'dedupe_key non-empty:', sum(1 for r in out.values() if r['dedupe_key']), 'multi dk groups:', len(multi_dk))
    print('subdir non-empty:', sum(1 for r in out.values() if r['subdir']))
    for k, v in sorted(multi_dk.items()):
        print(f'  DK {k}: {len(v)}')
        for mid in v:
            # find relpath
            mm = next(x for x in materials if x['id'] == mid)
            print(f'     {mm["relpath"]} -> {out[mid]["name"]}')
    for mid, r in out.items():
        if r['duplicate_of']:
            mm = next(x for x in materials if x['id'] == mid)
            print('  DUP', mm['relpath'], '->', r['duplicate_of'])


if __name__ == '__main__':
    main()
