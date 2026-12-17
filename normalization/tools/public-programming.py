# -*- coding: utf-8 -*-
"""生成 public-programming 批次的精细化整理映射。

读取 normalization/batches_input/public-programming.json，
写出 normalization/batches/public-programming.json，并做基本校验。
只读输入，不触碰 raw/ repos/ catalog/ docs/。
"""
import json
import os
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BATCH = 'public-programming'
INP = os.path.join(ROOT, 'normalization', 'batches_input', BATCH + '.json')
OUT = os.path.join(ROOT, 'normalization', 'batches', BATCH + '.json')


def entry(type_, name, volume='', period='', year='', subdir='', dedupe_key='', duplicate_of=''):
    return {
        'type': type_,
        'volume': volume,
        'period': period,
        'year': year,
        'subdir': subdir,
        'name': name,
        'dedupe_key': dedupe_key,
        'duplicate_of': duplicate_of,
    }


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    inp = json.load(open(INP, encoding='utf-8'))
    mats = inp['materials']
    out_map = {}
    notes = []

    def put(m, **kw):
        key = (m['course'], m['relpath'])
        if key in out_map:
            raise RuntimeError('duplicate key ' + repr(key))
        if 'type' in kw:
            kw['type_'] = kw.pop('type')
        out_map[key] = entry(**kw)

    # ---------- C语言 ----------
    c_code_names = {
        # 课程说明
        'README.md': ('其他', 'README.md'),
        # 历年试卷
        '历年试卷/1_2021－2022《高级语言程序设计》期中试卷答案.docx': (
            '答案与解析', '2021-2022学年_第一学期_期中_高级语言程序设计_答案.docx',
            '期中', '2021-2022', '高级语言程序设计|2021-2022|第一学期|期中|期中卷'),
        '历年试卷/1_2021－2022学年第一学期《高级语言》期中考试卷.docx': (
            '试卷', '2021-2022学年_第一学期_期中_高级语言程序设计_试卷.docx',
            '期中', '2021-2022', '高级语言程序设计|2021-2022|第一学期|期中|期中卷'),
        '历年试卷/2021-2022期末A卷答案.docx': (
            '答案与解析', '2021-2022学年_第一学期_期末_高级语言程序设计_A卷_答案.docx',
            '期末', '2021-2022', '高级语言程序设计|2021-2022|第一学期|期末|A卷'),
        '历年试卷/2021-2022期末B卷答案.docx': (
            '答案与解析', '2021-2022学年_第一学期_期末_高级语言程序设计_B卷_答案.docx',
            '期末', '2021-2022', '高级语言程序设计|2021-2022|第一学期|期末|B卷'),
        '历年试卷/2021－2022学年第一学期《高级语言》期终考试A卷.docx': (
            '试卷', '2021-2022学年_第一学期_期末_高级语言程序设计_A卷_试卷.docx',
            '期末', '2021-2022', '高级语言程序设计|2021-2022|第一学期|期末|A卷'),
        '历年试卷/2021－2022学年第一学期《高级语言》期终考试B卷.docx': (
            '试卷', '2021-2022学年_第一学期_期末_高级语言程序设计_B卷_试卷.docx',
            '期末', '2021-2022', '高级语言程序设计|2021-2022|第一学期|期末|B卷'),
        '历年试卷/2022－2023学年第一学期《高级语言》期中考试卷-周三下午 (1).docx': (
            '试卷', '2022-2023学年_第一学期_期中_高级语言程序设计_周三下午_试卷及答案.docx',
            '期中', '2022-2023', '高级语言程序设计|2022-2023|第一学期|期中|期中卷'),
        '历年试卷/2022－2023学年第一学期《高级语言》期中考试卷-周三下午.docx': (
            '试卷', '2022-2023学年_第一学期_期中_高级语言程序设计_周三下午_试卷.docx',
            '期中', '2022-2023', '高级语言程序设计|2022-2023|第一学期|期中|期中卷'),
        '历年试卷/2022－2023学年第一学期《高级语言》期中考试卷-周四上午.docx': (
            '试卷', '2022-2023学年_第一学期_期中_高级语言程序设计_周四上午_试卷.docx',
            '期中', '2022-2023', '高级语言程序设计|2022-2023|第一学期|期中|期中卷'),
        '历年试卷/2022－2023学年第一学期《高级语言》期中考试卷-周四下午.docx': (
            '试卷', '2022-2023学年_第一学期_期中_高级语言程序设计_周四下午_试卷.docx',
            '期中', '2022-2023', '高级语言程序设计|2022-2023|第一学期|期中|期中卷'),
        '历年试卷/2023－2024《高级语言程序设计》期中试卷答案.docx': (
            '答案与解析', '2023-2024学年_第一学期_期中_高级语言程序设计_答案.docx',
            '期中', '2023-2024', '高级语言程序设计|2023-2024|第一学期|期中|期中卷'),
        '历年试卷/2023－2024学年第一学期《高级语言》期中考试卷.docx': (
            '试卷', '2023-2024学年_第一学期_期中_高级语言程序设计_试卷.docx',
            '期中', '2023-2024', '高级语言程序设计|2023-2024|第一学期|期中|期中卷'),
        '历年试卷/2024－2025《高级语言程序设计》期中试卷答案.docx': (
            '答案与解析', '2024-2025学年_第一学期_期中_高级语言程序设计_答案.docx',
            '期中', '2024-2025', '高级语言程序设计|2024-2025|第一学期|期中|期中卷'),
        '历年试卷/2024－2025学年第一学期《高级语言》期中考试卷.pdf': (
            '试卷', '2024-2025学年_第一学期_期中_高级语言程序设计_试卷.pdf',
            '期中', '2024-2025', '高级语言程序设计|2024-2025|第一学期|期中|期中卷'),
        '历年试卷/22级C语言期中试卷答案_周四下午.docx': (
            '答案与解析', '2022-2023学年_第一学期_期中_高级语言程序设计_周四下午_答案.docx',
            '期中', '2022-2023', '高级语言程序设计|2022-2023|第一学期|期中|期中卷'),
        # 清朝老卷
        '清朝老卷/期中-14—15第一学期答案.doc': (
            '答案与解析', '2014-2015学年_第一学期_期中_高级语言程序设计_答案.doc',
            '期中', '2014-2015', '高级语言程序设计|2014-2015|第一学期|期中|期中卷'),
        '清朝老卷/期中-14—15第一学期试卷.doc': (
            '试卷', '2014-2015学年_第一学期_期中_高级语言程序设计_试卷.doc',
            '期中', '2014-2015', '高级语言程序设计|2014-2015|第一学期|期中|期中卷'),
        '清朝老卷/期中-16-17第二学期试卷.pdf': (
            '试卷', '2016-2017学年_第二学期_期中_高级语言程序设计_试卷.pdf',
            '期中', '2016-2017', '高级语言程序设计|2016-2017|第二学期|期中|期中卷'),
        '清朝老卷/期末-20-21第一学期A卷答案.pdf': (
            '答案与解析', '2020-2021学年_第一学期_期末_高级语言程序设计_A卷_答案.pdf',
            '期末', '2020-2021', '高级语言程序设计|2020-2021|第一学期|期末|A卷'),
        '清朝老卷/期末-20-21第一学期A卷试卷.pdf': (
            '试卷', '2020-2021学年_第一学期_期末_高级语言程序设计_A卷_试卷.pdf',
            '期末', '2020-2021', '高级语言程序设计|2020-2021|第一学期|期末|A卷'),
    }
    c_code_map = {
        'C代码/README.md': ('代码与项目', 'README.md', 'C代码'),
    }

    # ---------- Python ----------
    py_map = {
        'README.md': ('其他', 'README.md'),
        # 教师课件（互联网学院）
        'Python课件/第1章 绪论.pptx': ('课件', '第01章_绪论_课件.pptx'),
        'Python课件/第2章 基础语法篇——Python基础语法 .pptx': ('课件', '第02章_基础语法篇_Python基础语法_课件.pptx'),
        'Python课件/第3章 数据结构篇——Python数据结构.pptx': ('课件', '第03章_数据结构篇_Python数据结构_课件.pptx'),
        'Python课件/第4章 流程控制篇——Python流程控制.pptx': ('课件', '第04章_流程控制篇_Python流程控制_课件.pptx'),
        'Python课件/第5章 函数模块篇——Python函数、模块与包.pptx': ('课件', '第05章_函数模块篇_Python函数模块与包_课件.pptx'),
        'Python课件/第6章 高级特性篇——Python高级特性.pptx': ('课件', '第06章_高级特性篇_Python高级特性_课件.pptx'),
        'Python课件/第7章 Numpy.pptx': ('课件', '第07章_Numpy_课件.pptx'),
        'Python课件/第8章 Pandas.pdf': ('课件', '第08章_Pandas_课件.pdf'),
        'Python课件/第9章 Matplotlib.pdf': ('课件', '第09章_Matplotlib_课件.pdf'),
        # 通用资料课件（石溪）
        '通用资料/第1章 基础知识.pptx': ('课件', '第01章_基础知识_课件.pptx'),
        '通用资料/第2章 Python序列.pptx': ('课件', '第02章_Python序列_课件.pptx'),
        '通用资料/第3章 选择与循环.pptx': ('课件', '第03章_选择与循环_课件.pptx'),
        '通用资料/第4章 字符串与正则表达式.pptx': ('课件', '第04章_字符串与正则表达式_课件.pptx'),
        '通用资料/第5章 函数的设计和使用.pptx': ('课件', '第05章_函数的设计和使用_课件.pptx'),
        '通用资料/第6章 面向对象程序设计.pptx': ('课件', '第06章_面向对象程序设计_课件.pptx'),
        '通用资料/第7章 文件操作.pptx': ('课件', '第07章_文件操作_课件.pptx'),
        '通用资料/第8章 异常处理结构与程序调试.pptx': ('课件', '第08章_异常处理结构与程序调试_课件.pptx'),
        '通用资料/File.doc': ('作业与实验', '实验10_文件操作_实验报告.doc'),
        '通用资料/面向对象.doc': ('作业与实验', '实验09_面向对象程序设计_实验报告.doc'),
        # 作业
        '作业/作业题1.pdf': ('习题与答案', '作业题1.pdf'),
        '作业/大作业python.pdf': ('作业与实验', 'Python编程大作业_说明.pdf'),
        '作业/实验1.pdf': ('作业与实验', '实验01_Python安装与开发环境搭建_实验指导.pdf'),
        '作业/实验2.pdf': ('作业与实验', '实验02_基本概念与数值类型_实验指导.pdf'),
        '作业/实验3.pdf': ('作业与实验', '实验03_Python基本用法_实验指导.pdf'),
        '作业/实验3.doc': ('作业与实验', '实验03_Python基本用法_实验报告.doc'),
        '作业/实验4.pdf': ('作业与实验', '实验04_Python常用序列_实验指导.pdf'),
        '作业/实验4.doc': ('作业与实验', '实验04_Python常用序列_实验报告.doc'),
        '作业/实验5.pdf': ('作业与实验', '实验05_选择与循环_实验指导.pdf'),
        '作业/实验5.doc': ('作业与实验', '实验05_选择与循环_实验报告.doc'),
        '作业/实验6.pdf': ('作业与实验', '实验06_字符串_实验指导.pdf'),
        '作业/实验6.doc': ('作业与实验', '实验06_字符串_实验报告.doc'),
        '作业/实验7.pdf': ('作业与实验', '实验07_函数设计与使用_实验指导.pdf'),
        '作业/实验7.doc': ('作业与实验', '实验07_函数设计与使用_实验报告.doc'),
        '作业/实验8.pdf': ('作业与实验', '实验08_函数与正则表达式_实验指导.pdf'),
        '作业/实验8.doc': ('作业与实验', '实验08_函数与正则表达式_实验报告.doc'),
        '作业/实验9面向对象.pdf': ('作业与实验', '实验09_面向对象程序设计_实验指导.pdf'),
        '作业/实验10-File.pdf': ('作业与实验', '实验10_文件操作_实验指导.pdf'),
    }

    # ---------- 信息技术基础 ----------
    it_map = {
        'README.md': ('其他', 'README.md'),
        # Course Slides
        '通用资料/Course Slides/ISE 218 Unit 00 Course Overview.pptx': ('课件', 'ISE218_Unit00_Course_Overview_课件.pptx'),
        '通用资料/Course Slides/ISE 218 Unit 01 Hardware Basics.pptx': ('课件', 'ISE218_Unit01_Hardware_Basics_课件.pptx'),
        '通用资料/Course Slides/ISE 218 Unit 02 Data Representation.pptx': ('课件', 'ISE218_Unit02_Data_Representation_课件.pptx'),
        '通用资料/Course Slides/ISE 218 Unit 02 IEEE 754 Conversion (Floating Point).pdf': ('课件', 'ISE218_Unit02_IEEE754_Conversion_课件.pdf'),
        '通用资料/Course Slides/ISE 218 Unit 03 Basics of Computer Architecture.pptx': ('课件', 'ISE218_Unit03_Basics_of_Computer_Architecture_课件.pptx'),
        '通用资料/Course Slides/ISE 218 Unit 04 Instruction Set Architecture_v2.pptx': ('课件', 'ISE218_Unit04_Instruction_Set_Architecture_v2_课件.pptx'),
        '通用资料/Course Slides/ISE 218 Unit 04 Supplementary Reading Material on Endianness.pdf': ('课件', 'ISE218_Unit04_Supplementary_Reading_Endianness_课件.pdf'),
        '通用资料/Course Slides/ISE 218 Unit 05 Memory.pptx': ('课件', 'ISE218_Unit05_Memory_课件.pptx'),
        '通用资料/Course Slides/ISE 218 Unit 05 and 06 Review.pptx': ('课件', 'ISE218_Unit05-06_Review_课件.pptx'),
        '通用资料/Course Slides/ISE 218 Unit 06 Input-Output Systems.pptx': ('课件', 'ISE218_Unit06_Input-Output_Systems_课件.pptx'),
        '通用资料/Course Slides/ISE 218 Unit 07 System Software.pptx': ('课件', 'ISE218_Unit07_System_Software_课件.pptx'),
        '通用资料/Course Slides/ISE 218 Unit 08 Network Organization and Architecture.pptx': ('课件', 'ISE218_Unit08_Network_Organization_and_Architecture_课件.pptx'),
        '通用资料/Course Slides/ISE 218 Unit 09 Performance Measurement and Analysis.pptx': ('课件', 'ISE218_Unit09_Performance_Measurement_and_Analysis_课件.pptx'),
        '通用资料/Course Slides/ISE 218 Unit 789 Final Review.pptx': ('课件', 'ISE218_Unit789_Final_Review_课件.pptx'),
        '通用资料/Course Slides/Unit789.md': ('笔记与复习', 'ISE218_Unit789_知识点整理.md'),
        # 通用资料
        '通用资料/SBIAHU Syllabus ISE 218 Spring 2025.pdf': ('其他', 'ISE218_Syllabus_Spring2025.pdf'),
        '通用资料/The Essentials of Computer Organization and Architecture 5th Edition.pdf': (
            '教材', 'The_Essentials_of_Computer_Organization_and_Architecture_5th_Edition.pdf'),
        # Practice
        'Practice/ISE218_Unit01_Practice_Problems.pdf': ('习题与答案', 'ISE218_Unit01_Practice_Problems.pdf'),
        'Practice/ISE218_Unit02_Practice_Problems_Answers.pdf': ('习题与答案', 'ISE218_Unit02_Practice_Problems_Answers.pdf'),
        'Practice/ISE218_Unit03_Practice_Problems_Answers.pdf': ('习题与答案', 'ISE218_Unit03_Practice_Problems_Answers.pdf'),
        'Practice/ISE218_Unit04_Practice_Problems_Answers_v2.pdf': ('习题与答案', 'ISE218_Unit04_Practice_Problems_Answers_v2.pdf'),
        'Practice/ISE218_Unit05_Practice_Problems_Answers_v2.pdf': ('习题与答案', 'ISE218_Unit05_Practice_Problems_Answers_v2.pdf'),
        'Practice/ISE218_Unit06_Practice_Problems_Answers_v1.pdf': ('习题与答案', 'ISE218_Unit06_Practice_Problems_Answers_v1.pdf'),
        'Practice/ISE218_Unit07_Practice_Problems_Answers.pdf': ('习题与答案', 'ISE218_Unit07_Practice_Problems_Answers.pdf'),
        'Practice/ISE218_Unit08_Practice_Problems_Answers_.pdf': ('习题与答案', 'ISE218_Unit08_Practice_Problems_Answers.pdf'),
        'Practice/ISE218_Unit09_Practice_Problems_Answers.pdf': ('习题与答案', 'ISE218_Unit09_Practice_Problems_Answers.pdf'),
        # 作业
        '作业/HomeWork/ISE 218 Homework 1-Spring2025.pdf': ('习题与答案', 'ISE218_Homework01_习题.pdf'),
        '作业/HomeWork/ISE 218 Homework 1 Answers-Spring2025.pdf': ('习题与答案', 'ISE218_Homework01_答案.pdf'),
        '作业/HomeWork/ISE 218 Homework 2-Spring2025 1.pdf': ('习题与答案', 'ISE218_Homework02_习题.pdf'),
        '作业/HomeWork/ISE 218 Homework 2 Answers-Spring2025.pdf': ('习题与答案', 'ISE218_Homework02_答案.pdf'),
        '作业/HomeWork/ISE 218 Homework 3-Spring2025 1.pdf': ('习题与答案', 'ISE218_Homework03_习题.pdf'),
        '作业/HomeWork/ISE 218 Homework 3 Answers_Spring2025.pdf': ('习题与答案', 'ISE218_Homework03_答案.pdf'),
        '作业/HomeWork/ISE 218 Homework 4-Spring2025.pdf': ('习题与答案', 'ISE218_Homework04_习题.pdf'),
        '作业/HomeWork/ISE 218 Homework 4 Answers_Spring2025.pdf': ('习题与答案', 'ISE218_Homework04_答案.pdf'),
        '作业/HomeWork/ISE 218 Homework 5.pdf': ('习题与答案', 'ISE218_Homework05_习题.pdf'),
        '作业/HomeWork/ISE 218 Homework 5 Answers_Spring2025.pdf': ('习题与答案', 'ISE218_Homework05_答案.pdf'),
        '作业/HomeWork/ISE 218 Homework 6.pdf': ('习题与答案', 'ISE218_Homework06_习题.pdf'),
        '作业/HomeWork/ISE 218 Homework 6 Answers_Spring2025.pdf': ('习题与答案', 'ISE218_Homework06_答案.pdf'),
        '作业/HomeWork/ISE218_Homework7.pdf': ('习题与答案', 'ISE218_Homework07_习题.pdf'),
        # Quiz
        'Quiz/Quiz 1_Spring 2025 Solutions for Students.pdf': (
            '试卷', 'Quiz1_试卷及答案.pdf', '其他', '2025', '信息技术基础|2025||其他|Quiz1'),
        'Quiz/Quiz 2_Spring 2025 Solutions.pdf': (
            '试卷', 'Quiz2_试卷及答案.pdf', '其他', '2025', '信息技术基础|2025||其他|Quiz2'),
        'Quiz/Quiz 3 Solutions.pdf': (
            '试卷', 'Quiz3_试卷及答案.pdf', '其他', '2025', '信息技术基础|2025||其他|Quiz3'),
        # 复习资料
        '复习资料/Unit1-4AI总结.doc': ('笔记与复习', 'Unit1-4_复习总结.doc'),
        '复习资料/Unit3_AI总结.doc': ('笔记与复习', 'Unit3_复习总结.doc'),
        '复习资料/Unit5-6_AI总结.doc': ('笔记与复习', 'Unit5-6_复习总结.doc'),
    }

    # ---------- 程序设计基础 ----------
    pd_map = {
        'README.md': ('其他', 'README.md'),
        '通用资料/AMS归档/1. Pixels and Processing.pdf': ('课件', '第01章_Pixels_and_Processing_课件.pdf'),
        '通用资料/AMS归档/2. Simple Programs.pdf': ('课件', '第02章_Simple_Programs_课件.pdf'),
        '通用资料/AMS归档/3. Variables and Expressions.pdf': ('课件', '第03章_Variables_and_Expressions_课件.pdf'),
        '通用资料/AMS归档/4. Fundamental Concepts.pdf': ('课件', '第04章_Fundamental_Concepts_课件.pdf'),
        '通用资料/AMS归档/5. Classes and Arrays.pdf': ('课件', '第05章_Classes_and_Arrays_课件.pdf'),
        '通用资料/AMS归档/6. Advanced Graphics.pdf': ('课件', '第06章_Advanced_Graphics_课件.pdf'),
        '通用资料/AMS归档/7. Text Processing.pdf': ('课件', '第07章_Text_Processing_课件.pdf'),
        '通用资料/AMS归档/8. Introduction to Images.pdf': ('课件', '第08章_Introduction_to_Images_课件.pdf'),
        '通用资料/AMS归档/9. Sound and Video.pdf': ('课件', '第09章_Sound_and_Video_课件.pdf'),
        '通用资料/AMS归档/A卷.pdf': (
            '试卷', '2022-2023学年_第一学期_期末_程序设计基础_A卷_试卷.pdf',
            '期末', '2022-2023', '程序设计基础|2022-2023|第一学期|期末|A卷'),
        '通用资料/AMS归档/A卷答案.pdf': (
            '答案与解析', '2022-2023学年_第一学期_期末_程序设计基础_A卷_答案.pdf',
            '期末', '2022-2023', '程序设计基础|2022-2023|第一学期|期末|A卷'),
        '通用资料/AMS归档/B卷.pdf': (
            '试卷', '2022-2023学年_第一学期_期末_程序设计基础_B卷_试卷.pdf',
            '期末', '2022-2023', '程序设计基础|2022-2023|第一学期|期末|B卷'),
        '通用资料/AMS归档/B卷答案.pdf': (
            '答案与解析', '2022-2023学年_第一学期_期末_程序设计基础_B卷_答案.pdf',
            '期末', '2022-2023', '程序设计基础|2022-2023|第一学期|期末|B卷'),
        '通用资料/AMS归档/LearningProcessing_2ed.pdf': ('教材', 'LearningProcessing_2ed.pdf'),
        '通用资料/AMS归档/learningprocessing2.zip': ('代码与项目', 'LearningProcessing_2ed_代码示例.zip'),
    }

    # ---------- 面向对象程序设计 ----------
    oop_top = {
        '2026-C++-期中真题.md': (
            '试卷', '2026年_期中_面向对象程序设计_C++真题.md',
            '期中', '2026', '面向对象程序设计|2026||期中|真题'),
        '面向对象程序设计试卷1(1).doc': (
            '试卷', '面向对象程序设计_试卷1_试卷及答案.doc',
            '', '', '面向对象程序设计||||试卷1'),
        '面向对象程序设计试卷2.doc': (
            '试卷', '面向对象程序设计_试卷2_试卷及答案.doc',
            '', '', '面向对象程序设计||||试卷2'),
        '面向对象程序设计试卷3.doc': (
            '试卷', '面向对象程序设计_试卷3_试卷及答案.doc',
            '', '', '面向对象程序设计||||试卷3'),
    }
    oop_personal = {
        'Array.h': ('代码与项目', 'Array.h'),
        'README.md': ('代码与项目', 'README.md'),
        'account.cpp': ('代码与项目', 'account.cpp'),
        'account.h': ('代码与项目', 'account.h'),
        'accumulator.h': ('代码与项目', 'accumulator.h'),
        'commands.txt': ('代码与项目', 'commands.txt'),
        'date.cpp': ('代码与项目', 'date.cpp'),
        'date.h': ('代码与项目', 'date.h'),
        'main.cpp': ('代码与项目', 'main.cpp'),
        'matrix.cpp': ('代码与项目', 'matrix.cpp'),
        '个人银行账户管理程序.sln': ('代码与项目', '个人银行账户管理程序.sln'),
        '个人银行账户管理程序.vcxproj': ('代码与项目', '个人银行账户管理程序.vcxproj'),
        '个人银行账户管理程序.vcxproj.filters': ('代码与项目', '个人银行账户管理程序.vcxproj.filters'),
        '个人银行账户管理程序.vcxproj.user': ('代码与项目', '个人银行账户管理程序.vcxproj.user'),
        '大作业.docx': ('作业与实验', '个人银行账户管理程序_大作业报告.docx'),
        '运行截图（第八章）.png': ('作业与实验', '运行截图_第八章.png'),
        '运行截图（第九章）.png': ('作业与实验', '运行截图_第九章.png'),
    }
    oop_exp_dirs = ['第一次实验', '第二次实验', '第三次实验', '第四次实验', '第五次实验', '第六次实验']

    def add_simple(m, spec):
        # spec = (type, name) or (type, name, period, year, dedupe_key)
        type_, name = spec[0], spec[1]
        period = spec[2] if len(spec) > 2 else ''
        year = spec[3] if len(spec) > 3 else ''
        dk = spec[4] if len(spec) > 4 else ''
        put(m, type=type_, name=name, period=period, year=year, dedupe_key=dk)

    # ---------- 高级语言程序设计：文档 ----------
    hl_docs = {}
    hl_docs['README.md'] = ('其他', 'README.md')
    # PPT（仅供参考）
    hl_docs['PPT（仅供参考）/第1章 程序设计概述_BNN.pdf'] = ('课件', '第01章_程序设计概述_课件.pdf')
    hl_docs['PPT（仅供参考）/第2章 数据及运算_BNN.pdf'] = ('课件', '第02章_数据及运算_课件.pdf')
    hl_docs['PPT（仅供参考）/第3章 流程控制.pdf'] = ('课件', '第03章_流程控制_课件.pdf')
    hl_docs['PPT（仅供参考）/第4章 数组.pdf'] = ('课件', '第04章_数组_课件.pdf')
    hl_docs['PPT（仅供参考）/第5章 指针.pdf'] = ('课件', '第05章_指针_课件.pdf')
    hl_docs['PPT（仅供参考）/第6章 函数.pdf'] = ('课件', '第06章_函数_课件.pdf')
    # WWB 课件
    wwb = {
        '第0章 数制与编码-位运算.pptx': '第00章_数制与编码_位运算_课件.pptx',
        '第0章 数制与编码1.pptx': '第00章_数制与编码1_课件.pptx',
        '第1章 C语言概述.pptx': '第01章_C语言概述_课件.pptx',
        '第2章-1 基本数据类型.pptx': '第02章-1_基本数据类型_课件.pptx',
        '第2章-2 运算符.pptx': '第02章-2_运算符_课件.pptx',
        '第2章-3 数据的输入输出.pptx': '第02章-3_数据的输入输出_课件.pptx',
        '第3章 选择结构.pptx': '第03章_选择结构_课件.pptx',
        '第4章 循环结构-1.pptx': '第04章_循环结构-1_课件.pptx',
        '第4章 循环结构-2.pptx': '第04章_循环结构-2_课件.pptx',
        '第5章 数组-1.pptx': '第05章_数组-1_课件.pptx',
        '第5章 数组-2.pptx': '第05章_数组-2_课件.pptx',
        '第6章 函数-1.pptx': '第06章_函数-1_课件.pptx',
        '第6章 函数-2.pptx': '第06章_函数-2_课件.pptx',
        '第6章 函数3 编译预处理.pptx': '第06章_函数3_编译预处理_课件.pptx',
        '第7章 指针-1.pptx': '第07章_指针-1_课件.pptx',
        '第7章 指针-2.pptx': '第07章_指针-2_课件.pptx',
    }
    for k, v in wwb.items():
        hl_docs['WWB/' + k] = ('课件', v)
    hl_docs['WWB/编程题练习.rar'] = ('习题与答案', '编程题练习_含参考答案.rar')
    # ppt 课件
    hl_docs['ppt/高级语言程序设计教学大纲.doc'] = ('其他', '高级语言程序设计_教学大纲.doc')
    hl_docs['ppt/高级语言程序设计第06章－数组.ppt'] = ('课件', '第06章_数组_课件.ppt')
    hl_docs['ppt/高级语言程序设计第07章－函数.ppt'] = ('课件', '第07章_函数_课件.ppt')
    hl_docs['ppt/高级语言程序设计第07章－预处理命令.ppt'] = ('课件', '第07章_预处理命令_课件.ppt')
    hl_docs['ppt/高级语言程序设计第08章－指针 .ppt'] = ('课件', '第08章_指针_课件.ppt')
    hl_docs['ppt/高级语言程序设计第09章－结构体 .ppt'] = ('课件', '第09章_结构体_课件.ppt')
    # 作业截图
    for f in ['321.8.png', '321.9.png', '321.10.png', '327.3.png', '327.4.png', '327.5.png', '327.6.png']:
        hl_docs['作业/' + f] = ('代码与项目', f, '', '', '', '作业')
    # 资料 参考书/复习
    hl_docs.update({
        '资料/参考书-C.Primer.Plus.rar': ('教材', 'C_Primer_Plus_参考书.rar'),
        '资料/参考书-Pointers On C.rar': ('教材', 'Pointers_on_C_参考书.rar'),
        '资料/参考书-深入理解C指针.rar': ('教材', '深入理解C指针_参考书.rar'),
        '资料/资料-C常见的问题.pdf': ('教材', 'C语言常见问题集.pdf'),
        '资料/资料-C语言复习题.doc': ('习题与答案', 'C语言复习题.doc'),
        '资料/资料-C语言指针用法详解.pdf': ('笔记与复习', 'C语言指针用法详解.pdf'),
        '资料/资料-C语言程序设计+复习题库.pdf': ('习题与答案', 'C语言程序设计复习题库.pdf'),
        '资料/资料-C语言设计时常见错误.pdf': ('笔记与复习', 'C语言设计时常见错误.pdf'),
        '资料/资料-C语言重要知识点.pdf': ('笔记与复习', 'C语言重要知识点.pdf'),
        '资料/资料-C语言课设论文参考.docx': ('作业与实验', '学生成绩管理系统_课程设计论文参考.docx'),
        '资料/资料-C陷阱与缺陷.pdf': ('教材', 'C陷阱与缺陷.pdf'),
        '资料/第四版例题代码rar_2.rar': ('代码与项目', '第四版例题代码.rar', '', '', '', '第四版例题代码'),
        '资料/第四版部分习题代码rar_1.rar': ('代码与项目', '第四版部分习题代码.rar', '', '', '', '第四版部分习题代码'),
    })
    # 通用资料
    for i in range(1, 13):
        hl_docs['通用资料/第%02d章.pdf' % i] = ('教材', '高级语言程序设计_第%02d章.pdf' % i)
    hl_docs['通用资料/第14章.pdf'] = ('教材', '高级语言程序设计_第14章.pdf')
    hl_docs['通用资料/Dev C  使用教程.doc'] = ('其他', 'Dev_C++使用教程.doc')
    hl_docs['通用资料/datafile.rar'] = ('代码与项目', 'datafile.rar')
    # 通用资料/c语言
    hl_docs.update({
        '通用资料/c语言/C语言全部知识点复习资料.pdf': ('笔记与复习', 'C语言全部知识点复习资料.pdf'),
        '通用资料/c语言/C语言复习题库(1).pdf': ('习题与答案', 'C语言复习题库.pdf'),
        '通用资料/c语言/C语言知识点总结【完美版】.pdf': ('笔记与复习', 'C语言知识点总结.pdf'),
        '通用资料/c语言/C语言程序设计(谭浩强)第四版-课后答案.pdf': ('习题与答案', 'C语言程序设计_谭浩强第四版_课后答案.pdf'),
        '通用资料/c语言/C语言程序设计思维导图.rar': ('笔记与复习', 'C语言程序设计_思维导图.rar'),
        '通用资料/c语言/PPT.rar': ('课件', 'C语言程序设计_课件.rar'),
        '通用资料/c语言/c语言经典题目.pdf': ('习题与答案', 'C语言经典题目.pdf'),
        '通用资料/c语言/《C语言程序设计》知识点总结.pdf': ('笔记与复习', 'C语言程序设计_知识点总结.pdf'),
        '通用资料/c语言/大学C语言期末考试练习题(带详解答案).pdf': ('习题与答案', '大学C语言期末考试练习题_含详解答案.pdf'),
        '通用资料/c语言/C语言程序设计期末考试试题(含答案).pdf': (
            '试卷', 'C语言程序设计_期末考试_试卷及答案.pdf', '期末', '',
            '高级语言程序设计|||期末|C语言程序设计期末考试试题'),
        '通用资料/c语言/C语言程序设计试题.pdf': (
            '试卷', 'C语言程序设计_试题.pdf', '', '',
            '高级语言程序设计||||C语言程序设计试题'),
        '通用资料/c语言/C语言程序设计试题及答案.pdf': (
            '试卷', 'C语言程序设计_试题及答案.pdf', '', '',
            '高级语言程序设计||||C语言程序设计试题及答案'),
    })
    # 木木火山实验报告
    wood_map = {
        'Chapter3作业.docx': '第3章作业_实验报告.docx',
        'Chapter3作业第四大题.pdf': '第3章作业_第四大题_实验报告.pdf',
        'WB2214161实验七 实验报告.pdf': '实验七_实验报告.pdf',
        'WB2214161实验九 实验报告.pdf': '实验九_实验报告.pdf',
        'WB2214161实验二 实验报告.pdf': '实验二_实验报告.pdf',
        'WB2214161实验五 实验报告.pdf': '实验五_实验报告.pdf',
        'WB2214161实验八 实验报告.pdf': '实验八_实验报告.pdf',
        'WB2214161实验六 实验报告.pdf': '实验六_实验报告.pdf',
        'WB2214161实验四 实验报告.pdf': '实验四_实验报告.pdf',
        'WB2214161实验三 实验报告.pdf': '实验三_实验报告_版本2.pdf',
        '实验11实验报告.md': '实验11_实验报告.md',
        '实验11实验报告.pdf': '实验11_实验报告.pdf',
        '实验一 实验报告.docx': '实验一_实验报告.docx',
        '实验七 实验报告.docx': '实验七_实验报告.docx',
        '实验三 实验报告.docx': '实验三_实验报告.docx',
        '实验三 实验报告.pdf': '实验三_实验报告.pdf',
        '实验九 实验报告.docx': '实验九_实验报告.docx',
        '实验五 实验报告.docx': '实验五_实验报告.docx',
        '实验八 实验报告.docx': '实验八_实验报告.docx',
        '实验六 实验报告.docx': '实验六_实验报告.docx',
        '实验四 实验报告.docx': '实验四_实验报告.docx',
        '实验报告12.md': '实验12_实验报告.md',
        '实验报告12.pdf': '实验12_实验报告.pdf',
        '实验报告十.md': '实验十_实验报告.md',
        '实验报告十.pdf': '实验十_实验报告.pdf',
        '第6章习题 编程题.md': '第6章习题_编程题.md',
        '第6章习题 编程题.pdf': '第6章习题_编程题.pdf',
        '第7章习题 编程题.pdf': '第7章习题_编程题.pdf',
    }
    for k, v in wood_map.items():
        hl_docs['木木火山实验报告/' + k] = ('作业与实验', v, '', '', '', '实验报告')

    # 高级语言试卷（含多来源/重复/版本）
    def hl_exam(rel, type_, name, period='', year='', dk='', duplicate_of=''):
        hl_docs[rel] = (type_, name, period, year, dk, '', duplicate_of)

    hl_exam('历年试卷/高级语言程序设计20-21期中.docx', '试卷',
            '2020-2021学年_期中_高级语言程序设计_试卷_版本2.docx', '期中', '2020-2021',
            '高级语言程序设计|2020-2021||期中|期中卷', 'm_471c12c1848c00f6')
    hl_exam('期末试卷/2020年高级语言程序设计a卷.pdf', '试卷',
            '2020-2021学年_第一学期_期末_高级语言程序设计_A卷_试卷.pdf', '期末', '2020-2021',
            '高级语言程序设计|2020-2021|第一学期|期末|A卷')
    hl_exam('试卷/2007-2008高级语言程序设计.doc', '试卷',
            '2007-2008学年_第一学期_期末_高级语言程序设计_A卷_试卷.doc', '期末', '2007-2008',
            '高级语言程序设计|2007-2008|第一学期|期末|A卷')
    hl_exam('试卷/2007-2008高级语言程序设计答案.doc', '答案与解析',
            '2007-2008学年_第一学期_期末_高级语言程序设计_A卷_答案.doc', '期末', '2007-2008',
            '高级语言程序设计|2007-2008|第一学期|期末|A卷')
    hl_exam('试卷/2009-2010学年第1学期高级语言程序设计B卷.doc', '试卷',
            '2009-2010学年_第一学期_期末_高级语言程序设计_B卷_试卷.doc', '期末', '2009-2010',
            '高级语言程序设计|2009-2010|第一学期|期末|B卷')
    hl_exam('试卷/2009-2010学年第1学期高级语言程序设计B卷答案.doc', '答案与解析',
            '2009-2010学年_第一学期_期末_高级语言程序设计_B卷_答案.doc', '期末', '2009-2010',
            '高级语言程序设计|2009-2010|第一学期|期末|B卷')
    hl_exam('试卷/2010-2011学年第1学期高级语言程序设计A卷答案.doc', '答案与解析',
            '2010-2011学年_第一学期_期末_高级语言程序设计_A卷_答案.doc', '期末', '2010-2011',
            '高级语言程序设计|2010-2011|第一学期|期末|A卷')
    hl_exam('试卷/2011-2012高级语言程序设计A.doc', '试卷',
            '2011-2012学年_第一学期_期末_高级语言程序设计_A卷_试卷.doc', '期末', '2011-2012',
            '高级语言程序设计|2011-2012|第一学期|期末|A卷')
    hl_exam('试卷/2011-2012高级语言程序设计B.doc', '试卷',
            '2011-2012学年_第一学期_期末_高级语言程序设计_B卷_试卷.doc', '期末', '2011-2012',
            '高级语言程序设计|2011-2012|第一学期|期末|B卷')
    hl_exam('试卷/2012-2013高级语言程序设计A.doc', '试卷',
            '2012-2013学年_第一学期_期末_高级语言程序设计_A卷_试卷.doc', '期末', '2012-2013',
            '高级语言程序设计|2012-2013|第一学期|期末|A卷')
    hl_exam('试卷/2012-2013高级语言程序设计A答案.doc', '答案与解析',
            '2012-2013学年_第一学期_期末_高级语言程序设计_A卷_答案.doc', '期末', '2012-2013',
            '高级语言程序设计|2012-2013|第一学期|期末|A卷')
    hl_exam('试卷/2012-2013高级语言程序设计B.doc', '试卷',
            '2012-2013学年_第一学期_期末_高级语言程序设计_B卷_试卷.doc', '期末', '2012-2013',
            '高级语言程序设计|2012-2013|第一学期|期末|B卷')
    hl_exam('试卷/2012-2013高级语言程序设计B答案.doc', '答案与解析',
            '2012-2013学年_第一学期_期末_高级语言程序设计_B卷_答案.doc', '期末', '2012-2013',
            '高级语言程序设计|2012-2013|第一学期|期末|B卷')
    hl_exam('试卷/2013-2014高级语言程序设计试卷（A）.doc', '试卷',
            '2013-2014学年_第一学期_期末_高级语言程序设计_A卷_试卷.doc', '期末', '2013-2014',
            '高级语言程序设计|2013-2014|第一学期|期末|A卷')
    hl_exam('试卷/2013-2014高级语言程序设计试卷（A）答案.doc', '答案与解析',
            '2013-2014学年_第一学期_期末_高级语言程序设计_A卷_答案.doc', '期末', '2013-2014',
            '高级语言程序设计|2013-2014|第一学期|期末|A卷')
    hl_exam('试卷/2017－2018学年A卷第1学期《高级语言程序设计期终考试.doc', '试卷',
            '2017-2018学年_第一学期_期末_高级语言程序设计_A卷_试卷.doc', '期末', '2017-2018',
            '高级语言程序设计|2017-2018|第一学期|期末|A卷')
    hl_exam('试卷/2017－2018学年A卷答案第1学期《高级语言程序设计》期终考试.doc', '答案与解析',
            '2017-2018学年_第一学期_期末_高级语言程序设计_A卷_答案.doc', '期末', '2017-2018',
            '高级语言程序设计|2017-2018|第一学期|期末|A卷')
    hl_exam('试卷/2017－2018学年B卷第1学期《高级语言程序设计》期终.doc', '试卷',
            '2017-2018学年_第一学期_期末_高级语言程序设计_B卷_试卷.doc', '期末', '2017-2018',
            '高级语言程序设计|2017-2018|第一学期|期末|B卷')
    hl_exam('试卷/2017－2018学年B卷答案第1学期《高级语言程序设计》期终.doc', '答案与解析',
            '2017-2018学年_第一学期_期末_高级语言程序设计_B卷_答案.doc', '期末', '2017-2018',
            '高级语言程序设计|2017-2018|第一学期|期末|B卷')
    hl_exam('试卷/2018－2019学年第一学期《高级语言程序设计》期终考试A卷-ver3-参考答案.docx', '答案与解析',
            '2018-2019学年_第一学期_期末_高级语言程序设计_A卷_答案.docx', '期末', '2018-2019',
            '高级语言程序设计|2018-2019|第一学期|期末|A卷')
    hl_exam('试卷/2018－2019学年第一学期《高级语言程序设计》期终考试B卷 - 参考答案.docx', '答案与解析',
            '2018-2019学年_第一学期_期末_高级语言程序设计_B卷_答案.docx', '期末', '2018-2019',
            '高级语言程序设计|2018-2019|第一学期|期末|B卷')
    hl_exam('试卷/2018－2019学年第一学期《高级语言程序设计》期终考试B卷.docx', '试卷',
            '2018-2019学年_第一学期_期末_高级语言程序设计_B卷_试卷.docx', '期末', '2018-2019',
            '高级语言程序设计|2018-2019|第一学期|期末|B卷')
    hl_exam('试卷/2019-2020高级语言程序设计期终A卷.docx', '试卷',
            '2019-2020学年_第一学期_期末_高级语言程序设计_A卷_试卷.docx', '期末', '2019-2020',
            '高级语言程序设计|2019-2020|第一学期|期末|A卷')
    hl_exam('试卷/2019-2020高级语言程序设计期终A卷答案.docx', '答案与解析',
            '2019-2020学年_第一学期_期末_高级语言程序设计_A卷_答案.docx', '期末', '2019-2020',
            '高级语言程序设计|2019-2020|第一学期|期末|A卷')
    hl_exam('试卷/2019-2020高级语言程序设计试卷B卷.docx', '试卷',
            '2019-2020学年_第一学期_期末_高级语言程序设计_B卷_试卷.docx', '期末', '2019-2020',
            '高级语言程序设计|2019-2020|第一学期|期末|B卷')
    hl_exam('试卷/2020-2021期中.doc', '试卷',
            '2020-2021学年_期中_高级语言程序设计_试卷.doc', '期中', '2020-2021',
            '高级语言程序设计|2020-2021||期中|期中卷')
    hl_exam('试卷/2020-2021期中答案.doc', '答案与解析',
            '2020-2021学年_期中_高级语言程序设计_答案.doc', '期中', '2020-2021',
            '高级语言程序设计|2020-2021||期中|期中卷')
    hl_exam('试卷/2020年C语言模拟卷.pdf', '试卷',
            '2020年_模拟_高级语言程序设计_试卷.pdf', '模拟', '2020',
            '高级语言程序设计|||模拟|C语言模拟卷')
    hl_exam('试卷/2020年C语言模拟卷答案.pdf', '答案与解析',
            '2020年_模拟_高级语言程序设计_答案.pdf', '模拟', '2020',
            '高级语言程序设计|||模拟|C语言模拟卷')
    hl_exam('试卷/2021-2022期中答案.docx', '答案与解析',
            '2021-2022学年_第一学期_期中_高级语言程序设计_答案.docx', '期中', '2021-2022',
            '高级语言程序设计|2021-2022|第一学期|期中|期中卷')
    hl_exam('试卷/2021-2022期中试卷.docx', '试卷',
            '2021-2022学年_第一学期_期中_高级语言程序设计_试卷.docx', '期中', '2021-2022',
            '高级语言程序设计|2021-2022|第一学期|期中|期中卷')
    hl_exam('试卷/期中/2021-2022期中试卷.docx', '试卷',
            '2021-2022学年_第一学期_期中_高级语言程序设计_试卷_版本2.docx', '期中', '2021-2022',
            '高级语言程序设计|2021-2022|第一学期|期中|期中卷', 'm_e4626d4d5cb60347')
    hl_exam('试卷/期中考试参考题型ST2023cs.pdf', '试卷',
            '2023年_期中_高级语言程序设计_参考题型.pdf', '期中', '2023',
            '高级语言程序设计|2023||期中|参考题型')
    hl_exam('试卷/2021-2022（1）高级语言期末A卷答案 (1).pdf', '答案与解析',
            '2021-2022学年_第一学期_期末_高级语言程序设计_A卷_答案_版本2.pdf', '期末', '2021-2022',
            '高级语言程序设计|2021-2022|第一学期|期末|A卷')
    hl_exam('试卷/2021年高级语言程序设计A卷.pdf', '试卷',
            '2021-2022学年_第一学期_期末_高级语言程序设计_A卷_试卷.pdf', '期末', '2021-2022',
            '高级语言程序设计|2021-2022|第一学期|期末|A卷')
    hl_exam('试卷/2021年高级语言程序设计A卷参考答案.pdf', '答案与解析',
            '2021-2022学年_第一学期_期末_高级语言程序设计_A卷_答案.pdf', '期末', '2021-2022',
            '高级语言程序设计|2021-2022|第一学期|期末|A卷')
    hl_exam('试卷/2021年高级语言程序设计B卷.pdf', '试卷',
            '2021-2022学年_第一学期_期末_高级语言程序设计_B卷_试卷.pdf', '期末', '2021-2022',
            '高级语言程序设计|2021-2022|第一学期|期末|B卷')
    hl_exam('试卷/2021年高级语言程序设计B卷参考答案.pdf', '答案与解析',
            '2021-2022学年_第一学期_期末_高级语言程序设计_B卷_答案.pdf', '期末', '2021-2022',
            '高级语言程序设计|2021-2022|第一学期|期末|B卷')
    hl_exam('试卷/2021－2022学年第一学期《高级语言程序设计》期终考试A卷 (3).pdf', '试卷',
            '2021-2022学年_第一学期_期末_高级语言程序设计_A卷_试卷_版本2.pdf', '期末', '2021-2022',
            '高级语言程序设计|2021-2022|第一学期|期末|A卷')
    hl_exam('试卷/2022－2023学年第一学期《高级语言程序设计》期终A卷参考答案及评分标准.pdf', '答案与解析',
            '2022-2023学年_第一学期_期末_高级语言程序设计_A卷_答案.pdf', '期末', '2022-2023',
            '高级语言程序设计|2022-2023|第一学期|期末|A卷')
    hl_exam('试卷/2022－2023学年第一学期《高级语言程序设计》期终考试A卷(final).pdf', '试卷',
            '2022-2023学年_第一学期_期末_高级语言程序设计_A卷_试卷.pdf', '期末', '2022-2023',
            '高级语言程序设计|2022-2023|第一学期|期末|A卷')
    hl_exam('试卷/2023－2024学年第一学期《高级语言程序设计》期终考试A卷-final.pdf', '试卷',
            '2023-2024学年_第一学期_期末_高级语言程序设计_A卷_试卷.pdf', '期末', '2023-2024',
            '高级语言程序设计|2023-2024|第一学期|期末|A卷')
    hl_exam('试卷/2023－2024学年第一学期《高级语言程序设计》期终考试B卷.pdf', '试卷',
            '2023-2024学年_第一学期_期末_高级语言程序设计_B卷_试卷.pdf', '期末', '2023-2024',
            '高级语言程序设计|2023-2024|第一学期|期末|B卷')
    hl_exam('试卷/2024－2025学年第一学期《高级语言程序设计》期终考试A卷-v5.pdf', '试卷',
            '2024-2025学年_第一学期_期末_高级语言程序设计_A卷_试卷.pdf', '期末', '2024-2025',
            '高级语言程序设计|2024-2025|第一学期|期末|A卷')
    hl_exam('试卷/2024－2025学年第一学期《高级语言程序设计》期终考试B卷-final.pdf', '试卷',
            '2024-2025学年_第一学期_期末_高级语言程序设计_B卷_试卷.pdf', '期末', '2024-2025',
            '高级语言程序设计|2024-2025|第一学期|期末|B卷')
    hl_exam('试卷/23-24C语言期末试卷模拟卷.pdf', '试卷',
            '2023-2024学年_模拟_高级语言程序设计_试卷.pdf', '模拟', '2023-2024',
            '高级语言程序设计|||模拟|C语言模拟卷')
    hl_exam('试卷/23-24C语言试卷期末模拟卷答案.pdf', '答案与解析',
            '2023-2024学年_模拟_高级语言程序设计_答案.pdf', '模拟', '2023-2024',
            '高级语言程序设计|||模拟|C语言模拟卷')
    hl_exam('试卷/期中/15-16C语言期中答案.doc', '答案与解析',
            '2015-2016学年_第二学期_期中_高级语言程序设计_答案.doc', '期中', '2015-2016',
            '高级语言程序设计|2015-2016|第二学期|期中|期中卷')
    hl_exam('试卷/期中/15级C语言期中考试.doc', '试卷',
            '2015-2016学年_第二学期_期中_高级语言程序设计_试卷.doc', '期中', '2015-2016',
            '高级语言程序设计|2015-2016|第二学期|期中|期中卷')
    hl_exam('试卷/期中/2017年C语言试卷B卷(1).doc', '试卷',
            '2017-2018学年_第一学期_期末_C语言程序设计_B卷_试卷.doc', '期末', '2017-2018',
            '高级语言程序设计|2017-2018|第一学期|期末|B卷', 'm_d90d6478a4ee16e3')
    hl_exam('试卷/期中/2017年C语言试卷B卷答案(1).doc', '答案与解析',
            '2017-2018学年_第一学期_期末_高级语言程序设计_B卷_答案_版本2.doc', '期末', '2017-2018',
            '高级语言程序设计|2017-2018|第一学期|期末|B卷')
    hl_exam('试卷/期中/2019C语言期中考试试卷.doc', '试卷',
            '2018-2019学年_第二学期_期中_高级语言程序设计_试卷.doc', '期中', '2018-2019',
            '高级语言程序设计|2018-2019|第二学期|期中|期中卷')
    hl_exam('试卷/期末/2017-2018-1 高级语言程序设计试卷A卷.doc', '试卷',
            '2017-2018学年_第一学期_期末_高级语言程序设计_A卷_试卷_版本2.doc', '期末', '2017-2018',
            '高级语言程序设计|2017-2018|第一学期|期末|A卷')
    hl_exam('试卷/期末/2017-2018-1 高级语言程序设计试卷A卷答案.doc', '答案与解析',
            '2017-2018学年_第一学期_期末_高级语言程序设计_A卷_答案_版本2.doc', '期末', '2017-2018',
            '高级语言程序设计|2017-2018|第一学期|期末|A卷')
    hl_exam('试卷/期末/2017-2018-1 高级语言程序设计试卷B卷.doc', '试卷',
            '2017-2018学年_第一学期_期末_高级语言程序设计_B卷_试卷_版本2.doc', '期末', '2017-2018',
            '高级语言程序设计|2017-2018|第一学期|期末|B卷')
    hl_exam('试卷/期末/2018-2019-2 高级语言程序设计试卷A卷(1).doc', '试卷',
            '2018-2019学年_第二学期_期末_高级语言程序设计_A卷_试卷.doc', '期末', '2018-2019',
            '高级语言程序设计|2018-2019|第二学期|期末|A卷')
    hl_exam('试卷/期末/2018-2019-2 高级语言程序设计试卷A卷答案.doc', '答案与解析',
            '2018-2019学年_第二学期_期末_高级语言程序设计_A卷_答案.doc', '期末', '2018-2019',
            '高级语言程序设计|2018-2019|第二学期|期末|A卷')
    hl_exam('试卷/期末/2018-2019-2 高级语言程序设计试卷B卷.doc', '试卷',
            '2018-2019学年_第二学期_期末_高级语言程序设计_B卷_试卷.doc', '期末', '2018-2019',
            '高级语言程序设计|2018-2019|第二学期|期末|B卷')
    hl_exam('试卷/期末/2018-2019-2 高级语言程序设计试卷B卷答案.doc', '答案与解析',
            '2018-2019学年_第二学期_期末_高级语言程序设计_B卷_答案.doc', '期末', '2018-2019',
            '高级语言程序设计|2018-2019|第二学期|期末|B卷')
    hl_exam('试卷/期末/【C语言·期末】2019A.pdf', '试卷',
            '2019-2020学年_第一学期_期末_高级语言程序设计_A卷_试卷及答案.pdf', '期末', '2019-2020',
            '高级语言程序设计|2019-2020|第一学期|期末|A卷')
    hl_exam('试卷/期末/高级C语言某年期末(A卷)及答案.pdf', '试卷',
            '高级语言程序设计_某年期末_A卷_试卷及答案.pdf', '期末', '',
            '高级语言程序设计|||期末|A卷')
    hl_exam('资料/【C语言·期中】2022-1.pdf', '试卷',
            '2022-2023学年_第一学期_期中_高级语言程序设计_试卷.pdf', '期中', '2022-2023',
            '高级语言程序设计|2022-2023|第一学期|期中|期中卷')

    # ---------- 逐条归类 ----------
    unmapped = []
    for m in mats:
        course, rel = m['course'], m['relpath']
        base = rel.split('/')[-1]
        if course == 'C语言':
            if rel.startswith('C代码/'):
                if rel in c_code_map:
                    t, name, sub = c_code_map[rel]
                    put(m, type=t, name=name, subdir=sub)
                else:
                    sub = 'C代码' if rel.count('/') == 1 else '/'.join(rel.split('/')[:-1])
                    put(m, type='代码与项目', name=base, subdir=sub)
            elif rel in c_code_names:
                spec = c_code_names[rel]
                t, name = spec[0], spec[1]
                period = spec[2] if len(spec) > 2 else ''
                year = spec[3] if len(spec) > 3 else ''
                dk = spec[4] if len(spec) > 4 else ''
                put(m, type=t, name=name, period=period, year=year, dedupe_key=dk)
            else:
                unmapped.append((course, rel))
        elif course == 'Python':
            if rel in py_map:
                add_simple(m, py_map[rel])
            else:
                unmapped.append((course, rel))
        elif course == '信息技术基础':
            if rel in it_map:
                add_simple(m, it_map[rel])
            else:
                unmapped.append((course, rel))
        elif course == '程序设计基础':
            if rel in pd_map:
                add_simple(m, pd_map[rel])
            elif rel.startswith('通用资料/'):
                unmapped.append((course, rel))
            else:
                unmapped.append((course, rel))
        elif course == '面向对象程序设计':
            if rel in oop_top:
                add_simple(m, oop_top[rel])
            elif rel.startswith('实验/Personal-bank-account-management/'):
                fn = rel.split('/', 2)[2]
                if fn in oop_personal:
                    t, name = oop_personal[fn]
                    put(m, type=t, name=name, subdir='实验/Personal-bank-account-management')
                else:
                    unmapped.append((course, rel))
            elif rel.startswith('实验/面向对象程序设计实验课程作业-/'):
                parts = rel.split('/')
                # 实验 / 面向对象程序设计实验课程作业- / -第X次实验 / file
                raw_dir = parts[2]
                exp = raw_dir.lstrip('-')
                fn = parts[-1]
                sub = '实验/面向对象程序设计实验课程作业/' + exp
                if fn.endswith('.docx'):
                    name = exp + '_实验报告.docx'
                    put(m, type='作业与实验', name=name, subdir=sub)
                else:
                    put(m, type='代码与项目', name=fn, subdir=sub)
            else:
                unmapped.append((course, rel))
        elif course == '高级语言程序设计':
            if rel in hl_docs:
                spec = hl_docs[rel]
                t, name = spec[0], spec[1]
                period = spec[2] if len(spec) > 2 else ''
                year = spec[3] if len(spec) > 3 else ''
                dk = spec[4] if len(spec) > 4 else ''
                sub = spec[5] if len(spec) > 5 else ''
                dup = spec[6] if len(spec) > 6 else ''
                put(m, type=t, name=name, period=period, year=year, dedupe_key=dk, subdir=sub, duplicate_of=dup)
            elif rel.startswith('资料/第四版例题代码rar_2/'):
                rest = rel[len('资料/第四版例题代码rar_2/'):]
                sub = '第四版例题代码' + ('/' + '/'.join(rest.split('/')[:-1]) if '/' in rest else '')
                put(m, type='代码与项目', name=base, subdir=sub)
            elif rel.startswith('资料/第四版部分习题代码rar_1/'):
                rest = rel[len('资料/第四版部分习题代码rar_1/'):]
                sub = '第四版部分习题代码' + ('/' + '/'.join(rest.split('/')[:-1]) if '/' in rest else '')
                name = base
                if name == '输出 频率最高的 多个字符.doc':
                    name = '输出频率最高的多个字符.doc'
                put(m, type='代码与项目', name=name, subdir=sub)
            else:
                unmapped.append((course, rel))
        else:
            unmapped.append((course, rel))

    if unmapped:
        print('UNMAPPED', len(unmapped))
        for c, r in unmapped:
            print(' ', c, '|', r)
        raise SystemExit(1)

    # 按输入顺序组装输出
    out_mats = {}
    for m in mats:
        v = out_map[(m['course'], m['relpath'])]
        # 校验扩展名
        ext = m['ext']
        if ext and not v['name'].lower().endswith(ext.lower()):
            raise RuntimeError('ext mismatch: %s -> %s' % (m['relpath'], v['name']))
        out_mats[m['id']] = v

    out = {
        'batch': BATCH,
        'notes': '公共课程序设计基础批：代码/工程类按原项目目录保留在 subdir（第四版例题代码/exNN、第四版部分习题代码/exNN、C代码、OOP 实验工程等），源文件与头文件/工程文件保持同目录；文档类按类型、期次与学年命名。C语言与高级语言程序设计保留各自 course 名；两门课中同名同期试卷来自不同学院时用 _版本2 区分并以同一 dedupe_key 归组。仅对确认内容相同的副本标 duplicate_of（3 条）。需人工复核：1) 高级语言/通用资料/第01-14章.pdf 为加密 PDF，按页数与结构暂归教材，未能核验书名；2) 高级语言/试卷/期中考试参考题型ST2023cs.pdf 加密，暂按 2023 期中试卷；3) 文件名与页眉不一致：C语言 2021-2022期末B卷页眉写 2020-2021、IC 2017-2018-1 A卷页眉写 2016-2017-2、23-24模拟卷页眉写 2020-2021、2007-2008答案页眉写第二学期，均以文件名/配套试卷为准；4) Python/通用资料/File.doc 与面向对象.doc 文字提取失败，按命名与图片内容推断为实验10/实验9实验报告；5) 2020-2021第一学期期末A卷试卷在 C语言(清朝老卷) 与高级语言(期末试卷) 各有一份完全同文副本，因分属两门 course 未跨课程标 duplicate_of；6) 2022-2023期中周三下午(1)含参考答案，与空白周三下午卷为不同试卷；OOP 试卷1/2/3 内嵌答案按 _试卷及答案 命名。',
        'course_map': {},
        'materials': out_mats,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    # 统计与冲突检查
    print('written', OUT, 'count', len(out_mats))
    types = Counter(v['type'] for v in out_mats.values())
    print('types:', dict(types))
    print('courses:', Counter(m['course'] for m in mats))
    print('dedupe_key non-empty:', sum(1 for v in out_mats.values() if v['dedupe_key']))
    print('duplicate_of non-empty:', sum(1 for v in out_mats.values() if v['duplicate_of']))
    # 目标路径冲突（忽略 duplicate_of）
    paths = defaultdict(list)
    for m in mats:
        v = out_mats[m['id']]
        if v['duplicate_of']:
            continue
        parts = [m['category'], m['course'], v['type']]
        for x in ('volume', 'period'):
            if v[x]:
                parts.append(v[x])
        if v['subdir']:
            parts.append(v['subdir'])
        parts.append(v['name'])
        paths['/'.join(parts)].append(m['id'])
    dups = {k: ids for k, ids in paths.items() if len(ids) > 1}
    print('path collisions:', len(dups))
    for k, ids in list(dups.items())[:20]:
        print('  ', k, ids)
    # 同名 basename 重复情况（不同 subdir 正常）
    # 重复引用检查
    ids = {m['id'] for m in mats}
    for mid, v in out_mats.items():
        if v['duplicate_of'] and v['duplicate_of'] not in ids:
            print('BAD duplicate_of', mid, v['duplicate_of'])
        if v['duplicate_of'] == mid:
            print('SELF duplicate_of', mid)
    # 扫描 forbidden names
    bad = []
    for mid, v in out_mats.items():
        n = v['name']
        if not n or n.strip() != n or any(c in n for c in '<>:"/\\|?*'):
            bad.append((mid, n))
        if '/..' in v['subdir'] or v['subdir'].startswith('/') or '\\' in v['subdir']:
            bad.append((mid, 'subdir:' + v['subdir']))
    print('bad names/subdirs:', bad[:10])


if __name__ == '__main__':
    main()
