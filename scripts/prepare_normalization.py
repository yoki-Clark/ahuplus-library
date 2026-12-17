# -*- coding: utf-8 -*-
"""为精细整理准备分批输入文件（给子代理处理用，只读 catalog，不改其他文件）。

输出:
    normalization/batches.json
    normalization/batches_input/<batch>.json
"""
import os, sys, json, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    cat = json.load(open(os.path.join(ROOT, 'catalog', 'catalog.json'), encoding='utf-8'))
    ms = cat['materials']
    # 先按课程统计（用于拆分大分类）
    course_counts = collections.Counter()
    for m in ms:
        course_counts[(m['category'], m['course'])] += 1

    def split_balanced(pairs, a, b):
        out = {a: set(), b: set()}
        tot = {a: 0, b: 0}
        for (cat_, course), n in sorted(pairs, key=lambda kv: (-kv[1], kv[0])):
            target = a if tot[a] <= tot[b] else b
            out[target].add((cat_, course))
            tot[target] += n
        return out

    csai_pairs = [(k, n) for k, n in course_counts.items() if k[0] == '学院专业课/计算机与人工智能']
    sbi_pairs = [(k, n) for k, n in course_counts.items() if k[0] == '学院专业课/石溪学院']
    cs_split = split_balanced(csai_pairs, 'cs-ai-1', 'cs-ai-2')
    sbi_split = split_balanced(sbi_pairs, 'sbi-1', 'sbi-2')

    def batch_of(m):
        cat_, course = m['category'], m['course']
        if cat_ in ('公共课/高等数学', '公共课/线性代数', '公共课/概率论与数理统计'):
            return 'public-math'
        if cat_ in ('公共课/大学物理', '公共课/大学英语与四六级', '公共课/思政与军事理论', '公共课/通识选修'):
            return 'public-general'
        if cat_ == '公共课/程序设计基础':
            return 'public-programming'
        if cat_ in ('学科基础/数据结构', '学科基础/离散数学', '学科基础/操作系统', '学科基础/计算机网络',
                    '学科基础/信号与系统', '学科基础/复变函数与数理方程', '学科基础/工程制图'):
            return 'foundation-cs-math'
        if cat_ in ('学科基础/电路与模电数电', '学院专业课/电子信息与集成电路', '学院专业课/互联网与网络空间安全'):
            return 'electronics-security'
        if cat_ == '学科基础/计算机组成与微机原理':
            return 'computer-hardware'
        if cat_ == '学院专业课/计算机与人工智能':
            k = (cat_, course)
            return 'cs-ai-1' if k in cs_split['cs-ai-1'] else 'cs-ai-2'
        if cat_ == '学院专业课/石溪学院':
            k = (cat_, course)
            return 'sbi-1' if k in sbi_split['sbi-1'] else 'sbi-2'
        if cat_ in ('学院专业课/数学与统计', '学院专业课/物理与光电', '学院专业课/文典学院',
                    '工具与模板/学习脚本与软件', '工具与模板/学生手册与培养方案',
                    '工具与模板/实验报告与课程设计模板', '工具与模板/论文模板',
                    '版权待确认/教材与电子书'):
            return 'science-wendian-tools'
        if cat_ in ('升学与发展/保研', '升学与发展/考研', '升学与发展/转专业'):
            return 'career-baoyan-kaoyan'
        if cat_ in ('升学与发展/飞跃手册与经验攻略', '升学与发展/竞赛'):
            return 'career-leap-competition'
        return 'other'

    batches = collections.defaultdict(list)
    for m in ms:
        batches[batch_of(m)].append(m)

    os.makedirs(os.path.join(ROOT, 'normalization', 'batches_input'), exist_ok=True)
    os.makedirs(os.path.join(ROOT, 'normalization', 'batches'), exist_ok=True)
    meta = []
    for bname in sorted(batches):
        items = sorted(batches[bname], key=lambda x: (x['category'], x['course'], x['out_path'], x['id']))
        out = {
            'batch': bname,
            'count': len(items),
            'categories': sorted({m['category'] for m in items}),
            'courses': sorted({f"{m['category']}|{m['course']}" for m in items}),
            'materials': [{
                'id': m['id'],
                'category': m['category'],
                'course': m['course'],
                'title': m['title'],
                'ext': m['ext'],
                'size': m['size'],
                'out_path': m['out_path'],
                'relpath': m['relpath'],
                'sources': [{'repo': s['repo'], 'path': s['path']} for s in m['sources']],
                'flags': m.get('flags', []),
            } for m in items],
        }
        json.dump(out, open(os.path.join(ROOT, 'normalization', 'batches_input', bname + '.json'), 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        meta.append({'batch': bname, 'count': len(items),
                     'categories': out['categories'], 'courses': out['courses']})
        print(f"{bname}: {len(items)} items, {len(out['categories'])} categories, {len(out['courses'])} courses")
    json.dump({'total': sum(x['count'] for x in meta), 'batches': meta},
              open(os.path.join(ROOT, 'normalization', 'batches.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('TOTAL', sum(x['count'] for x in meta))

if __name__ == '__main__':
    main()
