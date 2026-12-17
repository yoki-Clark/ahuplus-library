# -*- coding: utf-8 -*-
"""生成 cs-ai-1 的精细化整理映射。

输入: normalization/batches_input/cs-ai-1.json（只读）
输出: normalization/batches/cs-ai-1.json
说明: 代码/项目/实验/数据集保留原始相对目录（subdir）与文件名；
      文档按类型/考试规范重命名；不修改 raw/repos/catalog/docs。
"""
import json
import os
import posixpath
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IN_PATH = os.path.join(ROOT, 'normalization', 'batches_input', 'cs-ai-1.json')
OUT_PATH = os.path.join(ROOT, 'normalization', 'batches', 'cs-ai-1.json')

INP = json.load(open(IN_PATH, encoding='utf-8'))
MATS = INP['materials']
BY_COURSE = {}
for m in MATS:
    BY_COURSE.setdefault(m['course'], []).append(m)

out = {}


def ext_of(m):
    return m['ext'] if m['ext'] and m['ext'] != '(none)' else ''


def setm(m, type_, name, subdir='', period='', year='', volume='', dedupe_key='', duplicate_of=''):
    name = name.strip()
    if m['ext'] != '(none)':
        e = ext_of(m)
        if not name.lower().endswith(e.lower()):
            name += e
    allowed = {'教材','课件','笔记与复习','习题与答案','试卷','答案与解析',
               '作业与实验','代码与项目','文书与模板','经验与攻略','其他'}
    assert type_ in allowed, type_
    assert name and name == name.strip()
    assert not any(c in name for c in '<>:"/\\|?*'), name
    assert not name.startswith('.') and not name.endswith('.'), name
    assert not subdir.startswith('/') and '..' not in subdir.split('/'), subdir
    out[m['id']] = {
        'type': type_,
        'volume': volume,
        'period': period,
        'year': year,
        'subdir': subdir,
        'name': name,
        'dedupe_key': dedupe_key,
        'duplicate_of': duplicate_of,
    }


def code_keep(m, subdir=None):
    rel = m['relpath']
    name = posixpath.basename(rel)
    if m['ext'] == '(none)' and name.startswith('.'):
        name = name[1:]
    if subdir is None:
        subdir = posixpath.dirname(rel)
    setm(m, '代码与项目', name, subdir=subdir)


def take(course, relpath, type_, name, **kw):
    cands = [m for m in BY_COURSE.get(course, []) if m['relpath'] == relpath]
    if len(cands) != 1:
        raise AssertionError(f'expected one material for {course}/{relpath}, got {len(cands)}')
    setm(cands[0], type_, name, **kw)
    return cands[0]


# ============================================================
# Java（35）: AoChat / 记事本软件 两个 Swing 工程保留结构
# ============================================================
for m in BY_COURSE['Java']:
    if m['relpath'] == 'README.md':
        setm(m, '其他', '课程说明.md')
    else:
        code_keep(m)

# ============================================================
# MATLAB（74）: 21级 / 22级 作业与实验代码保留目录
# ============================================================
for m in BY_COURSE['MATLAB']:
    if m['relpath'] == 'README.md':
        setm(m, '其他', '课程说明.md')
    else:
        code_keep(m)

# ============================================================
# 机器人视觉（413）
# ============================================================
for m in BY_COURSE['机器人视觉']:
    rel = m['relpath']
    if rel == 'README.md':
        setm(m, '其他', '课程说明.md')
    elif rel.startswith('历年试卷/'):
        if rel.endswith('答案v1.docx'):
            setm(m, '答案与解析',
                 '2023-2024学年_第二学期_期末_机器人视觉_A卷_答案.docx',
                 period='期末', year='2023-2024',
                 dedupe_key='机器人视觉|2023-2024|第二学期|期末|A卷')
        elif '期终考试A卷' in rel:
            setm(m, '试卷',
                 '2023-2024学年_第二学期_期末_机器人视觉_A卷_试卷.docx',
                 period='期末', year='2023-2024',
                 dedupe_key='机器人视觉|2023-2024|第二学期|期末|A卷')
        else:
            raise AssertionError('unhandled robot exam: ' + rel)
    elif rel.startswith('大作业/') or rel.startswith('实验/'):
        code_keep(m)
    elif rel.startswith('笔记/'):
        if rel.endswith('.md'):
            stem = posixpath.splitext(posixpath.basename(rel))[0]
            setm(m, '笔记与复习', stem + '_笔记.md', subdir=posixpath.dirname(rel))
        else:
            setm(m, '笔记与复习', posixpath.basename(rel), subdir=posixpath.dirname(rel))
    else:
        raise AssertionError('unhandled robot file: ' + rel)

# ============================================================
# 算法分析与设计（56）
# ============================================================
for m in BY_COURSE['算法分析与设计']:
    rel = m['relpath']
    if rel == '2022-2023第2学期 算法分析与设计-期末考试B卷.pdf':
        setm(m, '试卷',
             '2022-2023学年_第二学期_期末_算法分析与设计_B卷_试卷.pdf',
             period='期末', year='2022-2023',
             dedupe_key='算法分析与设计|2022-2023|第二学期|期末|B卷')
    elif rel.startswith('大作业/'):
        base = posixpath.basename(rel)
        if base == 'dazuoye.pdf':
            setm(m, '作业与实验', '算法分析与设计_第1次作业_示例.pdf', subdir='大作业')
        elif base == 'homework.pdf':
            setm(m, '作业与实验', '算法分析与设计_大作业报告.pdf', subdir='大作业/大作业latex')
        elif base == '作业要求.md':
            setm(m, '作业与实验', '大作业_作业要求.md', subdir='大作业')
        else:
            code_keep(m)
    elif rel.startswith('报告/'):
        base = posixpath.basename(rel)
        if base == '算法设计与分析报告.docx':
            setm(m, '作业与实验', '算法分析与设计_报告.docx', subdir='报告')
        else:
            code_keep(m)
    elif any(rel.startswith(f'第{n}次实验/') for n in '一二三四五六七八'):
        base = posixpath.basename(rel)
        sub = posixpath.dirname(rel)
        if base.endswith('报告.docx'):
            setm(m, '作业与实验', base.replace('报告.docx', '实验_实验报告.docx'), subdir=sub)
        elif base == '伪代码.md':
            setm(m, '作业与实验', sub + '_伪代码.md', subdir=sub)
        elif m['ext'] == '.asv' and base == 'BinarySearch.m':
            # catalog 中该条 ext=.asv（源头同时有同哈希的 .asv 与 .m），按 .asv 命名
            setm(m, '代码与项目', 'BinarySearch.asv', subdir=sub)
        else:
            code_keep(m)
    elif rel.endswith('.html'):
        if rel.startswith('算法分析与设计期末总结'):
            setm(m, '笔记与复习', '算法分析与设计期末总结_安徽大学_CSDN.html')
        elif rel.startswith('算法设计与分析'):
            setm(m, '笔记与复习', '算法设计与分析_期末死亡冲刺_北京科技大学_CSDN.html')
        else:
            raise AssertionError('unhandled algo html: ' + rel)
    else:
        raise AssertionError('unhandled algo file: ' + rel)

# ============================================================
# 软件设计与体系结构（47）
# ============================================================
for m in BY_COURSE['软件设计与体系结构']:
    rel = m['relpath']
    root_map = {
        'Web服务体系结构 chap6&8答案.doc': ('习题与答案', 'Web服务体系结构_第6章第8章_答案.doc'),
        '《软件体系结构》期末复习题.pdf': ('习题与答案', '软件体系结构_期末复习题.pdf'),
        '复习重点.docx': ('笔记与复习', '软件体系结构_复习重点.docx'),
        '复习重点.pdf': ('笔记与复习', '软件体系结构_复习重点.pdf'),
        '软件体系结构ppt.pdf': ('课件', '软件体系结构_课件.pdf'),
        '软件体系结构与设计模式期末复习.docx': ('笔记与复习', '软件体系结构与设计模式_期末复习.docx'),
        '软件体系结构试题库试题和答案.pdf': ('习题与答案', '软件体系结构_试题库_含答案.pdf'),
        '软件体系结构课后作业及答案.docx': ('习题与答案', '软件体系结构_课后作业及答案.docx'),
    }
    if rel in root_map:
        t, n = root_map[rel]
        setm(m, t, n)
    elif rel.startswith('实验/'):
        base = posixpath.basename(rel)
        if rel.endswith('.docx') and any(x in base for x in ('实验一', '实验二', '实验三', '实验四')):
            lab = base.split('_')[-1].replace('.docx', '')
            setm(m, '作业与实验', lab + '_实验报告.docx', subdir='实验')
        elif base == '实验截图.docx':
            setm(m, '作业与实验', '实验截图.docx', subdir='实验')
        else:
            code_keep(m)
    else:
        raise AssertionError('unhandled software file: ' + rel)

# ---------- 神经网络与深度学习（33） ----------
for m in BY_COURSE['神经网络与深度学习']:
    rel = m['relpath']
    if rel == '1_神经网络与深度学习.pdf':
        setm(m, '教材', '神经网络与深度学习_邱锡鹏.pdf')
    elif rel == 'Lab1/NNDL实验1教程.md':
        setm(m, '作业与实验', '实验1教程.md', subdir='Lab1')
    elif rel == 'Lab1/NNDL实验1教程.pdf':
        setm(m, '作业与实验', '实验1教程.pdf', subdir='Lab1')
    elif rel.startswith('Lab1/img/'):
        setm(m, '作业与实验', posixpath.basename(rel), subdir='Lab1/img')
    elif rel.startswith(('Lab2/', 'Lab3/', 'Lab4/', 'Lab5/', 'Lab6/')):
        code_keep(m)
    elif rel == 'conda交互界面及conda命令.pdf':
        setm(m, '课件', 'conda交互界面及conda命令.pdf')
    elif rel == 'pytorch安装教程.pdf':
        setm(m, '课件', 'pytorch安装教程.pdf')
    elif rel in ('一晚让你神经网络与深度学习不挂科.docx', '一晚让你神经网络与深度学习不挂科.pdf'):
        setm(m, '笔记与复习', '一晚让你神经网络与深度学习不挂科' + ext_of(m))
    else:
        raise AssertionError('unhandled NNDL file: ' + rel)

# ---------- 编译原理（26） ----------
for m in BY_COURSE['编译原理']:
    rel = m['relpath']
    exam = {
        '试卷/11-12-1B.pdf': ('2011-2012学年_第一学期_期末_编译原理_B卷_试卷.pdf', '期末', '2011-2012', '编译原理|2011-2012|第一学期|期末|B卷'),
        '试卷/11-12-2B.pdf': ('2011-2012学年_第二学期_期末_编译原理_B卷_试卷.pdf', '期末', '2011-2012', '编译原理|2011-2012|第二学期|期末|B卷'),
        '试卷/12-13-B.pdf': ('2012-2013学年_第一学期_期末_编译原理_B卷_答案.pdf', '期末', '2012-2013', '编译原理|2012-2013|第一学期|期末|B卷'),
        '试卷/安徽大学12-13编译原理B补考..doc': ('2012-2013学年_第一学期_期末_编译原理_B卷_补考_试卷.doc', '期末', '2012-2013', '编译原理|2012-2013|第一学期|期末|B卷'),
        '试卷/2015年编译原理期中试题.docx': ('2015_期中_编译原理_试卷.docx', '期中', '2015', '编译原理|2015||期中|'),
        '试卷/2015年编译原理期中试题答案.doc': ('2015_期中_编译原理_答案.doc', '期中', '2015', '编译原理|2015||期中|'),
        '试卷/2019-2020-B-编译原理期末试卷.pdf': ('2019-2020学年_第一学期_期末_编译原理_B卷_试卷.pdf', '期末', '2019-2020', '编译原理|2019-2020|第一学期|期末|B卷'),
        '试卷/2022-2023-A-编译原理期末试卷.pdf': ('2022-2023学年_第一学期_期末_编译原理_A卷_试卷.pdf', '期末', '2022-2023', '编译原理|2022-2023|第一学期|期末|A卷'),
        '试卷/2024-2025学年第二学期编译原理期中试卷(A卷).docx': ('2024-2025学年_第二学期_期中_编译原理_A卷_试卷.docx', '期中', '2024-2025', '编译原理|2024-2025|第二学期|期中|A卷'),
    }
    if rel in exam:
        name, period, year, dk = exam[rel]
        is_answer = rel.endswith('12-13-B.pdf') or rel.endswith('试题答案.doc')
        setm(m, '答案与解析' if is_answer else '试卷', name, period=period, year=year, dedupe_key=dk)
    elif rel == '试卷/安大编译原理期末习题集(有原题).pdf':
        setm(m, '习题与答案', '编译原理_期末习题集_含原题.pdf')
    elif rel.startswith('课件/编译第') and rel.endswith(('.ppt', '.pptx')):
        ch = posixpath.basename(rel).replace('编译第', '').replace('.pptx', '').replace('.ppt', '').replace('章', '')
        ch = ch.zfill(2) if ch.isdigit() else ch
        setm(m, '课件', f'第{ch}章_编译原理_课件' + ext_of(m))
    elif rel.startswith('资料/'):
        base = posixpath.basename(rel)
        if base == 'LL(1)文法判别过程总结.docx':
            setm(m, '笔记与复习', 'LL(1)文法判别过程总结.docx')
        elif base == '姚老师作业答案.pdf':
            setm(m, '习题与答案', '编译原理_作业答案.pdf')
        elif base.startswith('编译原理(第二版)张素琴'):
            setm(m, '教材', '编译原理_张素琴第二版_答案详解.doc')
        elif base.startswith('编译原理3rd Edition'):
            setm(m, '习题与答案', '编译原理_第3版_第2-10章_课后答案.pdf')
        elif base == '编译原理_期末复习.pdf':
            setm(m, '笔记与复习', '编译原理_期末复习.pdf')
        elif base == '编译原理典型例题.pdf':
            setm(m, '习题与答案', '编译原理_典型例题.pdf')
        elif base == '编译原理复习题2017(含试卷).pdf':
            setm(m, '习题与答案', '编译原理_复习题2017_含试卷.pdf')
        elif base == '编译原理第5章-习题.docx':
            setm(m, '习题与答案', '编译原理_第5章_习题.docx')
        elif base == '编译原理第6章-习题.doc':
            setm(m, '习题与答案', '编译原理_第6章_习题.doc')
        else:
            raise AssertionError('unhandled compiler 资料: ' + rel)
    else:
        raise AssertionError('unhandled compiler file: ' + rel)

# ---------- 大数据技术实践（20） ----------
for m in BY_COURSE['大数据技术实践']:
    rel = m['relpath']
    base = posixpath.basename(rel)
    sub = posixpath.dirname(rel)
    if rel == '第0讲 华为云账号注册及实名认证步骤.pptx':
        setm(m, '课件', '第0讲_华为云账号注册及实名认证步骤_课件.pptx')
    elif base.startswith(('第0讲 ', '第1讲 ', '第2讲 ', '第4讲 ')):
        name = base.replace(' ', '_', 1)
        stem, e = posixpath.splitext(name)
        setm(m, '课件', stem + '_课件' + e)
    elif rel.startswith('实验'):
        if rel.endswith(('.zip', '.txt')):
            code_keep(m)
        elif base.startswith('GitHub_2020_数字洞察报告'):
            setm(m, '其他', 'GitHub_2020数字洞察报告.pdf', subdir=sub)
        else:
            name_map = {
                '实验1 开发者社区数据采集.docx': '实验1_开发者社区数据采集.docx',
                '开发者社区数据采集操作手册-windows版.pptx': '实验1_开发者社区数据采集_操作手册_windows版.pptx',
                '开源软件社区数据采集操作手册-linux版.pdf': '实验1_开源软件社区数据采集_操作手册_linux版.pdf',
                '实验2 基于华为云的Hadoop分布式系统搭建.docx': '实验2_基于华为云的Hadoop分布式系统搭建.docx',
                '实验2 操作手册-基于华为云的Hadoop分布式系统搭建-图片版.pdf': '实验2_操作手册_基于华为云的Hadoop分布式系统搭建_图片版.pdf',
                '实验3 基于Hive的开源软件社区数据分析.docx': '实验3_基于Hive的开源软件社区数据分析.docx',
                '实验3 操作手册-基于Hive的开源软件社区数据分析.pdf': '实验3_操作手册_基于Hive的开源软件社区数据分析.pdf',
                '实验4 基于Spark MLlib的开源软件项目流行度预测.docx': '实验4_基于Spark_MLlib的开源软件项目流行度预测.docx',
                '实验4 基于Spark MLlib的开源软件项目流行度预测.pptx': '实验4_基于Spark_MLlib的开源软件项目流行度预测.pptx',
                '实验4 操作手册 基于Spark MLlib的开源软件项目流行度预测.pdf': '实验4_操作手册_基于Spark_MLlib的开源软件项目流行度预测.pdf',
                '实验5 开发者社区数据可视化.docx': '实验5_开发者社区数据可视化.docx',
                '实验5 操作手册-开发者社区数据可视化.pdf': '实验5_操作手册_开发者社区数据可视化.pdf',
            }
            if base not in name_map:
                raise AssertionError('unhandled bigdata file: ' + rel)
            setm(m, '作业与实验', name_map[base], subdir=sub)
    else:
        raise AssertionError('unhandled bigdata file: ' + rel)

# ---------- 计算机视觉（18） ----------
for m in BY_COURSE['计算机视觉']:
    rel = m['relpath']
    if rel == 'readme.md':
        setm(m, '经验与攻略', '计算机视觉_选课经验.md')
    elif rel.startswith('PPT/'):
        stem = posixpath.splitext(posixpath.basename(rel))[0].replace(' ', '_')
        setm(m, '课件', stem + '_课件.pdf')
    elif rel.startswith('实验/') and rel.endswith('.zip'):
        setm(m, '代码与项目', posixpath.basename(rel), subdir='实验')
    else:
        raise AssertionError('unhandled CV file: ' + rel)

# ---------- 机器学习（16） ----------
for m in BY_COURSE['机器学习']:
    rel = m['relpath']
    if rel == '2026-2027-1-机器学习期末考试试卷（考生回忆版）.pdf':
        setm(m, '试卷', '2026-2027学年_第一学期_期末_机器学习_试卷_考生回忆版.pdf',
             period='期末', year='2026-2027', dedupe_key='机器学习|2026-2027|第一学期|期末|')
    elif rel.startswith('PPT/'):
        stem = posixpath.splitext(posixpath.basename(rel))[0]
        setm(m, '课件', stem + '_课件.pptx')
    elif rel == 'readme.md':
        setm(m, '笔记与复习', '机器学习_复习重点.md')
    elif rel == '机器学习_202501131732_07768.pdf':
        setm(m, '笔记与复习', '机器学习_复习笔记.pdf')
    else:
        raise AssertionError('unhandled ML file: ' + rel)

# ---------- 传感器原理与检测技术（16） ----------
for m in BY_COURSE['传感器原理与检测技术']:
    rel = m['relpath']
    if rel == 'README.md':
        setm(m, '其他', '课程说明.md')
    elif rel == '笔记/README.md':
        setm(m, '笔记与复习', '笔记说明.md', subdir='笔记')
    elif rel.startswith('笔记/picture/'):
        setm(m, '笔记与复习', posixpath.basename(rel), subdir='笔记/picture')
    elif rel.startswith('笔记/') and rel.endswith('.md'):
        stem = posixpath.splitext(posixpath.basename(rel))[0]
        setm(m, '笔记与复习', stem + '_笔记.md', subdir='笔记')
    else:
        raise AssertionError('unhandled sensor file: ' + rel)

# ---------- 工程经济学（16） ----------
for m in BY_COURSE['工程经济学']:
    rel = m['relpath']
    if rel == '23-24工程经济学期末考试.pdf':
        setm(m, '试卷', '2023-2024学年_期末_工程经济学_试卷_回忆版.pdf',
             period='期末', year='2023-2024', dedupe_key='工程经济学|2023-2024||期末|')
    elif rel == '工程经济学 期中考试试题 202410.docx':
        setm(m, '试卷', '2024_期中_工程经济学_试卷及答案.docx',
             period='期中', year='2024', dedupe_key='工程经济学|2024||期中|')
    elif rel == 'README.md':
        setm(m, '经验与攻略', '工程经济学_复习与考试说明.md')
    elif rel.startswith('工程经济学 期末复习资料 PDF/'):
        base = posixpath.basename(rel)
        name_map = {
            '第一章 绪论 工程经济学.pdf': '第一章_绪论_复习资料.pdf',
            '第二章 现金流量与资金时间价值 工程经济学.pdf': '第二章_现金流量与资金时间价值_复习资料.pdf',
            '第三章 投资、成本、收入、税金与利润 工程经济学.pdf': '第三章_投资成本收入税金与利润_复习资料.pdf',
            '第四章-经济评价方法 工程经济学.pdf': '第四章_经济评价方法_复习资料.pdf',
            '第五章 风险与不确定性分析 工程经济学.pdf': '第五章_风险与不确定性分析_复习资料.pdf',
        }
        if base not in name_map:
            raise AssertionError('unhandled eng econ chapter: ' + rel)
        setm(m, '笔记与复习', name_map[base], subdir='期末复习资料')
    elif rel == '工程经济学书后习题详解.pdf':
        setm(m, '教材', '工程经济学_中国建筑出版社第四版_课后习题详解.pdf')
    elif rel == '工程经济学笔记.pdf':
        setm(m, '笔记与复习', '工程经济学_复习笔记.pdf')
    elif rel.startswith('笔记/picture/'):
        setm(m, '笔记与复习', posixpath.basename(rel), subdir='笔记/picture')
    elif rel.startswith('笔记/') and rel.endswith('.md'):
        stem = posixpath.splitext(posixpath.basename(rel))[0]
        setm(m, '笔记与复习', stem + '_笔记.md', subdir='笔记')
    else:
        raise AssertionError('unhandled eng econ file: ' + rel)

# ---------- 计算机图形学（13） ----------
for m in BY_COURSE['计算机图形学']:
    rel = m['relpath']
    mapping = {
        '安徽大学2012-2013计算机图形学期末试卷.pdf': ('试卷', '2012-2013学年_第一学期_期末_计算机图形学_试卷.pdf', '期末', '2012-2013', '计算机图形学|2012-2013|第一学期|期末|'),
        '计算机图形学期末考试试卷(C卷).pdf': ('试卷', '期末_计算机图形学_C卷_试卷.pdf', '期末', '', '计算机图形学|||期末|C卷'),
        '计算机图形学期末考试试卷(D卷).pdf': ('试卷', '期末_计算机图形学_D卷_试卷.pdf', '期末', '', '计算机图形学|||期末|D卷'),
        '模拟试题.docx': ('试卷', '模拟_计算机图形学_A卷_试卷.docx', '模拟', '', '计算机图形学|||模拟|A卷'),
        '计算机图形学模拟试题和答案.pdf': ('试卷', '模拟_计算机图形学_试卷及答案.pdf', '模拟', '', '计算机图形学|||模拟|'),
        '安徽大学计算机图形学常见考试题目.docx': ('习题与答案', '计算机图形学_常见考试题目.docx', '', '', ''),
        '安徽大学计算机图形学考试题集.doc': ('习题与答案', '计算机图形学_考试题集.doc', '', '', ''),
        '概念汇总.docx': ('笔记与复习', '计算机图形学_概念汇总.docx', '', '', ''),
        '计图题型.txt': ('笔记与复习', '计算机图形学_题型.txt', '', '', ''),
        '计算机图形学基础(第2版)课后习题答案--陆枫.pdf': ('教材', '计算机图形学基础_第二版_陆枫_课后习题答案.pdf', '', '', ''),
        '计算机图形学基础(第二版)部分习题答案.pdf': ('教材', '计算机图形学基础_第二版_部分习题答案.pdf', '', '', ''),
        '计算机图形学复习题(有答案).pdf': ('习题与答案', '计算机图形学_复习题_含答案.pdf', '', '', ''),
        '计算机图形学考试重点计算题.pdf': ('习题与答案', '计算机图形学_考试重点计算题.pdf', '', '', ''),
    }
    if rel not in mapping:
        raise AssertionError('unhandled graphics file: ' + rel)
    t, n, period, year, dk = mapping[rel]
    setm(m, t, n, period=period, year=year, dedupe_key=dk)

# ---------- 自然语言处理（12） ----------
for m in BY_COURSE['自然语言处理']:
    rel = m['relpath']
    mapping = {
        '第一章 自然语言处理概述.pdf': ('课件', '第一章_自然语言处理概述_课件.pdf'),
        '第二章 词法分析.pdf': ('课件', '第二章_词法分析_课件.pdf'),
        '第二章 词法分析2026.pdf': ('课件', '第二章_词法分析_2026_课件.pdf'),
        '第三章 句法分析2026.pdf': ('课件', '第三章_句法分析_2026_课件.pdf'),
        '第四章 基于机器学习的文本分类.pdf': ('课件', '第四章_基于机器学习的文本分类_课件.pdf'),
        '第五章 深度学习与神经网络_2026.pdf': ('课件', '第五章_深度学习与神经网络_2026_课件.pdf'),
        '第五章_课堂互动题目 .pdf': ('习题与答案', '第五章_课堂互动题目.pdf'),
        '第七章 卷积神经网络与自然语言处理_2026 (1).pdf': ('课件', '第七章_卷积神经网络与自然语言处理_2026_课件.pdf'),
        '第八章 循环神经网络与自然语言处理2026.pdf': ('课件', '第八章_循环神经网络与自然语言处理_2026_课件.pdf'),
        '第九章 序列到序列模型与注意力机制2026.pdf': ('课件', '第九章_序列到序列模型与注意力机制_2026_课件.pdf'),
        '机器学习概述(配合第二章）.pdf': ('课件', '机器学习概述_配合第二章_课件.pdf'),
        '语言识别with深度RNN.pdf': ('课件', '语言识别with深度RNN_课件.pdf'),
    }
    if rel not in mapping:
        raise AssertionError('unhandled NLP file: ' + rel)
    t, n = mapping[rel]
    setm(m, t, n)

# ---------- 人机交互的软件工程方法（8） ----------
for m in BY_COURSE['人机交互的软件工程方法']:
    stem = posixpath.splitext(posixpath.basename(m['relpath']))[0]
    setm(m, '课件', stem + '_课件' + ext_of(m))

# ---------- 软件需求分析（7） ----------
for m in BY_COURSE['软件需求分析']:
    stem = posixpath.splitext(posixpath.basename(m['relpath']))[0]
    stem = stem.replace(' ', '_', 1)
    setm(m, '课件', stem + '_课件' + ext_of(m))

# ---------- 数字信号处理（5） ----------
for m in BY_COURSE['数字信号处理']:
    rel = m['relpath']
    if rel == '2026-2027-1-数字信号处理期末考试试卷（A卷）重难题摘选.pdf':
        setm(m, '试卷', '2026-2027学年_第一学期_期末_数字信号处理_A卷_试卷_重难题摘选.pdf',
             period='期末', year='2026-2027', dedupe_key='数字信号处理|2026-2027|第一学期|期末|A卷')
    elif rel == '24级数字信号处理_考查知识点.pdf':
        setm(m, '笔记与复习', '数字信号处理_考查知识点.pdf')
    elif rel == 'README.md':
        setm(m, '经验与攻略', '数字信号处理_学习经验.md')
    elif rel == '其他学院试卷/安徽大学《数字信号处理》2019-2020-1 期末考试试卷(A卷).pdf':
        setm(m, '试卷', '2019-2020学年_第一学期_期末_数字信号处理_A卷_试卷.pdf',
             period='期末', year='2019-2020', dedupe_key='数字信号处理|2019-2020|第一学期|期末|A卷')
    elif rel == '数字信号处理_202408310024_40795.pdf':
        setm(m, '笔记与复习', '数字信号处理_复习笔记.pdf')
    else:
        raise AssertionError('unhandled DSP file: ' + rel)

# ---------- 智能控制理论（3） ----------
for m in BY_COURSE['智能控制理论']:
    rel = m['relpath']
    if rel.startswith('优秀大作业'):
        setm(m, '其他', '优秀大作业说明.md', subdir='优秀大作业')
    elif rel == '期末复习/README.md':
        setm(m, '笔记与复习', '期末复习_说明.md', subdir='期末复习')
    elif rel == '期末复习/期末复习.rar':
        setm(m, '笔记与复习', '期末复习.rar', subdir='期末复习')
    else:
        raise AssertionError('unhandled intelligent control file: ' + rel)

# ---------- 人机交互技术（3） ----------
for m in BY_COURSE['人机交互技术']:
    rel = m['relpath']
    if rel.startswith('2023-2024下学期'):
        setm(m, '试卷', '2023-2024学年_第二学期_期中_人机交互技术_A卷_试卷及答案.pdf',
             period='期中', year='2023-2024', dedupe_key='人机交互技术|2023-2024|第二学期|期中|A卷')
    elif rel in ('voice_control.ino', '外壳.3dm'):
        code_keep(m, subdir='')
    else:
        raise AssertionError('unhandled HCI file: ' + rel)

# ---------- 程序设计与算法综合训练（1） ----------
for m in BY_COURSE['程序设计与算法综合训练']:
    setm(m, '文书与模板', '程序设计与算法综合训练_教学大纲.doc')

# ============================================================
# 覆盖校验与输出
# ============================================================
all_ids = {m['id'] for m in MATS}
assert set(out) == all_ids, (len(out), len(all_ids), sorted(all_ids - set(out))[:10], sorted(set(out) - all_ids)[:10])

seen = defaultdict(list)
for m in MATS:
    v = out[m['id']]
    if v['duplicate_of']:
        continue
    key = (m['course'], v['type'], v['volume'], v['period'], v['subdir'], v['name'])
    seen[key].append(m['id'])
conflicts = {k: v for k, v in seen.items() if len(v) > 1}
if conflicts:
    print('CONFLICTS:')
    for k, v in conflicts.items():
        print(k, v)
    raise SystemExit(1)

result = {
    'batch': INP['batch'],
    'notes': (
        'cs-ai-1：Java/MATLAB/机器人视觉/计算机视觉/神经网络/软件设计/算法实验/大数据数据集等代码与工程文件保留原始目录结构（subdir）和文件名；'
        '文档按类型整理；机器人视觉实验 lab1-lab6 与两大作业完整保留子目录和模型/数据/img；'
        '教科书与有版权风险课后答案归教材；传感器/工程经济学/机器人视觉笔记与 Markdown 图片链接保持相对路径；'
        '软件设计实验报告文件名去除学号姓名，其余文件名尽量保留原事实；'
        '工程 .mymetadata 去掉前导点以通过文件名校验，MANIFEST.MF 维持原大写；'
        '源码 BinarySearch 的 catalog ext 为 .asv（同哈希源同时含 .asv/.m），按 BinarySearch.asv 保留。'
        '试卷与答案按学年/学期/期中期末/卷型命名；同一考试试卷与答案共用 dedupe_key，但无高度确定重复文件，故不设 duplicate_of。'
        '需人工复核：① 编译原理「安徽大学12-13编译原理B补考..doc」实际为2012-2013第一学期B卷空白题面（未含答案），「12-13-B.pdf」为同卷答案，文件名「补考」待核；'
        '② 工程经济学「期中考试试题 202410」含答案，年份按2024、学期未标；'
        '③ 自然语言处理第二章词法分析保留旧版与2026版两份；'
        '④ 计算机图形学模拟试题 A（docx）与模拟试题和答案（pdf）内容不同，均保留；'
        '⑤ 计算机图形学基础两份课后答案均带 copyright_review_book 标记，按教材保留；'
        '⑥ 智能控制理论期末复习为 rar 压缩包，未解包核验；'
        '⑦ 算法分析第二次实验 BinarySearch 的 .m/.asv 同哈希合并为一条，按 ext=.asv 命名。'
    ),
    'course_map': {},
    'materials': out,
}
os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
json.dump(result, open(OUT_PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('wrote', OUT_PATH, 'count', len(out))
