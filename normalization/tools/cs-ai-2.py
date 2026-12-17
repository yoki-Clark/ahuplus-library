# -*- coding: utf-8 -*-
"""cs-ai-2 批次精细化整理：生成 normalization/batches/cs-ai-2.json。

代码/工程/数据集目录保留原相对结构（subdir），文档类统一命名。
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IN_PATH = os.path.join(ROOT, 'normalization', 'batches_input', 'cs-ai-2.json')
OUT_PATH = os.path.join(ROOT, 'normalization', 'batches', 'cs-ai-2.json')
TYPE_DIR = {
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
BAD_CHARS = set('<>:"/\\|?*')


def dirname(rel):
    return rel.rsplit('/', 1)[0] if '/' in rel else ''


def basename(rel):
    return rel.rsplit('/', 1)[-1]


def fix_ext_case(name, ext):
    if ext and ext != '(none)':
        if not name.lower().endswith(ext.lower()):
            raise ValueError(f'ext mismatch {name!r} {ext!r}')
        if not name.endswith(ext):
            name = name[:-len(ext)] + ext.lower()
    return name


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    inp = json.load(open(IN_PATH, encoding='utf-8'))
    ms = inp['materials']
    out = {}
    notes_by_course = defaultdict(list)

    def put(m, typ, name=None, volume='', period='', year='', subdir='',
            dedupe_key='', duplicate_of=''):
        if name is None:
            name = basename(m['relpath'])
        name = fix_ext_case(name, m['ext'])
        if not name or name.strip() != name or any(c in name for c in BAD_CHARS) \
                or name.startswith('.') or name.endswith('.'):
            raise ValueError(f'bad name {name!r} for {m["course"]} {m["relpath"]}')
        if typ not in TYPE_DIR:
            raise ValueError(f'bad type {typ!r}')
        if subdir:
            if subdir.startswith('/') or '..' in subdir.split('/') \
                    or any(c in subdir for c in '<>:"\\|?*'):
                raise ValueError(f'bad subdir {subdir!r}')
        out[m['id']] = {
            'type': typ,
            'volume': volume,
            'period': period,
            'year': year,
            'subdir': subdir,
            'name': name,
            'dedupe_key': dedupe_key,
            'duplicate_of': duplicate_of,
        }

    # ---------- 数字图像处理 ----------
    dip_ppt = {
        'DIP1-Introduction.ppt': '第01章_Introduction_课件.ppt',
        'DIP2_Digital Image Fundamentals.ppt': '第02章_Digital_Image_Fundamentals_课件.ppt',
        'DIP3_Image Enhancement in the Spatial Domain.ppt': '第03章_Image_Enhancement_in_the_Spatial_Domain_课件.ppt',
        'DIP4_Image Enhancement in the Frequency Domain.ppt': '第04章_Image_Enhancement_in_the_Frequency_Domain_课件.ppt',
        'DIP5_Image Restoration.ppt': '第05章_Image_Restoration_课件.ppt',
        'DIP6_ Color Image Processing.ppt': '第06章_Color_Image_Processing_课件.ppt',
    }
    dip_hw = {
        'Homework/DIP作业参考答案.zip': ('习题与答案', '数字图像处理_作业参考答案.zip'),
        'Homework/作业1-DIP1-Introduction.doc': ('习题与答案', '数字图像处理_作业1_Introduction.doc'),
        'Homework/作业2-DIP2-Digital Image Fundamentals.doc': ('习题与答案', '数字图像处理_作业2_Digital_Image_Fundamentals.doc'),
        'Homework/作业3-dip3-image enhancement in the spatial domain(1).doc': ('习题与答案', '数字图像处理_作业3_Image_Enhancement_in_the_Spatial_Domain.doc'),
        'Homework/作业4-DIP4-Image enhancement in the frequency domain.doc': ('习题与答案', '数字图像处理_作业4_Image_Enhancement_in_the_Frequency_Domain.doc'),
        'Homework/作业5-DIP5-Image restoration-5.doc': ('习题与答案', '数字图像处理_作业5_Image_Restoration.doc'),
        '试卷/A.doc': ('试卷', '数字图像处理_A卷_试卷.doc'),
        '试卷/A1.doc': ('答案与解析', '数字图像处理_A卷_答案.doc'),
        '试卷/B.doc': ('试卷', '数字图像处理_B卷_试卷.doc'),
        '试卷/B1.doc': ('答案与解析', '数字图像处理_B卷_答案.doc'),
        '试卷/DIP复习提纲.docx': ('笔记与复习', '数字图像处理_复习提纲.docx'),
        '试卷/DIP数字图像处理练习.pdf': ('习题与答案', '数字图像处理_练习.pdf'),
        '试卷/数字图像简答.pdf': ('习题与答案', '数字图像处理_简答题.pdf'),
        '试卷/新简答.docx': ('习题与答案', '数字图像处理_新简答.docx'),
        'DIPTest.docx': ('习题与答案', '数字图像处理_DIPTest.docx'),
        'Digital Image Processing -Gonzalez E Woods (4Nd Ed).pdf': ('教材', 'Digital_Image_Processing_Gonzalez_E_Woods_4th_Ed.pdf'),
        'Digital image Prcssing.docx': ('笔记与复习', 'Digital_Image_Prcssing_笔记.docx'),
        '数字图像处理(期中).docx': ('笔记与复习', '数字图像处理_期中笔记.docx'),
        '数字图像处理_第三版_中_冈萨雷斯.pdf': ('教材', '数字图像处理_第三版_中_冈萨雷斯.pdf'),
        '数字图像处理期末范围详解.docx': ('笔记与复习', '数字图像处理_期末范围详解.docx'),
        'readme.md': ('其他', 'README.md'),
    }
    dip_dup = {'试卷/A.doc': '数字图像处理||||A卷', '试卷/A1.doc': '数字图像处理||||A卷',
               '试卷/B.doc': '数字图像处理||||B卷', '试卷/B1.doc': '数字图像处理||||B卷'}
    for m in ms:
        if m['course'] != '数字图像处理':
            continue
        rel = m['relpath']
        if rel == '实验/实验四/学号 姓名（DIP实验报告4）.docx':
            put(m, '作业与实验', 'DIP实验报告4_模板.docx')
        elif rel.startswith('作业/chapter') or rel.startswith('实验/'):
            name = basename(rel)
            if m['ext'] != '(none)' and not name.lower().endswith(m['ext'].lower()):
                # 精确去重合并了同内容的 ho_filter.asv / ho_filter.m，catalog ext 为 .asv
                name = name.rsplit('.', 1)[0] + m['ext']
            put(m, '代码与项目', name, subdir=dirname(rel))
        elif rel.startswith('PPT/'):
            key = basename(rel)
            put(m, '课件', dip_ppt[key])
        elif rel.startswith('Homework/') or rel in dip_hw:
            if rel in dip_hw:
                typ, name = dip_hw[rel]
                put(m, typ, name, dedupe_key=dip_dup.get(rel, ''))
            else:
                raise ValueError(f'unhandled DIP {rel}')
        else:
            raise ValueError(f'unhandled DIP {rel}')

    # ---------- 计算机控制系统 ----------
    cc_exam = {
        '历年试卷/2023-2024 计控期末试卷/安徽大学2023-2024学年第二学期《计算机控制系统》期末考试试卷（A卷）.pdf':
            ('试卷', '2023-2024学年_第二学期_期末_计算机控制系统_A卷_试卷.pdf'),
        '历年试卷/2023-2024 计控期末试卷/2023-2024 计控期末试卷(考后回忆版).pdf':
            ('试卷', '2023-2024学年_第二学期_期末_计算机控制系统_A卷_试卷_回忆版.pdf'),
        '历年试卷/2023-2024 计控期末试卷/2023-2024 计控期末试卷答案(考后回忆版).pdf':
            ('答案与解析', '2023-2024学年_第二学期_期末_计算机控制系统_A卷_答案_回忆版.pdf'),
        '历年试卷/2023-2024 计控期末试卷/README.md':
            ('其他', 'README.md'),
    }
    for m in ms:
        if m['course'] != '计算机控制系统':
            continue
        rel = m['relpath']
        if rel.startswith('CSS ToolBox For AHU-AI/'):
            put(m, '代码与项目', basename(rel), subdir=dirname(rel))
        elif rel.startswith('实验/'):
            put(m, '代码与项目', basename(rel), subdir='实验')
        elif rel in cc_exam:
            typ, name = cc_exam[rel]
            kw = {}
            if typ in ('试卷', '答案与解析'):
                kw = dict(period='期末', year='2023-2024',
                          dedupe_key='计算机控制系统|2023-2024|第二学期|期末|A卷')
            if typ == '其他':
                kw = dict(subdir='历年试卷/2023-2024 计控期末试卷')
            put(m, typ, name, **kw)
        elif rel == 'README.md':
            put(m, '其他', 'README.md')
        elif rel == '计算机控制系统笔记(第二版).pdf':
            put(m, '笔记与复习', '计算机控制系统笔记_第二版.pdf')
        elif rel.startswith('笔记/'):
            sub = rel[len('笔记/'):]
            if sub.startswith('img/'):
                put(m, '笔记与复习', basename(rel), subdir='笔记/img')
            elif sub.startswith('MarkDown版本/'):
                # 合并到 笔记/ 下，使 Markdown 中的 img/... 相对链接可解析
                put(m, '笔记与复习', basename(rel), subdir='笔记')
            elif sub.startswith('计控笔记(第二版).'):
                suffix = sub[len('计控笔记(第二版).'):]
                put(m, '笔记与复习', f'计控笔记_第二版.{suffix}', subdir='笔记')
            else:
                put(m, '笔记与复习', basename(rel), subdir='笔记')
        else:
            raise ValueError(f'unhandled 计控 {rel}')
    notes_by_course['计算机控制系统'].append('笔记/MarkDown版本 的 10 篇 Markdown 合并到 笔记/ 目录，使其中 img/... 相对链接与 笔记/img/ 一致；计控笔记 LaTeX 源码与编译产物保留在 笔记/。')

    # ---------- 自动控制原理 ----------
    ac_exam = {
        '其他学院参考试卷/21-22学年自动控制原理期末考试.pdf':
            ('试卷', '2021-2022学年_期末_自动控制原理_试卷.pdf', '2021-2022', '期末', '自动控制原理|2021-2022||期末|'),
        '本学院试卷/23-24自控期中考试.pdf':
            ('试卷', '2023-2024学年_期中_自动控制原理_试卷.pdf', '2023-2024', '期中', '自动控制原理|2023-2024||期中|'),
        '本学院试卷/23-24自控期末复习题.pdf':
            ('习题与答案', '2023-2024学年_期末_自动控制原理_复习题.pdf', '2023-2024', '期末', ''),
    }
    for m in ms:
        if m['course'] != '自动控制原理':
            continue
        rel = m['relpath']
        if rel == 'README.md':
            put(m, '其他', 'README.md')
        elif rel == '笔记/README.md':
            put(m, '其他', 'README.md', subdir='笔记')
        elif rel in ac_exam:
            typ, name, year, period, dk = ac_exam[rel]
            put(m, typ, name, year=year, period=period, dedupe_key=dk)
        elif rel.startswith('笔记/自动控制原理/picture/'):
            put(m, '笔记与复习', basename(rel), subdir='笔记/自动控制原理/picture')
        elif rel.startswith('笔记/自动控制原理/'):
            put(m, '笔记与复习', basename(rel), subdir='笔记/自动控制原理')
        elif rel == '自动控制原理笔记(第一版).pdf':
            put(m, '笔记与复习', '自动控制原理笔记_第一版.pdf')
        else:
            raise ValueError(f'unhandled 自控 {rel}')

    # ---------- 程序算法设计 ----------
    algo_ppt = {
        '1迷宫问题/迷宫问题-20230307-最终版.pptx': '迷宫问题_课件.pptx',
        '2银行业务模拟问题/实验2-银行业务模拟系统.pptx': '实验2_银行业务模拟系统_课件.pptx',
        '3哈夫曼编码/实验3-哈夫曼树编码解码-第1次课.pptx': '实验3_哈夫曼树编码解码_课件.pptx',
        '4最短路径/ex3-3.2-遥感影像坐标配准与信息提取（矢量化）.pptx': '遥感影像坐标配准与信息提取_课件.pptx',
        '4最短路径/实验4-旅游景点咨询系统的设计与实现.pptx': '实验4_旅游景点咨询系统的设计与实现_课件.pptx',
        '4最短路径/实验4-最短路径算法及应用.pptx': '实验4_最短路径算法及应用_课件.pptx',
        '5哈希表/实验5-通讯录查询系统的设计与实现.pptx': '实验5_通讯录查询系统的设计与实现_课件.pptx',
    }
    for m in ms:
        if m['course'] != '程序算法设计':
            continue
        rel = m['relpath']
        if rel == 'Readme.md':
            put(m, '其他', 'README.md')
        elif rel in algo_ppt:
            put(m, '课件', algo_ppt[rel])
        elif '/' in rel:
            put(m, '代码与项目', basename(rel), subdir=dirname(rel))
        else:
            raise ValueError(f'unhandled 程序算法设计 {rel}')

    # ---------- 人工智能 ----------
    for m in ms:
        if m['course'] != '人工智能':
            continue
        rel = m['relpath']
        if rel.startswith('dataset/'):
            name = basename(rel)
            put(m, '代码与项目', name, subdir=dirname(rel))
        elif re.match(r'^25xia人工智能(\d+)_(.+)\.pdf$', rel):
            mm = re.match(r'^25xia人工智能(\d+)_(.+)\.pdf$', rel)
            num, topic = mm.group(1), mm.group(2)
            put(m, '课件', f'第{int(num):02d}章_{topic}_课件.pdf')
        elif rel == '人工智能实验所附材料.pdf':
            put(m, '作业与实验', rel)
        elif rel == '本科人工智能实验-2023年.pdf':
            put(m, '作业与实验', '本科人工智能实验_2023年.pdf')
        else:
            raise ValueError(f'unhandled 人工智能 {rel}')

    # ---------- 机器人运动控制 ----------
    rob_exam = {
        '历年试卷/2023-2024机器人运动控制A卷.pdf': ('试卷', '2023-2024学年_期末_机器人运动控制_A卷_试卷.pdf', 'A卷'),
        '历年试卷/2023-2024机器人运动控制A卷答案.pdf': ('答案与解析', '2023-2024学年_期末_机器人运动控制_A卷_答案.pdf', 'A卷'),
        '历年试卷/2023-2024机器人运动控制B卷.pdf': ('试卷', '2023-2024学年_期末_机器人运动控制_B卷_试卷.pdf', 'B卷'),
        '历年试卷/2023-2024机器人运动控制B卷答案.pdf': ('答案与解析', '2023-2024学年_期末_机器人运动控制_B卷_答案.pdf', 'B卷'),
    }
    rob_notes = {
        '重点整理/2024年重点整理/2023-2024机器人运动控制 期末考试.pptx': '2023-2024学年_期末_机器人运动控制_重点整理.pptx',
        '重点整理/2024年重点整理/机器人运动控制重点整理.pdf': '机器人运动控制_重点整理_2024.pdf',
        '重点整理/2024年重点整理/机器人运动控制重点整理.tex': '机器人运动控制_重点整理_2024.tex',
        '重点整理/2024年重点整理/机器人运动控制重点最终版.docx': '机器人运动控制_重点整理_2024.docx',
        '重点整理/2024年重点整理/重点补充.pdf': '机器人运动控制_重点补充_2024.pdf',
        '重点整理/2025年重点整理/2025年机器人运动控制考试重点 .docx': '2025年_机器人运动控制_考试重点.docx',
    }
    for m in ms:
        if m['course'] != '机器人运动控制':
            continue
        rel = m['relpath']
        if rel in rob_exam:
            typ, name, juan = rob_exam[rel]
            put(m, typ, name, year='2023-2024', period='期末',
                dedupe_key=f'机器人运动控制|2023-2024||期末|{juan}')
        elif rel == '历年试卷/README.md':
            put(m, '其他', 'README.md', subdir='历年试卷')
        elif rel.startswith('笔记/img/'):
            put(m, '笔记与复习', basename(rel), subdir='笔记/img')
        elif rel.startswith('笔记/'):
            put(m, '笔记与复习', basename(rel), subdir='笔记')
        elif rel in rob_notes:
            put(m, '笔记与复习', rob_notes[rel])
        else:
            raise ValueError(f'unhandled 机器人运动控制 {rel}')

    # ---------- 系统环境编程 ----------
    for m in ms:
        if m['course'] != '系统环境编程':
            continue
        rel = m['relpath']
        if rel == 'README.md':
            put(m, '其他', 'README.md')
        elif rel == '第二次实验/系统环境第二次实验.docx':
            put(m, '作业与实验', '系统环境编程_第二次实验.docx')
        elif rel == '第三次实验/系统环境第三次实验.docx':
            put(m, '作业与实验', '系统环境编程_第三次实验.docx')
        elif rel == '第五次实验/系统环境第五次实验.docx':
            put(m, '作业与实验', '系统环境编程_第五次实验.docx')
        elif '/' in rel:
            put(m, '代码与项目', basename(rel), subdir=dirname(rel))
        else:
            raise ValueError(f'unhandled 系统环境编程 {rel}')

    # ---------- 数值分析 ----------
    na_ppt = {
        'PPT/曲线拟合和函数逼近案例.pdf': '曲线拟合和函数逼近案例_课件.pdf',
        'PPT/第3章 线性方程组的解法.pptx': '第03章_线性方程组的解法_课件.pptx',
        'PPT/第4章 插值法.pptx': '第04章_插值法_课件.pptx',
        'PPT/第5章 曲线拟合.pptx': '第05章_曲线拟合_课件.pptx',
    }
    na_extra_slides = {
        '课外补充和一些代码/Grout分解.pptx': 'Grout分解_课件.pptx',
        '课外补充和一些代码/m关系式.pptx': 'm关系式_课件.pptx',
        '课外补充和一些代码/斯蒂芬森（steffensen）加速迭代法.pptx': '斯蒂芬森加速迭代法_课件.pptx',
        '课外补充和一些代码/等距节点牛顿插值公式.pptx': '等距节点牛顿插值公式_课件.pptx',
        '课外补充和一些代码/中国剩余定理与拉格朗日插值公式.pdf': '中国剩余定理与拉格朗日插值公式_课件.pdf',
        '课外补充和一些代码/线性方程组迭代法案例.pdf': '线性方程组迭代法案例_课件.pdf',
    }
    for m in ms:
        if m['course'] != '数值分析':
            continue
        rel = m['relpath']
        if rel in na_ppt:
            put(m, '课件', na_ppt[rel])
        elif rel == '试卷/数值分析2023-2024期中考试(人工智能学院).pdf':
            put(m, '试卷', '2023-2024学年_期中_数值分析_试卷.pdf',
                year='2023-2024', period='期中', dedupe_key='数值分析|2023-2024||期中|')
        elif rel in na_extra_slides:
            put(m, '课件', na_extra_slides[rel])
        elif rel == '课外补充和一些代码/牛顿-拉弗森迭代方法由来.docx':
            put(m, '笔记与复习', '牛顿-拉弗森迭代方法由来.docx')
        elif rel == '课外补充和一些代码/说明.txt':
            put(m, '其他', '说明.txt')
        elif rel.startswith('课外补充和一些代码/'):
            put(m, '代码与项目', basename(rel), subdir='课外补充和一些代码')
        else:
            raise ValueError(f'unhandled 数值分析 {rel}')
    notes_by_course['数值分析'].append('课外补充目录中 MATLAB/Python 代码说明 Word 与代码截图放代码与项目（subdir=课外补充和一些代码）；补充专题 PPT/PDF 放课件，牛顿-拉弗森方法由来放笔记与复习。')

    # ---------- 软件工程 ----------
    se_ppt = {
        '第一章+软件工程综述 .pptx': '第01章_软件工程综述_课件.pptx',
        '第二章++软件过程 .pptx': '第02章_软件过程_课件.pptx',
        '第三章+可行性研究 .pptx': '第03章_可行性研究_课件.pptx',
        '第四章+结构化需求分析 .pptx': '第04章_结构化需求分析_课件.pptx',
        '第五章+结构化软件设计.pptx': '第05章_结构化软件设计_课件.pptx',
        '第六章++面向对象的需求分析.pptx': '第06章_面向对象的需求分析_课件.pptx',
        '第七章+面向对象的设计.pptx': '第07章_面向对象的设计_课件.pptx',
    }
    se_exam = {
        '2008-2009安徽大学软件工程试题(含答案).doc': ('试卷', '2008-2009学年_软件工程_试卷及答案.doc', '2008-2009', '软件工程|2008-2009|||'),
        '2012-2013安徽大学软件工程A卷.doc': ('试卷', '2012-2013学年_软件工程_A卷_试卷.doc', '2012-2013', '软件工程|2012-2013|||A卷'),
        '软件工程安徽大学试题A.doc': ('试卷', '软件工程_A卷_试卷.doc', '', '软件工程||||A卷'),
    }
    se_other = {
        'GBT8567-2006计算机软件产品开发文件编制指南.pdf': ('教材', 'GBT8567-2006计算机软件产品开发文件编制指南.pdf'),
        '《软件工程》思维导图 .pdf': ('笔记与复习', '软件工程_思维导图.pdf'),
        '软件工程-课堂练习与参考答案.pdf': ('习题与答案', '软件工程_课堂练习与参考答案.pdf'),
        '软件工程例题...pdf': ('习题与答案', '软件工程_例题.pdf'),
        '软件工程导论(第六版)张海藩-牟永敏课后习题答案.doc': ('习题与答案', '软件工程导论_第六版_课后习题答案.doc'),
        '软件工程操作题.pdf': ('习题与答案', '软件工程_操作题.pdf'),
        '综合实验报告模板.docx': ('文书与模板', '综合实验报告_模板.docx'),
        '周例会的会议纪要.docx': ('文书与模板', '周例会_会议纪要.docx'),
        '软工各类文档.pdf': ('文书与模板', '软工各类文档.pdf'),
    }
    se_hw = {
        '习题一参考答案.docx': '软件工程_习题一_参考答案.docx',
        '习题二参考答案.docx': '软件工程_习题二_参考答案.docx',
        '习题三参考答案.docx': '软件工程_习题三_参考答案.docx',
        '习题四参考答案.docx': '软件工程_习题四_参考答案.docx',
        '习题五参考答案.docx': '软件工程_习题五_参考答案.docx',
        '习题六参考答案1.docx': '软件工程_习题六_参考答案.docx',
        '习题七参考答案.docx': '软件工程_习题七_参考答案.docx',
        '习题八参考答案.docx': '软件工程_习题八_参考答案.docx',
        '习题九参考答案.docx': '软件工程_习题九_参考答案.docx',
        '习题十参考答案.docx': '软件工程_习题十_参考答案.docx',
        '习题十一参考答案.docx': '软件工程_习题十一_参考答案.docx',
    }
    for m in ms:
        if m['course'] != '软件工程':
            continue
        rel = m['relpath']
        if rel in se_ppt:
            put(m, '课件', se_ppt[rel])
        elif rel in se_exam:
            typ, name, year, dk = se_exam[rel]
            put(m, typ, name, year=year, dedupe_key=dk)
        elif rel in se_hw:
            put(m, '习题与答案', se_hw[rel])
        elif rel in se_other:
            typ, name = se_other[rel]
            put(m, typ, name)
        else:
            raise ValueError(f'unhandled 软件工程 {rel}')

    # ---------- 离散时间序列分析 ----------
    for m in ms:
        if m['course'] != '离散时间序列分析':
            continue
        rel = m['relpath']
        if rel == 'readme.md':
            put(m, '其他', 'README.md')
        elif rel.startswith('PPT/'):
            b = basename(rel)
            if m['ext'] == '.ppt':
                if b.startswith('导引_'):
                    name = '导引_离散时间系统分析_课件.ppt'
                else:
                    mm = re.match(r'^(第[一二三四五]章)_离散时间系统分析课程\.ppt$', b)
                    if not mm:
                        raise ValueError(f'unhandled 离散 ppt {b}')
                    name = f'{mm.group(1)}_离散时间系统分析_课件.ppt'
                put(m, '课件', name)
            else:
                put(m, '代码与项目', b, subdir='PPT')
        elif rel.startswith('习题解答/'):
            b = basename(rel)
            mm = re.match(r'^习题解答 (第[一二三四五]章)_离散时间系统分析课程\.ppt$', b)
            if not mm:
                raise ValueError(f'unhandled 离散 习题 {b}')
            put(m, '习题与答案', f'{mm.group(1)}_习题解答.ppt')
        else:
            raise ValueError(f'unhandled 离散 {rel}')

    # ---------- 深度学习 ----------
    dl_map = {
        'chap02-机器学习概述-王逍.pptx': ('课件', '第02章_机器学习概述_课件.pptx'),
        'chap03-线性模型.pptx': ('课件', '第03章_线性模型_课件.pptx'),
        'chap04-前馈神经网络.pptx': ('课件', '第04章_前馈神经网络_课件.pptx'),
        'chap08-注意力机制与外部记忆_20231008183651.pdf': ('课件', '第08章_注意力机制与外部记忆_课件.pdf'),
        '第12讲-基于大模型的提示学习_20231117211242.pdf': ('课件', '第12讲_基于大模型的提示学习_课件.pdf'),
        '第六讲-网络优化与正则化_20231013160833.pdf': ('课件', '第06讲_网络优化与正则化_课件.pdf'),
        '第七讲-深度生成式模型 Part-I_20231013183810.pdf': ('课件', '第07讲_深度生成式模型_Part-I_课件.pdf'),
        '第七讲-深度生成式模型 Part-II_20231020222046.pdf': ('课件', '第07讲_深度生成式模型_Part-II_课件.pdf'),
        '第十一讲-深度强化学习-Deep-Reinforcement-Learning_20231111101902.pdf': ('课件', '第11讲_深度强化学习_课件.pdf'),
        '视觉跟踪：从单模态到多模态_20231117211248.pdf': ('课件', '视觉跟踪_从单模态到多模态_课件.pdf'),
        'SNN-AHU-王逍-20231103215922.pdf': ('课件', 'SNN_Spiking_Neural_Networks_课件.pdf'),
        'UnderstandingDeepLearning_23_10_23_C.pdf': ('教材', 'Understanding_Deep_Learning.pdf'),
    }
    dl_exp = {
        '深度学习实验--- PART 1 (13-18).docx': '深度学习实验_PART1.docx',
        '深度学习实验--- PART 2 (14-18).docx': '深度学习实验_PART2.docx',
        '深度学习实验--- PART 3 (15-18).docx': '深度学习实验_PART3.docx',
        '深度学习实验--- PART 4 (16-18).docx': '深度学习实验_PART4.docx',
        '深度学习实验--- PART 5 (17-18).docx': '深度学习实验_PART5.docx',
        '深度学习实验--- part 6 (18-18).docx': '深度学习实验_PART6.docx',
    }
    for m in ms:
        if m['course'] != '深度学习':
            continue
        rel = m['relpath']
        if rel in dl_map:
            typ, name = dl_map[rel]
            put(m, typ, name)
        elif rel in dl_exp:
            put(m, '作业与实验', dl_exp[rel])
        else:
            raise ValueError(f'unhandled 深度学习 {rel}')
    notes_by_course['深度学习'].append('课件/实验文档文件名中的教师姓名与时间戳已去除；SNN 幻灯片按内容命名。')

    # ---------- Python ----------
    py_exp = {
        'Python 第一次上机实验.docx': 'Python_第一次上机实验.docx',
        'Python 第二次上机实验.docx': 'Python_第二次上机实验.docx',
        'Python 第三次上机实验.docx': 'Python_第三次上机实验.docx',
        'Python 第四次上机实验.docx': 'Python_第四次上机实验.docx',
        'Python第五次上机实验.docx': 'Python_第五次上机实验.docx',
        'Python第六次上机实验.pdf': 'Python_第六次上机实验.pdf',
        'python大作业.docx': 'Python_大作业.docx',
    }
    for m in ms:
        if m['course'] != 'Python':
            continue
        rel = m['relpath']
        if rel == 'README.md':
            put(m, '其他', 'README.md')
        elif rel in py_exp:
            put(m, '作业与实验', py_exp[rel])
        elif rel.startswith('大作业/'):
            put(m, '代码与项目', basename(rel), subdir='大作业')
        elif re.match(r'^实验[1-6]\.py$', rel):
            put(m, '代码与项目', basename(rel))
        else:
            raise ValueError(f'unhandled Python {rel}')

    # ---------- 智能控制 ----------
    ic_ppt = {
        '安徽大学ppt/第一章  概论(1).ppt': '第一章_概论_课件.ppt',
        '安徽大学ppt/第二章 递阶控制系统(1).ppt': '第二章_递阶控制系统_课件.ppt',
        '安徽大学ppt/第三章 专家控制系统(1).ppt': '第三章_专家控制系统_课件.ppt',
        '安徽大学ppt/第四章 模糊控制系统(1).ppt': '第四章_模糊控制系统_课件.ppt',
        '安徽大学ppt/第五章  神经控制系统-修订版.ppt': '第五章_神经控制系统_课件.ppt',
        '安徽大学ppt/第六章 学习控制系统-修订版.ppt': '第六章_学习控制系统_课件.ppt',
        '安徽大学ppt/第七章 分布式控制系统-修订版.ppt': '第七章_分布式控制系统_课件.ppt',
        '安徽大学ppt/第八章  进化控制与免疫控制-修订版.ppt': '第八章_进化控制与免疫控制_课件.ppt',
    }
    for m in ms:
        if m['course'] != '智能控制':
            continue
        rel = m['relpath']
        if rel == 'readme.md':
            put(m, '其他', 'README.md')
        elif rel in ic_ppt:
            put(m, '课件', ic_ppt[rel])
        elif rel == '[智能控制（第4版）][刘金琨][电子课件].rar':
            put(m, '课件', '智能控制_第4版_刘金琨_电子课件.rar')
        elif rel == '智能控制_202501090048_29525.pdf':
            put(m, '笔记与复习', '智能控制_第一章_概论_笔记.pdf')
        elif rel == '智能控制_202501090053_49399.pdf':
            put(m, '笔记与复习', '智能控制_第四章_模糊控制系统_笔记.pdf')
        elif rel == '智能控制作业 (1).pdf':
            put(m, '习题与答案', '智能控制_作业1.pdf')
        elif rel == '智能控制作业 2).pdf':
            put(m, '习题与答案', '智能控制_作业2.pdf')
        elif rel == '智能控制原理与应用（第3版）.zip':
            put(m, '教材', '智能控制原理与应用_第3版.zip')
        elif rel == '范围-复习-智能控制-2025.pdf':
            put(m, '笔记与复习', '智能控制_2025_复习范围.pdf')
        else:
            raise ValueError(f'unhandled 智能控制 {rel}')

    # ---------- 数据库原理 ----------
    for m in ms:
        if m['course'] != '数据库原理':
            continue
        rel = m['relpath']
        if rel == '2025-2026-2-数据库原理期末考试试卷（A卷）大致题型.pdf':
            put(m, '试卷', '2025-2026学年_第二学期_期末_数据库原理_A卷_试卷_大致题型.pdf',
                year='2025-2026', period='期末', dedupe_key='数据库原理|2025-2026|第二学期|期末|A卷')
        elif rel == '24级人工智能-数据库实验期末随堂测试.zip':
            put(m, '试卷', '2025-2026学年_第二学期_期末_数据库实验_随堂测试.zip',
                year='2025-2026', period='期末', dedupe_key='数据库实验|2025-2026|第二学期|期末|随堂测试')
        elif re.match(r'^chp\d+(-\d+)? ?\.ppt$', rel):
            mm = re.match(r'^chp(\d+)(?:-(\d+))? ?\.ppt$', rel)
            ch, part = mm.group(1), mm.group(2)
            name = f'第{int(ch):02d}章' + (f'_{part}' if part else '') + '_课件.ppt'
            put(m, '课件', name)
        else:
            raise ValueError(f'unhandled 数据库原理 {rel}')

    # ---------- 凸优化 ----------
    for m in ms:
        if m['course'] != '凸优化':
            continue
        rel = m['relpath']
        if rel == 'README.md':
            put(m, '其他', 'README.md')
        elif rel == '2023大作业要求.pdf':
            put(m, '作业与实验', '凸优化_2023_大作业要求.pdf')
        elif rel == '2024-2025学年第二学期《最优化方法》期末考试A卷.pdf':
            put(m, '试卷', '2024-2025学年_第二学期_期末_最优化方法_A卷_试卷.pdf',
                year='2024-2025', period='期末', dedupe_key='最优化方法|2024-2025|第二学期|期末|A卷')
        elif rel == '2025-2026-1最优化方法期末试卷A卷（考生回忆版）.pdf':
            put(m, '试卷', '2025-2026学年_第一学期_期末_最优化方法_A卷_试卷_考生回忆版.pdf',
                year='2025-2026', period='期末', dedupe_key='最优化方法|2025-2026|第一学期|期末|A卷')
        elif rel == '2025-2026学年第1学期《优化理论及应用》期末考试试卷.pdf':
            put(m, '试卷', '2025-2026学年_第一学期_期末_优化理论及应用_试卷.pdf',
                year='2025-2026', period='期末', dedupe_key='优化理论及应用|2025-2026|第一学期|期末|')
        elif rel.startswith('22级证明凸函数的那一题'):
            b = basename(rel)
            n = {'IMG_20230918_211910.jpg': 1, 'IMG_20230919_002737.jpg': 2, 'IMG_20230919_002940.jpg': 3}[b]
            put(m, '答案与解析', f'凸函数证明题_解答_{n}.jpg')
        elif rel == '24级凸优化重点内容.pdf':
            put(m, '笔记与复习', '凸优化_2024_重点内容.pdf')
        elif rel == 'Convex Optimization 教材课后答案_36537.pdf':
            put(m, '习题与答案', 'Convex_Optimization_教材课后答案.pdf')
        elif rel == 'cvxslides_2023.pdf':
            put(m, '课件', 'cvxslides_2023_课件.pdf')
        elif rel == '凸优化期末复习笔记.pdf':
            put(m, '笔记与复习', '凸优化_期末复习笔记.pdf')
        elif rel == '王晗宇凸优化大作业教程.pdf':
            put(m, '作业与实验', '凸优化_大作业教程.pdf')
        else:
            raise ValueError(f'unhandled 凸优化 {rel}')
    notes_by_course['凸优化'].append('22级凸函数证明题 3 张图片按解答归档并去除姓名目录；《最优化方法》《优化理论及应用》试卷保留原课程名，不并入课程名。')

    # ---------- 智能机器人系统综合训练 ----------
    for m in ms:
        if m['course'] != '智能机器人系统综合训练':
            continue
        rel = m['relpath']
        put(m, '代码与项目', basename(rel), subdir=dirname(rel))

    # ---------- 系统硬件综合训练 ----------
    hw_map = {
        'MIPS32指令手册.pdf': ('教材', 'MIPS32指令手册.pdf'),
        'MIPS指令集.pdf': ('教材', 'MIPS指令集.pdf'),
        'Mars4_5.jar': ('代码与项目', 'Mars4_5.jar'),
        'cs3410.jar': ('代码与项目', 'cs3410.jar'),
        'mips-probe.jar': ('代码与项目', 'mips-probe.jar'),
        'README.txt': ('其他', 'README.txt'),
        '硬件综合训练课件1---任务和要求.pdf': ('课件', '硬件综合训练_课件1_任务和要求.pdf'),
        '硬件综合训练课件1---多周期微程序CPU.pdf': ('课件', '硬件综合训练_课件1_多周期微程序CPU.pdf'),
        '硬件综合训练课件2---多周期硬布线CPU.pdf': ('课件', '硬件综合训练_课件2_多周期硬布线CPU.pdf'),
    }
    for m in ms:
        if m['course'] != '系统硬件综合训练':
            continue
        rel = m['relpath']
        if rel in hw_map:
            typ, name = hw_map[rel]
            put(m, typ, name)
        else:
            raise ValueError(f'unhandled 系统硬件综合训练 {rel}')

    # ---------- 软件工程综合实践 ----------
    sep_map = {
        'README.md': ('其他', 'README.md'),
        '安装部署手册.docx': ('作业与实验', '安装部署手册.docx'),
        '数据字典.xlsx': ('作业与实验', '数据字典.xlsx'),
        '概要设计说明书v1.3.docx': ('作业与实验', '概要设计说明书_v1.3.docx'),
        '测试用例.xls': ('作业与实验', '测试用例.xls'),
        '用户使用手册.doc': ('作业与实验', '用户使用手册.doc'),
        '立项书v3.0.docx': ('作业与实验', '立项书_v3.0.docx'),
        '需求分析说明书v2.0.docx': ('作业与实验', '需求分析说明书_v2.0.docx'),
    }
    for m in ms:
        if m['course'] != '软件工程综合实践':
            continue
        rel = m['relpath']
        if rel in sep_map:
            typ, name = sep_map[rel]
            put(m, typ, name)
        else:
            raise ValueError(f'unhandled 软件工程综合实践 {rel}')

    # ---------- 机器人机械与结构设计 ----------
    rms_map = {
        '2024年重点/机器人结构重点完全版.docx': '机器人结构_重点完全版.docx',
        '2024年重点/机器人结构重点完全版.pdf': '机器人结构_重点完全版.pdf',
        '2024年重点/机器人结构重点补充.docx': '机器人结构_重点补充.docx',
        '2024年重点/机器人结构重点补充.pdf': '机器人结构_重点补充.pdf',
    }
    for m in ms:
        if m['course'] != '机器人机械与结构设计':
            continue
        rel = m['relpath']
        if rel in rms_map:
            put(m, '笔记与复习', rms_map[rel])
        else:
            raise ValueError(f'unhandled 机器人机械与结构设计 {rel}')

    # ---------- 软件构造 ----------
    sc_map = {
        'E21714067_石月_作业1.docx': '软件构造_作业1.docx',
        'E21714067_石月_作业2.docx': '软件构造_作业2.docx',
        'E21714067_石月_作业3.docx': '软件构造_作业3.docx',
        'E21714067_石月_软件构造大作业.pdf': '软件构造_大作业.pdf',
    }
    for m in ms:
        if m['course'] != '软件构造':
            continue
        rel = m['relpath']
        if rel in sc_map:
            put(m, '作业与实验', sc_map[rel])
        else:
            raise ValueError(f'unhandled 软件构造 {rel}')
    notes_by_course['软件构造'].append('4 个文件名中的学号与姓名已去除。')

    # ---------- PLC ----------
    for m in ms:
        if m['course'] != 'PLC':
            continue
        rel = m['relpath']
        if rel == 'PLC笔记.pdf':
            put(m, '笔记与复习', 'PLC_笔记.pdf')
        elif rel == 'README.md':
            put(m, '其他', 'README.md')
        else:
            raise ValueError(f'unhandled PLC {rel}')

    # ---------- 数字信号处理课程设计 ----------
    for m in ms:
        if m['course'] != '数字信号处理课程设计':
            continue
        rel = m['relpath']
        if rel.strip() == '课程设计一 .pptx':
            put(m, '作业与实验', '课程设计一.pptx')
        elif rel == '课程设计二.pptx':
            put(m, '作业与实验', '课程设计二.pptx')
        else:
            raise ValueError(f'unhandled 数字信号处理课程设计 {rel}')

    # ---------- 校验覆盖与路径冲突 ----------
    ids = {m['id'] for m in ms}
    if set(out) != ids:
        raise ValueError(f'coverage mismatch: missing={len(ids - set(out))} extra={len(set(out) - ids)}')
    paths = {}
    for m in ms:
        v = out[m['id']]
        parts = [m['category'], m['course'], TYPE_DIR[v['type']]]
        for k in ('volume', 'period', 'subdir'):
            if v[k]:
                parts.append(v[k])
        parts.append(v['name'])
        p = '/'.join(parts)
        if p in paths:
            raise ValueError(f'path collision: {p} <- {paths[p]} & {m["id"]}')
        paths[p] = m['id']
    # ext & bad chars
    for m in ms:
        v = out[m['id']]
        n = v['name']
        if m['ext'] and m['ext'] != '(none)' and not n.lower().endswith(m['ext'].lower()):
            raise ValueError(f'ext mismatch {m["id"]} {n} {m["ext"]}')

    notes_by_course['数字图像处理'].append(
        '作业/chapterX 与 实验/实验X 整个目录保留在代码与项目下（subdir=原路径），不拆分代码、图片、LaTeX 与数据包；'
        '实验四空白报告模板单列为作业与实验；ho_filter.m 与 ho_filter.asv 内容相同，catalog 精确去重后 ext=.asv，输出 ho_filter.asv。')
    extra = ' '.join(f'{co}: {ns}' for co, ns in notes_by_course.items())
    notes = {
        'batch': 'cs-ai-2',
        'notes': ('本批共 22 门课程：数字图像处理、计算机控制系统、自动控制原理、程序算法设计、人工智能、'
                  '机器人运动控制、系统环境编程、数值分析、软件工程、离散时间序列分析、深度学习、Python、'
                  '智能控制、数据库原理、凸优化、智能机器人系统综合训练、系统硬件综合训练、软件工程综合实践、'
                  '机器人机械与结构设计、软件构造、PLC、数字信号处理课程设计。'
                  '课程名沿用原 course，未做 course_map 合并。'
                  '代码/实验/数据集目录（MATLAB、Qt、C++、Python 数据集、LaTeX 工程与图像、路径规划工程等）'
                  '均用 subdir 保留原相对结构与文件名，不拆分相互依赖。'
                  '文档类按 11 类归档并统一命名；试卷按年份/学期/期次/卷型命名，答案单列答案与解析；'
                  '同一考试的多版本（正式 A 卷、考后回忆版、答案）用相同 dedupe_key 分组并全部保留，'
                  '无高度确定重复条目，duplicate_of 为 0。'
                  '个人学号/姓名从输出文件名中移除（软件构造 4 件、凸优化、深度学习等）。 '
                  + extra),
        'course_map': {},
        'materials': out,
    }
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(notes, f, ensure_ascii=False, indent=1)

    tc = Counter(v['type'] for v in out.values())
    print('written', OUT_PATH, 'count', len(out))
    print('types:', dict(tc.most_common()))
    dk = [v['dedupe_key'] for v in out.values() if v['dedupe_key']]
    print('dedupe_key entries', len(dk), 'groups', len(set(dk)))
    print('duplicate_of', sum(1 for v in out.values() if v['duplicate_of']))
    print('subdir entries', sum(1 for v in out.values() if v['subdir']))


if __name__ == '__main__':
    main()
