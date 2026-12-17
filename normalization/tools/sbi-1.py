# -*- coding: utf-8 -*-
"""批 sbi-1（学院专业课/石溪学院 部分课程）精细化整理映射脚本。

读取 normalization/batches_input/sbi-1.json，生成 normalization/batches/sbi-1.json。
不修改输入、raw/、repos/、catalog/、docs/。
"""
import json
import os
import sys
import collections

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BATCH = 'sbi-1'
IN_PATH = os.path.join(ROOT, 'normalization', 'batches_input', BATCH + '.json')
OUT_PATH = os.path.join(ROOT, 'normalization', 'batches', BATCH + '.json')

ALLOWED_TYPES = {
    '教材', '课件', '笔记与复习', '习题与答案', '试卷', '答案与解析',
    '作业与实验', '代码与项目', '文书与模板', '经验与攻略', '其他',
}
BAD_NAME_CHARS = set('<>:"/\\|?*')


def build_mappings():
    # key: (course, relpath) -> value dict
    mp = {}

    def add(course, relpath, type_, name, volume='', period='', year='',
            subdir='', dedupe_key='', duplicate_of=''):
        assert type_ in ALLOWED_TYPES, (course, relpath, type_)
        key = (course, relpath)
        assert key not in mp, key
        mp[key] = {
            'type': type_, 'volume': volume, 'period': period, 'year': year,
            'subdir': subdir, 'name': name,
            'dedupe_key': dedupe_key, 'duplicate_of': duplicate_of,
        }

    def readme(course):
        add(course, 'README.md', '其他', '课程说明.md')

    # ------------------------------------------------------------------
    # YJ40109-数据分析（不含 StatPlus/help 的 798 个帮助文件，后者按规则生成）
    # ------------------------------------------------------------------
    c = 'YJ40109-数据分析'
    readme(c)
    for n in (7, 8, 9, 10):
        add(c, f'作业/HW7-10/hw{n}.md', '习题与答案', f'HW{n}_习题与答案.md')

    add(c, '作业/Lab/Lab1.pdf', '作业与实验', 'Lab1_实验说明.pdf')
    add(c, '作业/Lab/Lab2.pdf', '作业与实验', 'Lab2_实验说明.pdf')
    add(c, '作业/Lab/Lab2_脱敏.pdf', '作业与实验', 'Lab2_脱敏_实验报告.pdf',
        dedupe_key='YJ40109|Lab2_实验报告')
    add(c, '作业/Lab/Lab3.pdf', '作业与实验', 'Lab3_实验报告.pdf')
    add(c, '作业/Lab/Lab3/Lab3_v2.pdf', '作业与实验', 'Lab3_实验说明_v2.pdf')

    lab3_code = [
        ('.RData', 'Lab3.RData'),
        ('.Rhistory', 'Lab3.Rhistory'),
        ('2.R', '2.r'),
        ('3.R', '3.r'),
        ('CI_code.r', 'CI_code.r'),
        ('Data_Scores.xlsx', 'Data_Scores.xlsx'),
        ('Hypothesis_code.r', 'Hypothesis_code.r'),
        ('Lab3_Analysis.r', 'Lab3_Analysis.r'),
        ('lab3_results.txt', 'lab3_results.txt'),
    ]
    for src, dst in lab3_code:
        add(c, '作业/Lab/Lab3/' + src, '代码与项目', dst, subdir='Lab3')

    add(c, '作业/Lab/Lab4.doc', '作业与实验', 'Lab4_实验报告.doc',
        dedupe_key='YJ40109|Lab4_实验报告')
    add(c, '作业/Lab/Lab4.pdf', '作业与实验', 'Lab4_实验报告.pdf',
        dedupe_key='YJ40109|Lab4_实验报告')
    add(c, '作业/Lab/Lab4/Lab 4.pdf', '作业与实验', 'Lab4_实验说明.pdf')
    for src, dst in [
        ('Count.py', 'Count.py'),
        ('Study_Habits_data.xlsx', 'Study_Habits_data.xlsx'),
        ('partB.py', 'partB.py'),
        ('test_static.py', 'test_static.py'),
    ]:
        add(c, '作业/Lab/Lab4/' + src, '代码与项目', dst, subdir='Lab4')

    add(c, '作业/Lab/StatPlus/Book3.xlsx', '代码与项目', 'Book3.xlsx', subdir='StatPlus')
    add(c, '作业/Lab/StatPlus/Data_Scores.xlsx', '代码与项目', 'Data_Scores.xlsx', subdir='StatPlus')
    add(c, '作业/Lab/StatPlus/Lab2.doc', '作业与实验', 'Lab2_实验报告.doc',
        dedupe_key='YJ40109|Lab2_实验报告')

    statplus_data = [
        ('ANOVA - Factors.xlsx', 'ANOVA_Factors.xlsx'),
        ('AnscombesQuartet.xlsx', 'AnscombesQuartet.xlsx'),
        ('Control Charts.xlsx', 'Control_Charts.xlsx'),
        ('Data sample - Conditional.xlsx', 'Data_sample_Conditional.xlsx'),
        ('Frequency Tables.xlsx', 'Frequency_Tables.xlsx'),
        ('HI LEP Population Profile.xlsx', 'HI_LEP_Population_Profile.xlsx'),
        ('Iris.xlsx', 'Iris.xlsx'),
        ('Nonparametric - 2x2 Tables.xlsx', 'Nonparametric_2x2_Tables.xlsx'),
        ('Nonparametric - Chi-Square.xlsx', 'Nonparametric_Chi-Square.xlsx'),
        ('Nonparametric - Cochran Q.xlsx', 'Nonparametric_Cochran_Q.xlsx'),
        ('Nonparametric - N Related .xlsx', 'Nonparametric_N_Related.xlsx'),
        ('Pearson Correlation.xlsx', 'Pearson_Correlation.xlsx'),
        ('Regression - Polynomial.xlsx', 'Regression_Polynomial.xlsx'),
        ('Regression.xlsx', 'Regression.xlsx'),
        ('Stacked and unstacked data.xlsx', 'Stacked_and_unstacked_data.xlsx'),
        ('Survival - Cox Regression.xlsx', 'Survival_Cox_Regression.xlsx'),
        ('Survival - ProbitAnalysis.xlsx', 'Survival_ProbitAnalysis.xlsx'),
        ('Time Series - Autocorrelation.xlsx', 'Time_Series_Autocorrelation.xlsx'),
        ('excel-selection.scpt', 'excel-selection.scpt'),
        ('numbers-selection.scpt', 'numbers-selection.scpt'),
    ]
    for src, dst in statplus_data:
        add(c, '作业/Lab/StatPlus/data/' + src, '代码与项目', dst, subdir='StatPlus/data')

    for ch in range(4, 10):
        add(c, f'复习资料/Student Study Notes/DA_Ch{ch}_Notes.pdf', '笔记与复习',
            f'DA_Ch{ch}_笔记.pdf')

    add(c, '试卷/期末/Chi-square_Table2.pdf', '笔记与复习', 'Chi-square_Table2.pdf')
    add(c, '试卷/期末/F-table.pdf', '笔记与复习', 'F-table.pdf')
    add(c, '试卷/期末/F-table2.pdf', '笔记与复习', 'F-table2.pdf')
    add(c, '试卷/期末/Nonparametric Tests.pdf', '笔记与复习', 'Nonparametric_Tests_复习笔记.pdf')
    add(c, '试卷/期末/Studentized Range Q.pdf', '笔记与复习', 'Studentized_Range_Q.pdf')
    add(c, '试卷/期末/Wilcoxon_Table.pdf', '笔记与复习', 'Wilcoxon_Table.pdf')
    add(c, '试卷/期末/fn.md', '笔记与复习', '期末_复习大纲.md')
    add(c, '试卷/期末/range.jpg', '笔记与复习', '期末_考试范围.jpg')
    add(c, '试卷/期末/vocab.doc', '笔记与复习', 'Vocab_中英对照_词汇表.doc')

    add(c, '通用资料/Chap4-9（mid）/4-9HW.md', '习题与答案', 'Chap4-9_HW_习题与答案.md')
    add(c, '通用资料/Chap4-9（mid）/R_Instruction (Chap4).docx', '课件',
        'R_Instruction_Chap4_课件.docx', dedupe_key='YJ40109|R_Instruction_Chap4')
    add(c, '通用资料/Chap4-9（mid）/mid.md', '笔记与复习', 'Midterm_期中复习范围.md')

    add(c, '通用资料/Lecture Notes/DA_4.pdf', '课件', 'DA_4_课件.pdf')
    add(c, '通用资料/Lecture Notes/DA_5_S.pdf', '课件', 'DA_5_课件.pdf')
    add(c, '通用资料/Lecture Notes/DA_6_S.pdf', '课件', 'DA_6_课件.pdf')
    add(c, '通用资料/Lecture Notes/DA_7.pdf', '课件', 'DA_7_课件.pdf')
    add(c, '通用资料/Lecture Notes/DA_7Formula 2.pdf', '笔记与复习', 'DA_7_公式表.pdf')
    add(c, '通用资料/Lecture Notes/DA_8.pdf', '课件', 'DA_8_课件.pdf')
    add(c, '通用资料/Lecture Notes/DA_9_v4.pdf', '课件', 'DA_9_课件.pdf')

    add(c, '通用资料/Probability Tables_W7.pdf', '笔记与复习', 'Probability_Tables_W7.pdf')
    add(c, '通用资料/R_Instruction (Chap4).pdf', '课件', 'R_Instruction_Chap4_课件.pdf',
        dedupe_key='YJ40109|R_Instruction_Chap4')
    add(c, '通用资料/Syllabus_AMS315.pdf', '文书与模板', 'Syllabus_AMS315_课程大纲.pdf')
    add(c, '通用资料/Test_Comparisons.png', '笔记与复习', 'Test_Comparisons.png')

    add(c, '通用资料/W10/DA10v3.pdf', '课件', 'DA_10_课件.pdf')
    add(c, '通用资料/W10/DA_Ch10_Notes.pdf', '笔记与复习', 'DA_Ch10_笔记.pdf')
    add(c, '通用资料/W11/F Two Variances.xls', '代码与项目', 'F_Two_Variances.xls', subdir='W11')
    add(c, '通用资料/W12/DA11.pdf', '课件', 'DA_11_课件.pdf')
    add(c, '通用资料/W14/DA12_Part1.pdf', '课件', 'DA_12_Part1_课件.pdf')
    add(c, '通用资料/W15/DA12_Part2_S.pdf', '课件', 'DA_12_Part2_课件.pdf')
    add(c, '通用资料/W15/DA_Ch12_Notes.pdf', '笔记与复习', 'DA_Ch12_笔记.pdf')
    add(c, '通用资料/W16/Chap13_Reg.pdf', '课件', 'Chap13_Reg_课件.pdf')
    add(c, '通用资料/W16/DA13_Part1.pdf', '课件', 'DA_13_Part1_课件.pdf')
    add(c, '通用资料/W16/ch13.pdf', '笔记与复习', 'DA_Ch13_笔记.pdf')
    add(c, '通用资料/W17/DA14.pdf', '课件', 'DA_14_课件.pdf')
    add(c, '通用资料/W17/Reg_Data.xlsx', '代码与项目', 'Reg_Data.xlsx', subdir='W17')
    add(c, '通用资料/W18/Vocabs.pdf', '笔记与复习', 'Vocabs_词汇表.pdf')
    add(c, '通用资料/W8_W9/Excel_Confidence_Interval_Functions.docx', '课件',
        'Excel_Confidence_Interval_Functions_讲义.docx')
    add(c, '通用资料/W8_W9/R_Codes.docx', '课件', 'R_Codes_讲义.docx')
    add(c, '通用资料/W8_W9/Random_Cell_Selection_in_Excel.docx', '课件',
        'Random_Cell_Selection_in_Excel_讲义.docx')
    add(c, '通用资料/ZZZ_Rcodes_Ch9/Conf_Int_Code.r', '代码与项目', 'Conf_Int_Code.r',
        subdir='ZZZ_Rcodes_Ch9')
    add(c, '通用资料/ZZZ_Rcodes_Ch9/Hypothesis_Code.r', '代码与项目', 'Hypothesis_Code.r',
        subdir='ZZZ_Rcodes_Ch9')
    add(c, '通用资料/ZZZ_Supplementary Notes/Kurtosis_Skew.pdf', '课件',
        'Kurtosis_Skew_课件.pdf')

    # ------------------------------------------------------------------
    # SJ40001-程序设计与算法综合训练
    # ------------------------------------------------------------------
    c = 'SJ40001-程序设计与算法综合训练'
    readme(c)
    add(c, 'Practice/课堂练习(5).pdf', '习题与答案', '课堂练习5.pdf',
        dedupe_key='SJ40001|课堂练习5')
    add(c, 'Practice/课堂练习0617.pdf', '习题与答案', '课堂练习0617.pdf',
        dedupe_key='SJ40001|课堂练习0617')
    add(c, 'Practice/课堂练习0617参考解答.pdf', '习题与答案', '课堂练习0617_参考解答.pdf',
        dedupe_key='SJ40001|课堂练习0617')
    add(c, 'Practice/课堂练习参考解答.pdf', '习题与答案', '课堂练习_参考解答.pdf',
        dedupe_key='SJ40001|课堂练习5')
    for n in range(1, 6):
        add(c, f'Practice/问题{n}.doc', '习题与答案', f'问题{n}.doc')
    add(c, '试卷/测试题.pdf', '试卷', '测试题_试卷.pdf', period='其他',
        dedupe_key='SJ40001|||其他|测试题')
    add(c, '试卷/测试题参考解答.pdf', '答案与解析', '测试题_答案.pdf', period='其他',
        dedupe_key='SJ40001|||其他|测试题')
    chapters = [
        (1, '绪论'), (2, '简单计算与模拟'), (3, '枚举'), (4, '递归'),
        (5, '二分法与分治法'), (6, '贪心算法'), (7, '动态规划'),
    ]
    for n, title in chapters:
        add(c, f'通用资料/第{n}章 {title}.pdf', '课件', f'第{n}章_{title}_课件.pdf')

    # ------------------------------------------------------------------
    # YJ40111-有限数学结构
    # ------------------------------------------------------------------
    c = 'YJ40111-有限数学结构'
    readme(c)
    for n in range(1, 12):
        rel = f'通用资料/AMS归档/PPT/Lecture {n}.pptx' if n <= 10 else '通用资料/AMS归档/PPT/Lecture11.pptx'
        add(c, rel, '课件', f'Lecture{n:02d}_课件.pptx')
    add(c, '通用资料/AMS归档/PPT/Midterm Review.pptx', '课件', 'Midterm_Review_课件.pptx')
    add(c, '通用资料/AMS归档/作业/2023 fall final.pdf', '试卷',
        '2023-2024学年_第一学期_期末_有限数学结构_试卷.pdf',
        period='期末', year='2023-2024',
        dedupe_key='YJ40111|2023-2024|第一学期|期末|试卷')
    add(c, '通用资料/AMS归档/作业/2024 fall final.pdf', '试卷',
        '2024-2025学年_第一学期_期末_有限数学结构_试卷.pdf',
        period='期末', year='2024-2025',
        dedupe_key='YJ40111|2024-2025|第一学期|期末|试卷')
    add(c, '通用资料/AMS归档/作业/Applied Combinatorics (6th Edition) by Alan Tucker Wiley (2012) (1).pdf',
        '教材', 'Applied_Combinatorics_6th_Edition_Alan_Tucker.pdf')
    for n in range(1, 4):
        add(c, f'通用资料/AMS归档/作业/assign{n}.pdf', '习题与答案', f'assign{n}_习题.pdf')

    # ------------------------------------------------------------------
    # YJ40103-应用微积分III
    # ------------------------------------------------------------------
    c = 'YJ40103-应用微积分III'
    readme(c)
    add(c, '试卷/2021-2022-2 Applied Calculus III Final Exam Paper A -final.pdf', '试卷',
        '2021-2022学年_第二学期_期末_应用微积分III_A卷_试卷.pdf',
        period='期末', year='2021-2022',
        dedupe_key='YJ40103|2021-2022|第二学期|期末|A卷')
    add(c, '试卷/参考答案2021-2022-2 Applied Calculus III Final Exam Paper (Reference Answer)-final.pdf',
        '答案与解析', '2021-2022学年_第二学期_期末_应用微积分III_A卷_答案.pdf',
        period='期末', year='2021-2022',
        dedupe_key='YJ40103|2021-2022|第二学期|期末|A卷')
    add(c, '试卷/2022-2023-2-ApplCal III Midterm.pdf', '试卷',
        '2022-2023学年_第二学期_期中_应用微积分III_试卷.pdf',
        period='期中', year='2022-2023',
        dedupe_key='YJ40103|2022-2023|第二学期|期中|试卷')
    add(c, '试卷/2023ACⅢ Final Exam A.pdf', '试卷',
        '2022-2023学年_第二学期_期末_应用微积分III_A卷_试卷.pdf',
        period='期末', year='2022-2023',
        dedupe_key='YJ40103|2022-2023|第二学期|期末|A卷')
    add(c, '试卷/Applied Calculus III  final test-20210624.pdf', '试卷',
        '2020-2021学年_第二学期_期末_应用微积分III_试卷.pdf',
        period='期末', year='2020-2021',
        dedupe_key='YJ40103|2020-2021|第二学期|期末|试卷')
    add(c, '试卷/Applied Calculus III 期中试卷-2021-2022.pdf', '试卷',
        '2021-2022学年_第二学期_期中_应用微积分III_试卷.pdf',
        period='期中', year='2021-2022',
        dedupe_key='YJ40103|2021-2022|第二学期|期中|试卷')
    add(c, '试卷/ac-iii-midterm-202104.pdf', '试卷',
        '2020-2021学年_第二学期_期中_应用微积分III_试卷.pdf',
        period='期中', year='2020-2021',
        dedupe_key='YJ40103|2020-2021|第二学期|期中|试卷')
    add(c, '试卷/aciii-midterm-answer-202104.pdf', '答案与解析',
        '2020-2021学年_第二学期_期中_应用微积分III_答案.pdf',
        period='期中', year='2020-2021',
        dedupe_key='YJ40103|2020-2021|第二学期|期中|试卷')

    # ------------------------------------------------------------------
    # ZH40201-数字媒体技术原理
    # ------------------------------------------------------------------
    c = 'ZH40201-数字媒体技术原理'
    readme(c)
    add(c, 'Practice/练习题.pdf', '习题与答案', '练习题.pdf')
    add(c, '复习资料/final_cheatsheet.docx', '笔记与复习', '期末速查表_复习.docx')
    add(c, '复习资料/复习习题册.docx', '习题与答案', '复习习题册.docx')
    add(c, '复习资料/复习参考试卷.doc', '试卷', '复习参考试卷.doc', period='其他',
        dedupe_key='ZH40201|||其他|复习参考试卷')

    # ------------------------------------------------------------------
    # 图论
    # ------------------------------------------------------------------
    c = '图论'
    readme(c)
    add(c, '通用资料/AMS归档/Applied Combinatorics (6th Edition) by Alan Tucker Wiley (2012).pdf',
        '教材', 'Applied_Combinatorics_6th_Edition_Alan_Tucker.pdf')
    add(c, '通用资料/AMS归档/Ch1-2.pdf', '课件', 'Ch1-2_课件.pdf')
    add(c, '通用资料/AMS归档/Ch3-4.pdf', '课件', 'Ch3-4_课件.pdf')
    add(c, '通用资料/AMS归档/Ch5-6.pdf', '课件', 'Ch5-6_课件.pdf')

    # ------------------------------------------------------------------
    # 仅 README.md 的课程
    # ------------------------------------------------------------------
    for c in [
        'SJ40101-统计建模设计', 'TX41401-中文写作', 'TX42403-世界中世纪史',
        'YJ40104-应用微积分IV', 'YJ40110-时间序列分析概论',
        'YJ40404-中高级学术英语写作', 'YJ40406-学术英语写作工作坊',
        'ZH40101-统计预测与决策', 'ZH40104-应用多元统计分析',
    ]:
        readme(c)

    return mp


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    inp = json.load(open(IN_PATH, encoding='utf-8'))
    materials = inp['materials']
    mp = build_mappings()

    help_items = [
        m for m in materials
        if m['course'] == 'YJ40109-数据分析' and '/StatPlus/help/' in m['relpath']
    ]
    html_stems = {
        os.path.splitext(os.path.basename(m['relpath']))[0]
        for m in help_items if m['ext'] == '.html'
    }
    pdf_stems = {
        os.path.splitext(os.path.basename(m['relpath']))[0]
        for m in help_items if m['ext'] == '.pdf'
    }
    assert pdf_stems <= html_stems, 'help pdf without html counterpart'

    out_materials = {}
    unmatched = []
    for m in materials:
        course, rel = m['course'], m['relpath']
        if course == 'YJ40109-数据分析' and '/StatPlus/help/' in rel:
            tail = rel.split('StatPlus/help/', 1)[1]
            dirname, basename = os.path.split(tail)
            subdir = 'StatPlus/help' + ('/' + dirname if dirname else '')
            stem, _ = os.path.splitext(basename)
            dk = ''
            if m['ext'] in ('.html', '.pdf') and stem in pdf_stems:
                dk = 'YJ40109|StatPlus_help|' + stem
            val = {
                'type': '代码与项目', 'volume': '', 'period': '', 'year': '',
                'subdir': subdir, 'name': basename,
                'dedupe_key': dk, 'duplicate_of': '',
            }
        else:
            val = mp.get((course, rel))
            if val is None:
                unmatched.append((m['id'], course, rel))
                continue
        out_materials[m['id']] = val

    if unmatched:
        raise SystemExit('UNMATCHED:\n' + '\n'.join(f'{x[0]} | {x[1]} | {x[2]}' for x in unmatched))

    # sanity checks
    bad = []
    seen_paths = collections.defaultdict(list)
    for m in materials:
        v = out_materials.get(m['id'])
        if not v:
            bad.append((m['id'], 'missing'))
            continue
        name = v['name']
        if not name or name.strip() != name or any(ch in name for ch in BAD_NAME_CHARS) \
                or name.startswith('.') or name.endswith('.'):
            bad.append((m['id'], 'name', name))
        ext = m['ext']
        if ext and ext != '(none)' and not name.lower().endswith(ext.lower()):
            bad.append((m['id'], 'ext', name, ext))
        sub = v['subdir']
        if sub.startswith('/') or '..' in sub.split('/') or any(ch in sub for ch in '<>:"\\|?*'):
            bad.append((m['id'], 'subdir', sub))
        if v['type'] not in ALLOWED_TYPES:
            bad.append((m['id'], 'type', v['type']))
        key = (m['course'], v['type'], v['volume'], v['period'], v['subdir'], v['name'])
        seen_paths[key].append(m['id'])
    coll = {k: ids for k, ids in seen_paths.items() if len(ids) > 1}
    if coll:
        for k, ids in list(coll.items())[:20]:
            bad.append(('collision', k, ids))
    if bad:
        raise SystemExit('BAD:\n' + '\n'.join(map(str, bad[:40])))

    out = {
        'batch': BATCH,
        'notes': (
            '石溪学院课程保持原 <课号-课程名> 不变；原 通用资料/课件 等映射为规范 type。'
            ' YJ40109 的 作业/Lab/StatPlus/help 为 StatPlus 软件帮助站（798 个 html/css/js/'
            'fonts/images/pdf 文件），整体归 代码与项目 并用 subdir 保留 StatPlus/help 下的'
            '相对目录结构，文件名不变以维持相对链接；帮助站中 55 组同名 HTML/PDF 用同一'
            'dedupe_key 标注，不标记 duplicate_of。Lab3/Lab4/StatPlus/data/W11/W17/'
            'ZZZ_Rcodes_Ch9 的 R/Python/Excel/脚本文件同样用 subdir 保留相对目录。'
            ' YJ40109 的 试卷/期末 目录实为统计查表、复习大纲、考试范围、词汇表等考前资料，'
            '无实际试卷，归 笔记与复习。Lab2/Lab4 的 doc 与 pdf 为同内容不同格式，均保留并'
            '用 dedupe_key 分组；其余无高度确定重复，duplicate_of 为空。'
            ' 所有 README.md 统一为 其他/课程说明.md（含 9 门仅 README 的课程）。'
            ' 应用微积分III 的试卷年份/学期按 PDF 正文（2023 Spring 等）校正。'
        ),
        'course_map': {},
        'materials': out_materials,
    }
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    json.dump(out, open(OUT_PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('wrote', OUT_PATH, 'count', len(out_materials))

    print('types:', dict(collections.Counter(v['type'] for v in out_materials.values())))
    dk_items = sum(1 for v in out_materials.values() if v['dedupe_key'])
    dk_groups = collections.Counter(v['dedupe_key'] for v in out_materials.values() if v['dedupe_key'])
    multi = {k: n for k, n in dk_groups.items() if n > 1}
    print('dedupe_key items:', dk_items, 'groups:', len(dk_groups), 'multi groups:', len(multi))
    print('duplicate_of:', sum(1 for v in out_materials.values() if v['duplicate_of']))
    sub_items = sum(1 for v in out_materials.values() if v['subdir'])
    print('subdir items:', sub_items, 'distinct subdirs:', len({v['subdir'] for v in out_materials.values() if v['subdir']}))


if __name__ == '__main__':
    main()
