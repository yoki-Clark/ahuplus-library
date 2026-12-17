# -*- coding: utf-8 -*-
"""生成 career-leap-competition 批次的精细化整理映射。

用法: python -I normalization/tools/career-leap-competition.py
读取 normalization/batches_input/career-leap-competition.json，
写出 normalization/batches/career-leap-competition.json。

策略:
- 安徽大学飞跃手册（397 条）: 全部 10_经验与攻略，subdir 保留原 docs/ 相对目录，
  文件名原样保留（含大写扩展名与空格），确保 Markdown/_media/HTML 相对链接不破坏；
  首页与导航文件也放在同一类型目录下，避免 docsify 根相对链接跨类型目录失效。
- 竞赛（数学建模/数维杯/美赛）: 按教材/笔记与复习/试卷/答案与解析/作业与实验/
  代码与项目/其他分组；代码、数据与模型工具箱保留原项目 subdir；作业保留原 subdir。
- 其余两门经验类课程: 10_经验与攻略。
- 近似重复检查后无应合并项（md+pdf 为互补格式、同名 2 篇为不同文章），
  duplicate_of 全部为空，dedupe_key 全部为空。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BATCH = 'career-leap-competition'
IN_PATH = os.path.join(ROOT, 'normalization', 'batches_input', BATCH + '.json')
OUT_PATH = os.path.join(ROOT, 'normalization', 'batches', BATCH + '.json')

LEAP_COURSE = '安徽大学飞跃手册'
LEAP_TYPE = '经验与攻略'

# (course, relpath) -> dict(type, subdir, name, period, year)
COMPETITION = {
    # ---------- 数学建模 ----------
    ('数学建模', '单时间序列工具箱V2/TSpredict_v2.p'): dict(
        type='代码与项目', subdir='单时间序列工具箱V2', name='TSpredict_v2.p'),
    ('数学建模', '单时间序列工具箱V2/TSpredict_v2_UTF8.p'): dict(
        type='代码与项目', subdir='单时间序列工具箱V2', name='TSpredict_v2_UTF8.p'),
    ('数学建模', '单时间序列工具箱V2/color_list.mat'): dict(
        type='代码与项目', subdir='单时间序列工具箱V2', name='color_list.mat'),
    ('数学建模', '单时间序列工具箱V2/data1.mat'): dict(
        type='代码与项目', subdir='单时间序列工具箱V2', name='data1.mat'),
    ('数学建模', '单时间序列工具箱V2/data_load.mat'): dict(
        type='代码与项目', subdir='单时间序列工具箱V2', name='data_load.mat'),
    ('数学建模', '单时间序列工具箱V2/data_zouqi.mat'): dict(
        type='代码与项目', subdir='单时间序列工具箱V2', name='data_zouqi.mat'),
    ('数学建模', '单时间序列工具箱V2/matlab.mat'): dict(
        type='代码与项目', subdir='单时间序列工具箱V2', name='matlab.mat'),
    ('数学建模', '单时间序列工具箱V2/时间测试数据.xlsx'): dict(
        type='代码与项目', subdir='单时间序列工具箱V2', name='时间测试数据.xlsx'),
    ('数学建模', '数学建模论文中的常见错误-以课后大作业为例.pdf'): dict(
        type='笔记与复习', subdir='', name='数学建模论文中的常见错误-以课后大作业为例.pdf'),
    ('数学建模', '数学模型与数学建模_13482326(1).pdf'): dict(
        type='教材', subdir='', name='数学模型与数学建模.pdf'),
    ('数学建模', '第一次作业3月16日/数学建模第一次作业.docx'): dict(
        type='作业与实验', subdir='第一次作业3月16日', name='数学建模第一次作业.docx'),
    ('数学建模', '第二次作业4月12日/数学建模第二次作业.docx'): dict(
        type='作业与实验', subdir='第二次作业4月12日', name='数学建模第二次作业.docx'),
    # 第一次作业 图片还原: 目标图片
    ('数学建模', '第一次作业3月16日/图片还原/图片/作业1_图1.png'): dict(
        type='作业与实验', subdir='第一次作业3月16日/图片还原/图片', name='作业1_图1.png'),
    ('数学建模', '第一次作业3月16日/图片还原/图片/作业1_图3.png'): dict(
        type='作业与实验', subdir='第一次作业3月16日/图片还原/图片', name='作业1_图3.png'),
    ('数学建模', '第一次作业3月16日/图片还原/图片/作业1_图5.png'): dict(
        type='作业与实验', subdir='第一次作业3月16日/图片还原/图片', name='作业1_图5.png'),
    ('数学建模', '第一次作业3月16日/图片还原/图片/作业2_Fig1.png'): dict(
        type='作业与实验', subdir='第一次作业3月16日/图片还原/图片', name='作业2_Fig1.png'),
    ('数学建模', '第一次作业3月16日/图片还原/图片/作业2_Fig4.png'): dict(
        type='作业与实验', subdir='第一次作业3月16日/图片还原/图片', name='作业2_Fig4.png'),
    ('数学建模', '第一次作业3月16日/图片还原/图片/作业3_fig4.png'): dict(
        type='作业与实验', subdir='第一次作业3月16日/图片还原/图片', name='作业3_fig4.png'),
    ('数学建模', '第一次作业3月16日/图片还原/图片/模板1_fig1.png'): dict(
        type='作业与实验', subdir='第一次作业3月16日/图片还原/图片', name='模板1_fig1.png'),
    ('数学建模', '第一次作业3月16日/图片还原/图片/模板2_Fig3.png'): dict(
        type='作业与实验', subdir='第一次作业3月16日/图片还原/图片', name='模板2_Fig3.png'),
    ('数学建模', '第一次作业3月16日/图片还原/图片/模板3_fig3(1).png'): dict(
        type='作业与实验', subdir='第一次作业3月16日/图片还原/图片', name='模板3_fig3.png'),
    # 第一次作业 图片还原: 绘图源文件
    ('数学建模', '第一次作业3月16日/图片还原/源文件/作业1_图1.xmind'): dict(
        type='作业与实验', subdir='第一次作业3月16日/图片还原/源文件', name='作业1_图1.xmind'),
    ('数学建模', '第一次作业3月16日/图片还原/源文件/作业1_图3.xmind'): dict(
        type='作业与实验', subdir='第一次作业3月16日/图片还原/源文件', name='作业1_图3.xmind'),
    ('数学建模', '第一次作业3月16日/图片还原/源文件/作业1_图5.drawio'): dict(
        type='作业与实验', subdir='第一次作业3月16日/图片还原/源文件', name='作业1_图5.drawio'),
    ('数学建模', '第一次作业3月16日/图片还原/源文件/作业2_Fig1.eddx'): dict(
        type='作业与实验', subdir='第一次作业3月16日/图片还原/源文件', name='作业2_Fig1.eddx'),
    ('数学建模', '第一次作业3月16日/图片还原/源文件/作业2_Fig4.eddx'): dict(
        type='作业与实验', subdir='第一次作业3月16日/图片还原/源文件', name='作业2_Fig4.eddx'),
    ('数学建模', '第一次作业3月16日/图片还原/源文件/作业3_fig4.eddx'): dict(
        type='作业与实验', subdir='第一次作业3月16日/图片还原/源文件', name='作业3_fig4.eddx'),
    ('数学建模', '第一次作业3月16日/图片还原/源文件/模板1_fig1.eddx'): dict(
        type='作业与实验', subdir='第一次作业3月16日/图片还原/源文件', name='模板1_fig1.eddx'),
    ('数学建模', '第一次作业3月16日/图片还原/源文件/模板2.Fig.3.eddx'): dict(
        type='作业与实验', subdir='第一次作业3月16日/图片还原/源文件', name='模板2.Fig.3.eddx'),
    ('数学建模', '第一次作业3月16日/图片还原/源文件/模板3_Fig2.eddx'): dict(
        type='作业与实验', subdir='第一次作业3月16日/图片还原/源文件', name='模板3_Fig2.eddx'),
    ('数学建模', '美赛杂志/UMAP412.pdf'): dict(
        type='教材', subdir='美赛杂志', name='UMAP412.pdf'),
    ('数学建模', '美赛杂志/UMAP_44-3_SM.pdf'): dict(
        type='教材', subdir='美赛杂志', name='UMAP_44-3_SM.pdf'),
    ('数学建模', '美赛杂志/UMAP_44-4.pdf'): dict(
        type='教材', subdir='美赛杂志', name='UMAP_44-4.pdf'),
    # ---------- 数维杯 ----------
    ('数维杯', '2024_“ShuWei Cup”C_Problem.pdf'): dict(
        type='试卷', subdir='2024数维杯国际赛', period='其他', year='2024',
        name='2024_数维杯_C题_题目_英文.pdf'),
    ('数维杯', 'C题.md'): dict(
        type='试卷', subdir='2024数维杯国际赛', period='其他', year='2024',
        name='2024_数维杯_C题_题目_中文.md'),
    ('数维杯', 'C2024111431582.pdf'): dict(
        type='答案与解析', subdir='2024数维杯国际赛', period='其他', year='2024',
        name='2024_数维杯_C题_参赛论文_2024111431582.pdf'),
    ('数维杯', 'Attachment 1.xlsx'): dict(
        type='代码与项目', subdir='2024数维杯国际赛', year='2024',
        name='Attachment_1.xlsx'),
    ('数维杯', 'Chapter 6.1 of 《Space-Time Reference Systems》.pdf'): dict(
        type='教材', subdir='2024数维杯国际赛',
        name='Space-Time_Reference_Systems_Chapter_6.1.pdf'),
    ('数维杯', 'Our work.eddx'): dict(
        type='其他', subdir='2024数维杯国际赛', year='2024', name='Our_work.eddx'),
    ('数维杯', 'README.md'): dict(
        type='其他', subdir='2024数维杯国际赛', year='2024', name='README.md'),
    ('数维杯', 'prompt.md'): dict(
        type='其他', subdir='2024数维杯国际赛', year='2024', name='prompt.md'),
    ('数维杯', 'q1V2_2.py'): dict(
        type='代码与项目', subdir='2024数维杯国际赛', year='2024', name='q1V2_2.py'),
    ('数维杯', 'q2V6_final.py'): dict(
        type='代码与项目', subdir='2024数维杯国际赛', year='2024', name='q2V6_final.py'),
    ('数维杯', 'q3V6_final.py'): dict(
        type='代码与项目', subdir='2024数维杯国际赛', year='2024', name='q3V6_final.py'),
    ('数维杯', 'q4V4_3_final.py'): dict(
        type='代码与项目', subdir='2024数维杯国际赛', year='2024', name='q4V4_3_final.py'),
    # ---------- 美赛 ----------
    ('美赛', '2418161.pdf'): dict(
        type='答案与解析', subdir='', period='其他', year='2024',
        name='2024_美赛_B题_参赛论文_2418161.pdf'),
    ('美赛', 'README.md'): dict(
        type='其他', subdir='', name='README.md'),
    # ---------- 经验类（非飞跃手册） ----------
    ('信息安全专业攻略', 'README.md'): dict(
        type='经验与攻略', subdir='', name='README.md'),
    ('经验分享', '上海交通大学学生生存手册.pdf'): dict(
        type='经验与攻略', subdir='', name='上海交通大学学生生存手册.pdf'),
}


def leap_mapping(relpath):
    relpath = relpath.replace('\\', '/')
    directory, filename = os.path.split(relpath)
    return dict(type=LEAP_TYPE, subdir=directory, name=filename)


def main():
    data = json.load(open(IN_PATH, encoding='utf-8'))
    materials = {}
    used_keys = set()
    for m in data['materials']:
        relpath = m['relpath']
        if m['course'] == LEAP_COURSE:
            mm = leap_mapping(relpath)
        else:
            key = (m['course'], relpath)
            if key not in COMPETITION:
                raise SystemExit(f'unmapped material: {m["id"]} {key}')
            used_keys.add(key)
            mm = COMPETITION[key]
        entry = {
            'type': mm['type'],
            'volume': '',
            'period': mm.get('period', ''),
            'year': mm.get('year', ''),
            'subdir': mm.get('subdir', ''),
            'name': mm['name'],
            'dedupe_key': '',
            'duplicate_of': '',
        }
        materials[m['id']] = entry
    unused = set(COMPETITION) - used_keys
    if unused:
        raise SystemExit(f'unused mapping entries: {sorted(unused)}')

    out = {
        'batch': BATCH,
        'notes': (
            '飞跃手册 397 条全部 type=经验与攻略，subdir 保留原 docs/ 相对目录，'
            '文件名原样保留（含大写扩展名与空格），以免破坏 Markdown/_media/HTML 相对链接；'
            '首页与导航文件亦留在同一类型目录下，避免 docsify 根相对链接跨类型目录失效。'
            '竞赛按类型分组：论文归答案与解析、赛题归试卷、工具书/杂志归教材、'
            '常见错误 PPT 归笔记与复习、作业及图片还原归作业与实验、'
            'MATLAB 工具箱与数维杯脚本/数据归代码与项目（保留项目 subdir）、'
            '流程图与说明归其他。经检查无应合并的重复副本（md+PDF 为互补版本，'
            '同名 2 篇为不同内容），dedupe_key/duplicate_of 均为空。'
        ),
        'course_map': {},
        'materials': materials,
    }
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f'wrote {OUT_PATH}: {len(materials)} materials')
    from collections import Counter
    print(dict(Counter(v['type'] for v in materials.values())))


if __name__ == '__main__':
    main()
