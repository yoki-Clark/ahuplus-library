# -*- coding: utf-8 -*-
"""Generate normalization/batches/computer-hardware.json.

Batch: 学科基础/计算机组成与微机原理 (微机原理 / 计算机组成原理 / 汇编语言)
- Keil C51 整树、课程设计/实验代码保留原相对目录作为 subdir。
- 文档按统一模板命名；试卷年份/学期以正文为准；同考试多版本用 dedupe_key。
"""
import json
import os
import re
import collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
INP = os.path.join(ROOT, 'normalization', 'batches_input', 'computer-hardware.json')
OUT = os.path.join(ROOT, 'normalization', 'batches', 'computer-hardware.json')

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


def exam(course, relpath, type_, name, year='', term='', period='', key_course='', paper=''):
    dk = ''
    if period or year or term or paper:
        dk = '|'.join([key_course or course, year, term, period, paper])
    add(course, relpath, type_, name, period=period, year=year, dedupe_key=dk)


# ---------------------------------------------------------------- 微机原理
C = '微机原理'

add(C, '07-专业课-微机原理与接口.pdf', '笔记与复习', '微机原理与接口_专业课笔记.pdf')
add(C, '09-简答题-微机原理与接口(3).pdf', '笔记与复习', '微机原理与接口_简答题笔记.pdf')
exam(C, '2020-2021第一学期单片机原理-A卷.pdf', '试卷',
     '2020-2021学年_第一学期_期末_单片机原理_A卷_试卷.pdf',
     year='2020-2021', term='第一学期', period='期末', key_course='单片机原理', paper='A卷')
exam(C, '2021-2022A卷.pdf', '试卷',
     '2021-2022学年_第一学期_期末_微机原理_A卷_试卷.pdf',
     year='2021-2022', term='第一学期', period='期末', key_course='微机原理', paper='A卷')
add(C, '8086笔记/微机原理.pdf', '笔记与复习', '微机原理_8086笔记.pdf')
add(C, '80X86微机原理及接口技术实验教程_2015学生版.pdf', '教材',
    '80X86微机原理及接口技术实验教程_2015_学生版.pdf')
add(C, '80X86微机原理及接口技术实验教程_2015教师版.pdf', '教材',
    '80X86微机原理及接口技术实验教程_2015_教师版.pdf')
add(C, 'NMC+单片机实验指导书.pdf', '教材', 'NMC+单片机实验指导书.pdf')
add(C, 'PITE用户手册_2015版.pdf', '教材', 'PITE用户手册_2015版.pdf')
add(C, 'README.md', '其他', 'README.md')
add(C, '《微机原理》作业.docx', '习题与答案', '微机原理_作业.docx')
add(C, '《微机原理》复习指南.docx', '笔记与复习', '微机原理_复习指南.docx')
add(C, '《微机原理及应用》期中考试复习指南.txt', '笔记与复习',
    '微机原理及应用_期中考试复习指南.txt')
add(C, '《微机原理及应用》课后作业及编程作业（部分）.docx', '习题与答案',
    '微机原理及应用_课后作业及编程作业_部分.docx')
add(C, '串口转USB使用说明.pdf', '其他', '串口转USB使用说明.pdf')
add(C, '单片机原理_填空题.doc', '习题与答案', '单片机原理_填空题.doc')
add(C, '单片机原理_综合应用题.doc', '习题与答案', '单片机原理_综合应用题.doc')
add(C, '单片机原理_选择题.doc', '习题与答案', '单片机原理_选择题.doc')
add(C, '单片机复习20.doc', '笔记与复习', '单片机_复习笔记.doc')
add(C, '复习题.doc', '习题与答案', 'MATLAB_复习题.doc')

exam(C, '微机原理08-09A卷+答案.doc', '试卷',
     '2008-2009学年_第一学期_期末_微机原理_A卷_试卷及答案.doc',
     year='2008-2009', term='第一学期', period='期末', key_course='微机原理', paper='A卷')
exam(C, '微机原理09-10A卷+答案.doc', '试卷',
     '2009-2010学年_第一学期_期末_微机原理_A卷_试卷及答案.doc',
     year='2009-2010', term='第一学期', period='期末', key_course='微机原理', paper='A卷')
exam(C, '微机原理11-12A.doc', '试卷',
     '2011-2012学年_第二学期_期末_微机原理_A卷_试卷.doc',
     year='2011-2012', term='第二学期', period='期末', key_course='微机原理', paper='A卷')
exam(C, '微机原理11-12A答案.doc', '答案与解析',
     '2011-2012学年_第二学期_期末_微机原理_A卷_答案.doc',
     year='2011-2012', term='第二学期', period='期末', key_course='微机原理', paper='A卷')
exam(C, '微机原理11-12B.doc', '试卷',
     '2011-2012学年_第二学期_期末_微机原理_B卷_试卷.doc',
     year='2011-2012', term='第二学期', period='期末', key_course='微机原理', paper='B卷')
exam(C, '微机原理11-12B答案.doc', '答案与解析',
     '2011-2012学年_第二学期_期末_微机原理_B卷_答案.doc',
     year='2011-2012', term='第二学期', period='期末', key_course='微机原理', paper='B卷')
exam(C, '微机原理13-14A.doc', '试卷',
     '2013-2014学年_第一学期_期末_微机原理_A卷_试卷.doc',
     year='2013-2014', term='第一学期', period='期末', key_course='微机原理', paper='A卷')
exam(C, '微机原理13-14A答案.doc', '答案与解析',
     '2013-2014学年_第一学期_期末_微机原理_A卷_答案.doc',
     year='2013-2014', term='第一学期', period='期末', key_course='微机原理', paper='A卷')
add(C, '微机原理2017-2018（习题）.docx', '习题与答案', '2017-2018学年_微机原理_习题.docx')
# 文件名写「试题-12」，正文实为 2020-2021 学年第一学期 A 卷
exam(C, '微机原理及应用试题-12.doc', '试卷',
     '2020-2021学年_第一学期_期末_微机原理_A卷_试卷.doc',
     year='2020-2021', term='第一学期', period='期末', key_course='微机原理', paper='A卷')
add(C, '微机原理及接口技术课后习题及参考答案.pdf', '习题与答案',
    '微机原理及接口技术_课后习题及参考答案.pdf')
add(C, '微机原理复习提纲2024.pdf', '笔记与复习', '微机原理_复习提纲2024.pdf')
add(C, '微机原理期中复习范围详解.docx', '笔记与复习', '微机原理_期中复习范围详解.docx')
add(C, '微机原理笔记(第二版).pdf', '笔记与复习', '微机原理笔记_第二版.pdf')
add(C, '微机原理试卷及答案A、B.txt', '其他', '微机原理试卷及答案A、B_链接.txt')
add(C, '汇编例题.docx', '习题与答案', '汇编例题.docx')
add(C, '随堂测new.docx', '习题与答案', '随堂测.docx')

# 单片机/参考资料/资料文档 (5)
for rp, name in {
    '单片机/参考资料/资料文档/BSL1.1F在线下载(ISP)编程 仿真用户指南.pdf':
        'BSL1.1F在线下载ISP编程仿真用户指南.pdf',
    '单片机/参考资料/资料文档/SST89EE554RC单片机资料.pdf':
        'SST89EE554RC单片机资料.pdf',
    '单片机/参考资料/资料文档/SoftICE-UserGuide.pdf':
        'SoftICE-UserGuide.pdf',
    '单片机/参考资料/资料文档/《KEIL C51 uVision2 V6.2x 入门教程》.pdf':
        'KEIL_C51_uVision2_V6.2x_入门教程.pdf',
    '单片机/参考资料/资料文档/《Keil C51 uVision2调试命令中文版》.pdf':
        'Keil_C51_uVision2调试命令中文版.pdf',
}.items():
    add(C, rp, '教材', name)

# 汇编上机教程: README 与图片保持同名同目录，Markdown 相对链接不断
for rp in [f'汇编上机教程/{i}.png' for i in list(range(1, 10)) + [10]] + [
        '汇编上机教程/README.md', '汇编上机教程/汇编快速上机教程.pdf']:
    add(C, rp, '笔记与复习', os.path.basename(rp), subdir='汇编上机教程')

# 笔记目录整树保留（由 main 中的 笔记/ 规则处理）


# ---------------------------------------------------------------- 计算机组成原理
C = '计算机组成原理'

exam(C, '2023组成原理试卷B.pdf', '试卷',
     '2022-2023学年_第二学期_期末_计组_B卷_试卷.pdf',
     year='2022-2023', term='第二学期', period='期末', key_course='计组', paper='B卷')
exam(C, '2024-2025-1计组随堂测试卷.pdf', '试卷',
     '2024-2025学年_第二学期_计组_随堂测试_试卷及答案.pdf',
     year='2024-2025', term='第二学期', period='其他', key_course='计组', paper='随堂测试')
add(C, 'README.md', '其他', '复习建议.md')
add(C, 'README__2.md', '其他', '课程说明.md')

for rp, name in {
    '第1章 导学及概述.zip.001': '第01章_导学及概述_课件.zip.001',
    '第1章 导学及概述.zip.002': '第01章_导学及概述_课件.zip.002',
    '第九章 输入输出系统.zip.001': '第09章_输入输出系统_课件.zip.001',
    '第九章 输入输出系统.zip.002': '第09章_输入输出系统_课件.zip.002',
    '第九章 输入输出系统.zip.003': '第09章_输入输出系统_课件.zip.003',
    '第七章 控制器.pptx': '第07章_控制器_课件.pptx',
    '第三章 计算机数据表示.pptx': '第03章_计算机数据表示_课件.pptx',
    '第二章 总线.pptx': '第02章_总线_课件.pptx',
    '第五章 存储系统.pptx': '第05章_存储系统_课件.pptx',
    '第六章 指令系统.pptx': '第06章_指令系统_课件.pptx',
    '第四章 运算方法及运算器.pptx': '第04章_运算方法及运算器_课件.pptx',
    '计算机组成与体系 第一章概述-cj.ppt': '第01章_概述_课件.ppt',
    '计算机组成与体系 第二章存储系统3-cj.ppt': '第02章_存储系统_课件.ppt',
    '计算机组成与体系 第三章运算方法与运算器(new).pptx': '第03章_运算方法与运算器_课件.pptx',
    '计算机组成与体系 第四章指令系统-cj.ppt': '第04章_指令系统_课件.ppt',
    '计算机组成与体系 第五章控制器(new).pptx': '第05章_控制器_课件.pptx',
    '计算机组成与体系 第六章输入输出系统-qfl.ppt': '第06章_输入输出系统_课件.ppt',
}.items():
    add(C, rp, '课件', name)
add(C, '计算机组成复习提纲.pptx', '笔记与复习', '计算机组成原理_复习提纲.pptx')

for i in range(1, 7):
    add(C, f'Practice/Solution/Chapter_{i}.pdf', '习题与答案', f'Chapter_{i}_答案.pdf')

add(C, '作业/2024-2025-2学期石溪组成与汇编程序设计课后作业及解答.pdf', '习题与答案',
    '2024-2025学年_第二学期_石溪组成与汇编程序设计_课后作业及解答.pdf')
add(C, '作业/实验.pptx', '课件', '计算机组成原理与汇编语言程序设计实验_课件.pptx')

# 实验课件与报告模板
for rp, name in {
    '实验/2-Verilog语言快速入门.pptx': 'Verilog语言快速入门_课件.pptx',
    '实验/Vivado使用简介150908.pdf': 'Vivado使用简介_课件.pdf',
    '实验/实验一 全加器设计.pptx': '实验1_全加器设计_课件.pptx',
    '实验/实验二 超前进位加法器设计.pptx': '实验2_超前进位加法器设计_课件.pptx',
    '实验/实验三：多功能ALU设计.ppt': '实验3_多功能ALU设计_课件.ppt',
    '实验/实验四 寄存器堆设计.pptx': '实验4_寄存器堆设计_课件.pptx',
    '实验/实验五 存储器设计.ppt': '实验5_存储器设计_课件.ppt',
    '实验/实验七 取指令与指令译码实验.pptx': '实验7_取指令与指令译码实验_课件.pptx',
    '实验/实验八 实现R型指令的CPU设计实验.pptx': '实验8_实现R型指令的CPU设计实验_课件.pptx',
}.items():
    add(C, rp, '课件', name)
for n in (1, 2, 3, 5, 7, 8):
    add(C, f'实验/计组-实验报告{n} 模板.doc', '作业与实验', f'实验{n}_实验报告模板.doc')
add(C, '实验/计组-实验报告4 模板 .doc', '作业与实验', '实验4_实验报告模板.doc')

# 笔记和复习资料
for rp, typ, name in [
    ('笔记和复习资料/21级的复习资料(苏延旭老师,期末,不是偷拍).docx', '笔记与复习',
     '21级_期末复习资料_苏延旭.docx'),
    ('笔记和复习资料/习题课(苏延旭老师,含答案)_王晗宇.docx', '习题与答案',
     '习题课_含答案_苏延旭_王晗宇.docx'),
    ('笔记和复习资料/早期复习资料/1_计算机组成原理(唐朔飞).pdf', '教材',
     '计算机组成原理_唐朔飞.pdf'),
    ('笔记和复习资料/早期复习资料/计组期末复习_202408310022_05664.pdf', '笔记与复习',
     '计组_期末复习_20240831.pdf'),
    ('笔记和复习资料/早期复习资料/计组计算题_202408310031_24352.pdf', '笔记与复习',
     '计组计算题笔记_20240831.pdf'),
    ('笔记和复习资料/计算机组成原理_复习2.pdf', '笔记与复习',
     '计算机组成原理_复习2.pdf'),
    ('笔记和复习资料/计算机组成原理复习_1.pdf', '笔记与复习',
     '计算机组成原理_复习1.pdf'),
    ('笔记和复习资料/计算机组成原理期末复习-部分存储系统-IO系统.pdf', '笔记与复习',
     '计算机组成原理_期末复习_部分存储系统_IO系统.pdf'),
    ('笔记和复习资料/计算机组成原理期末复习-部分汇编_CPU_存储系统.pdf', '笔记与复习',
     '计算机组成原理_期末复习_部分汇编_CPU_存储系统.pdf'),
    ('笔记和复习资料/课堂练习及答案(苏延旭老师)_王晗宇.docx', '习题与答案',
     '课堂练习及答案_苏延旭_王晗宇.docx'),
]:
    add(C, rp, typ, name)

# 计组实验中的非代码文档（保留实验目录 subdir，其余 circ/xlsx/txt/zip/hex/jar/asm 走代码规则）
for rp, typ, subdir, name in [
    ('计组实验/_第五次实验/第五次实验文本报告.docx', '作业与实验',
     '计组实验/_第五次实验', '实验5_数据表示类相关实验_实验报告.docx'),
    ('计组实验/_第四次实验/586f59d6429e38ace4dfc9ab91998ac4.png', '作业与实验',
     '计组实验/_第四次实验', '实验4_运算器实验_实验要求.png'),
    ('计组实验/_第四次实验/第4次实验 运算器实验.pptx', '课件',
     '计组实验/_第四次实验', '实验4_运算器实验_课件.pptx'),
    ('计组实验/_第四次实验/第四次实验文本报告.docx', '作业与实验',
     '计组实验/_第四次实验', '实验4_运算器实验_实验报告.docx'),
    ('计组实验/第1次实验/第1次实验/第1次实验文本报告.pdf', '作业与实验',
     '计组实验/第1次实验/第1次实验', '实验1_电路设计与测试_实验报告.pdf'),
    ('计组实验/第2次实验/第二次实验文本报告 .docx', '作业与实验',
     '计组实验/第2次实验', '实验2_存储系统实验_实验报告.docx'),
    ('计组实验/第3次实验/QQ图片20240508195902.png', '作业与实验',
     '计组实验/第3次实验', '实验3_Cache地址映射_实验要求.png'),
    ('计组实验/第3次实验/第3次实验 Cache地址映射.pptx', '课件',
     '计组实验/第3次实验', '实验3_Cache地址映射_课件.pptx'),
    ('计组实验/第3次实验/第三次实验文本报告.docx', '作业与实验',
     '计组实验/第3次实验', '实验3_Cache地址映射_实验报告.docx'),
    ('计组实验/第6次实验/第六次实验文本报告.docx', '作业与实验',
     '计组实验/第6次实验', '实验6_CPU控制器设计相关实验_实验报告.docx'),
]:
    add(C, rp, typ, name, subdir=subdir)

# 试卷
exam(C, '试卷/2025-2026-2-计算机组成原理期中考试试卷（考生回忆版）.pdf', '试卷',
     '2025-2026学年_第二学期_期中_计组_试卷_考生回忆版.pdf',
     year='2025-2026', term='第二学期', period='期中', key_course='计组', paper='考生回忆版')
exam(C, '试卷/2025-2026-2-计算机组成原理期末考试试卷（考生回忆版）.pdf', '试卷',
     '2025-2026学年_第二学期_期末_计组_A卷_试卷_考生回忆版.pdf',
     year='2025-2026', term='第二学期', period='期末', key_course='计组', paper='A卷')
exam(C, '试卷/人工智能21级备用卷1(计组1).pdf', '试卷',
     '人工智能21级_计组_备用卷1_试卷.pdf',
     period='其他', key_course='计组', paper='人工智能21级备用卷1')
exam(C, '试卷/人工智能21级备用卷2(计组2).pdf', '试卷',
     '人工智能21级_计组_备用卷2_试卷.pdf',
     period='其他', key_course='计组', paper='人工智能21级备用卷2')
exam(C, '试卷/计算机组成原理期末复习试卷（自编版）.pdf', '试卷',
     '计组_期末复习试卷_自编版_试卷及答案.pdf',
     period='期末', key_course='计组', paper='自编复习卷')

# 通用资料
for rp, name in {
    '通用资料/Lectures/Ch01.ppt': '第01章_课件.ppt',
    '通用资料/Lectures/Ch01-v2.ppt': '第01章_课件_v2.ppt',
    '通用资料/Lectures/Ch02.ppt': '第02章_课件.ppt',
    '通用资料/Lectures/Ch03.ppt': '第03章_课件.ppt',
    '通用资料/Lectures/Ch04.ppt': '第04章_课件.ppt',
    '通用资料/Lectures/Ch05.ppt': '第05章_课件.ppt',
    '通用资料/Lectures/Ch06.ppt': '第06章_课件.ppt',
}.items():
    add(C, rp, '课件', name, subdir='通用资料/Lectures')
for rp, name in {
    '通用资料/Patterson6e_MIPS_Ch01_PPT.pdf':
        '第01章_Computer_Abstractions_and_Technology_课件.pdf',
    '通用资料/Patterson6e_MIPS_Ch02_PPT.pdf':
        '第02章_Instructions_Language_of_the_Computer_课件.pdf',
    '通用资料/Patterson6e_MIPS_Ch03_PPT.pdf':
        '第03章_Arithmetic_for_Computers_课件.pdf',
    '通用资料/Patterson6e_MIPS_Ch04_PPT.pdf':
        '第04章_The_Processor_课件.pdf',
}.items():
    add(C, rp, '课件', name, subdir='通用资料/Patterson6e_MIPS')
add(C, '通用资料/MIPS-C指令集.pdf', '教材', 'MIPS-C指令集.pdf')
add(C, '通用资料/密码stony_brook@ca2025.txt', '其他', '密码_stony_brook@ca2025.txt')

# 计组实验中的「副本」数据表：成对存在且内容有差异，保留并标 _v2
add(C, '计组实验/第1次实验/第1次实验/5输入按键编码器真值表 - 副本.xlsx', '代码与项目',
    '5输入按键编码器真值表_v2.xlsx', subdir='计组实验/第1次实验/第1次实验')
add(C, '计组实验/第6次实验/微指令自动生成(2019-4-22) - 副本.xlsx', '代码与项目',
    '微指令自动生成(2019-4-22)_v2.xlsx', subdir='计组实验/第6次实验')
add(C, '计组实验/第6次实验/微程序地址转移逻辑自动生成-副本.xlsx', '代码与项目',
    '微程序地址转移逻辑自动生成(2019-4-22)_v2.xlsx', subdir='计组实验/第6次实验')
add(C, '计组实验/第6次实验/硬布线控制器状态转换逻辑自动生成- 副本.xlsx', '代码与项目',
    '硬布线控制器状态转换逻辑自动生成(2019-4-22)_v2.xlsx', subdir='计组实验/第6次实验')


# ---------------------------------------------------------------- 汇编语言
C = '汇编语言'

exam(C, '06级汇编试题/2006—2007学年第 2 学期A.doc', '试卷',
     '2006-2007学年_第二学期_期末_汇编语言_A卷_试卷及答案.doc',
     year='2006-2007', term='第二学期', period='期末', key_course='汇编语言', paper='A卷')
exam(C, '06级汇编试题/2006—2007学年第 2 学期A答案.doc', '答案与解析',
     '2006-2007学年_第二学期_期末_汇编语言_A卷_答案.doc',
     year='2006-2007', term='第二学期', period='期末', key_course='汇编语言', paper='A卷')
exam(C, '06级汇编试题/2006—2007学年第 2 学期B及答案.doc', '试卷',
     '2006-2007学年_第二学期_期末_汇编语言_B卷_试卷及答案.doc',
     year='2006-2007', term='第二学期', period='期末', key_course='汇编语言', paper='B卷')
exam(C, '09级汇编试题/2009—2010学年第二学期A.doc', '试卷',
     '2009-2010学年_第二学期_期末_汇编语言_A卷_试卷.doc',
     year='2009-2010', term='第二学期', period='期末', key_course='汇编语言', paper='A卷')
exam(C, '09级汇编试题/2009—2010学年第二学期A答案.doc', '答案与解析',
     '2009-2010学年_第二学期_期末_汇编语言_A卷_答案.doc',
     year='2009-2010', term='第二学期', period='期末', key_course='汇编语言', paper='A卷')
exam(C, '09级汇编试题/2009—2010学年第二学期B.doc', '试卷',
     '2009-2010学年_第二学期_期末_汇编语言_B卷_试卷.doc',
     year='2009-2010', term='第二学期', period='期末', key_course='汇编语言', paper='B卷')
exam(C, '09级汇编试题/2009—2010学年第二学期B答案.doc', '答案与解析',
     '2009-2010学年_第二学期_期末_汇编语言_B卷_答案.doc',
     year='2009-2010', term='第二学期', period='期末', key_course='汇编语言', paper='B卷')
exam(C, '10级汇编试题/09汇编试题A卷.doc', '试卷',
     '2010-2011学年_第二学期_期末_汇编语言程序设计_A卷_试卷_版本2.doc',
     year='2010-2011', term='第二学期', period='期末', key_course='汇编语言程序设计', paper='A卷')
exam(C, '10级汇编试题/09汇编试题A卷答案.doc', '答案与解析',
     '2010-2011学年_第二学期_期末_汇编语言程序设计_A卷_答案.doc',
     year='2010-2011', term='第二学期', period='期末', key_course='汇编语言程序设计', paper='A卷')
exam(C, '10级汇编试题/09汇编试题B卷.doc', '试卷',
     '2010-2011学年_第二学期_期末_汇编语言程序设计_B卷_试卷.doc',
     year='2010-2011', term='第二学期', period='期末', key_course='汇编语言程序设计', paper='B卷')
exam(C, '10级汇编试题/09汇编试题B卷答案.doc', '答案与解析',
     '2010-2011学年_第二学期_期末_汇编语言程序设计_B卷_答案.doc',
     year='2010-2011', term='第二学期', period='期末', key_course='汇编语言程序设计', paper='B卷')
exam(C, '11级期中汇编试题和答案.doc', '试卷',
     '2011-2012学年_第二学期_期中_汇编语言_试卷及答案.doc',
     year='2011-2012', term='第二学期', period='期中', key_course='汇编语言', paper='期中试卷')
exam(C, '11级汇编试题/2011 —2012学年第2学期B.doc', '试卷',
     '2011-2012学年_第二学期_期末_汇编语言_B卷_试卷.doc',
     year='2011-2012', term='第二学期', period='期末', key_course='汇编语言', paper='B卷')
exam(C, '11级汇编试题/2011 —2012学年第2学期B及答案.doc', '试卷',
     '2011-2012学年_第二学期_期末_汇编语言_B卷_试卷及答案.doc',
     year='2011-2012', term='第二学期', period='期末', key_course='汇编语言', paper='B卷')
# 两份「汇编语言2012A终稿含答案」正文仅差一个「我」字，保留较大且内容更全的 m_a7be
exam(C, '11级汇编试题/汇编语言2012A终稿含答案.doc', '试卷',
     '2011-2012学年_第二学期_期末_汇编语言_A卷_试卷及答案.doc',
     year='2011-2012', term='第二学期', period='期末', key_course='汇编语言', paper='A卷')
OV[(C, '11级汇编试题/汇编语言2012A终稿含答案.doc')]['duplicate_of'] = 'm_a7be26597b15d373'
exam(C, '汇编试题/11级汇编试题/汇编语言2012A终稿含答案.doc', '试卷',
     '2011-2012学年_第二学期_期末_汇编语言_A卷_试卷及答案.doc',
     year='2011-2012', term='第二学期', period='期末', key_course='汇编语言', paper='A卷')
exam(C, '2010—2011学年第2学期.doc', '试卷',
     '2010-2011学年_第二学期_期末_汇编语言程序设计_A卷_试卷.doc',
     year='2010-2011', term='第二学期', period='期末', key_course='汇编语言程序设计', paper='A卷')
add(C, '2013汇编练习题.doc', '习题与答案', '2013汇编练习题_含答案.doc')
add(C, '2013汇编语言程序设计复习.ppt', '课件', '2013汇编语言程序设计复习_课件.ppt')
exam(C, '2022-2023年汇编语言程序设计 期末试卷（B卷).pdf', '试卷',
     '2022-2023学年_第二学期_期末_汇编语言_B卷_试卷.pdf',
     year='2022-2023', term='第二学期', period='期末', key_course='汇编语言', paper='B卷')
# 文件名写 2023-2024 A 卷，正文实为 2025-2026 第二学期《汇编语言程序设计》模拟试卷（仅 2/8 页）
exam(C, 'A卷-2023－2024学年第二学期《汇编语言与计算机组成》期末考试A卷.pdf', '试卷',
     '2025-2026学年_第二学期_模拟_汇编语言_试卷.pdf',
     year='2025-2026', term='第二学期', period='模拟', key_course='汇编语言', paper='模拟试卷')
add(C, '《汇编语言第三版》王爽著.pdf', '教材', '汇编语言_王爽_第三版.pdf')

add(C, '实验/参考手册.md', '作业与实验', '汇编实验_参考手册.md', subdir='实验')
add(C, '实验/实验1.doc', '作业与实验', '实验1_Debug实验_实验指导.doc', subdir='实验')
add(C, '实验/实验2.doc', '作业与实验', '实验2_DEBUG与字符编码_实验指导.doc', subdir='实验')
add(C, '实验/实验3.docx', '作业与实验', '实验3_汇编程序实验_实验指导.docx', subdir='实验')
add(C, '实验/实验4.docx', '作业与实验', '实验4_循环程序实验_实验指导.docx', subdir='实验')
add(C, '实验/实验5.docx', '作业与实验', '实验5_数组比较实验_实验指导.docx', subdir='实验')
add(C, '汇编实验.doc', '作业与实验', '实验_算术运算处理程序_实验指导.doc', subdir='实验')

exam(C, '期中测验.doc', '试卷', '汇编语言_期中测验_试卷及答案.doc',
     period='期中', key_course='汇编语言', paper='期中测验')
add(C, '汇编练习题.doc', '习题与答案', '汇编练习题.doc')
add(C, '汇编考前练习经典.docx', '习题与答案', '汇编考前练习经典.docx')
exam(C, '汇编语言期末考试卷.doc', '试卷', '汇编语言_期末考试卷_试卷及答案.doc',
     period='期末', key_course='汇编语言', paper='期末考试卷')
add(C, '汇编语言程序设计(合工大版)习题参考答案.doc', '习题与答案',
    '汇编语言程序设计_合工大版_习题参考答案.doc')
exam(C, '汇编语言程序设计模拟试卷.docx', '试卷', '2025-2026学年_模拟_汇编语言_试卷.docx',
     year='2025-2026', period='模拟', key_course='汇编语言', paper='模拟试卷')
for n in range(1, 11):
    ext = '.dot' if n == 1 else '.doc'
    add(C, f'汇编课后习题答案/第{n}章课后习题（第二版）{ext}', '习题与答案',
        f'第{n}章_课后习题答案_第二版{ext}')


# ---------------------------------------------------------------- 代码与项目
def is_code(m):
    rp = m['relpath']
    c = m['course']
    if c == '微机原理':
        if rp.startswith('单片机/实验软件/KEIL C51/'):
            return True
        if rp.startswith('单片机/参考资料/示范程序/'):
            return True
        if rp.startswith('单片机/实验软件/TD51MON/'):
            return True
        if rp.startswith('单片机/实验软件/串口调试工具/'):
            return True
        if rp == '单片机/实验软件/安装说明.txt':
            return True
        if rp.startswith('串口转USB驱动/'):
            return True
        if rp.startswith('微机原理与嵌入式系统课程设计/'):
            return True
        if rp.startswith('微机原理实验/'):
            return True
        if rp == '汇编上机教程/HelloWord.asm':
            return True
    if c == '计算机组成原理':
        if rp.startswith('作业/计组实验/'):
            return True
        if rp.startswith('计组实验/'):
            return m['ext'] in ('.circ', '.zip', '.txt', '.xlsx', '.hex', '.jar', '.asm')
    if c == '汇编语言':
        if rp.startswith('实验/汇编实验课资料_王晗宇/'):
            return True
    return False


def code_name(m):
    base = os.path.basename(m['relpath'])
    ext = m.get('ext') or ''
    if ext and ext != '(none)' and base.lower().endswith(ext.lower()):
        return base[:-len(ext)] + ext.lower()
    return base


def main():
    d = json.load(open(INP, encoding='utf-8'))
    ms = d['materials']
    out = {}
    used_ov = set()
    notes_rule = 0
    for m in ms:
        key = (m['course'], m['relpath'])
        if key in OV:
            v = dict(OV[key])
            used_ov.add(key)
        elif m['course'] == '微机原理' and m['relpath'].startswith('笔记/'):
            # 笔记整树保留 subdir（含 picture/），Markdown 相对图片链接不断
            sub = os.path.dirname(m['relpath'])
            v = {
                'type': '笔记与复习', 'volume': '', 'period': '', 'year': '',
                'subdir': sub, 'name': os.path.basename(m['relpath']),
                'dedupe_key': '', 'duplicate_of': '',
            }
            notes_rule += 1
        elif is_code(m):
            rel_dir = os.path.dirname(m['relpath'])
            v = {
                'type': '代码与项目', 'volume': '', 'period': '', 'year': '',
                'subdir': rel_dir, 'name': code_name(m),
                'dedupe_key': '', 'duplicate_of': '',
            }
        else:
            raise SystemExit('UNMAPPED: %s | %s | %s' % (m['id'], m['course'], m['relpath']))
        out[m['id']] = v

    unused = set(OV) - used_ov
    if unused:
        raise SystemExit('UNUSED OV: %r' % list(unused)[:10])

    result = {
        'batch': d['batch'],
        'notes': (
            '微机原理：Keil C51 整树（c51/INC/EXAMPLES、uv2、setup、sentinel 等）、'
            '课程设计/微机原理实验/汇编上机教程代码按原相对目录放入「代码与项目」subdir，'
            '不拆散工程与 include；笔记目录与汇编上机教程保留 Markdown 相对图片结构。'
            '试卷年份/学期优先按正文修正（如 2023组成原理试卷B=2022-2023第二学期B卷、'
            '微机原理及应用试题-12=2020-2021第一学期A卷、09汇编试题A/B=2010-2011第二学期、'
            '汇编 2023-2024 A卷文件名实为 2025-2026 第二学期模拟试卷）；'
            '普通「考试试卷」未明写期中/模拟者 period 按「期末」归档。'
            '同名不同内容多版本保留并以 _版本2/_v2 区分；'
            '「汇编语言2012A终稿含答案」两份正文仅差一字，保留较大条目 m_a7be26597b15d373，'
            'm_9bfd3cbf553dc232 标 duplicate_of。'
            '需人工复核：2024-2025-1计组随堂测试卷（文件名-1/正文第2学期）、'
            '汇编11级B及答案（答案页眉写A卷）、2010-2011 A卷 root 与 10级两份不同内容同标A卷、'
            '09-10A卷+答案末尾附模拟题、微机原理/复习题.doc 实为 MATLAB 题、'
            '通用资料/密码stony_brook@ca2025.txt 为明文密码、2021-2022A卷末题附答案片段、'
            '汇编课后习题第4章内容疑似重复第2章。'
        ),
        'course_map': {},
        'materials': out,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=1)

    # 自检统计
    by_type = collections.Counter(v['type'] for v in out.values())
    keys = collections.Counter(v['dedupe_key'] for v in out.values() if v['dedupe_key'])
    dups = [(mid, v['duplicate_of']) for mid, v in out.items() if v['duplicate_of']]
    print('items', len(out), 'notes_rule', notes_rule)
    print('types', dict(by_type))
    print('dedupe_key items', sum(keys.values()), 'groups', len(keys), 'multi_groups', sum(1 for v in keys.values() if v > 1))
    print('duplicate_of', dups)

    # 目标路径碰撞检查（按 course/type/volume/period/subdir/name）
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
    for c in collisions[:30]:
        print('COLL', c)


if __name__ == '__main__':
    main()
