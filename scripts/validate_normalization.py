# -*- coding: utf-8 -*-
"""校验 normalization/batches/*.json 的完整性与格式；输出 normalization/validation_report.md。

用法: python -I scripts/validate_normalization.py
退出码: 0 全部通过（允许未完成批次缺失并列出）；1 有格式/覆盖错误。
"""
import os, sys, json, collections, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALLOWED = {'教材', '课件', '笔记与复习', '习题与答案', '试卷', '答案与解析',
           '作业与实验', '代码与项目', '文书与模板', '经验与攻略', '其他'}
BAD_CHARS = set('<>:"/\\|?*')


def safe_name(n):
    return bool(n) and n.strip() == n and not any(c in n for c in BAD_CHARS) and not n.endswith('.') and not n.startswith('.')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    in_dir = os.path.join(ROOT, 'normalization', 'batches_input')
    out_dir = os.path.join(ROOT, 'normalization', 'batches')
    all_ids = {}
    errors = []
    warnings = []
    batch_stats = []
    all_dups = []
    dk_groups = collections.defaultdict(list)

    inputs = {}
    for fn in sorted(os.listdir(in_dir)):
        if fn.endswith('.json'):
            d = json.load(open(os.path.join(in_dir, fn), encoding='utf-8'))
            inputs[d['batch']] = {m['id']: m for m in d['materials']}
    for b, idmap in inputs.items():
        all_ids.update({mid: m for mid, m in idmap.items()})

    for b, idmap in inputs.items():
        p = os.path.join(out_dir, b + '.json')
        if not os.path.exists(p):
            warnings.append(f'{b}: 输出文件不存在（批次可能未完成）')
            continue
        try:
            out = json.load(open(p, encoding='utf-8'))
        except Exception as e:
            errors.append(f'{b}: JSON 解析失败 {e}')
            continue
        om = out.get('materials') or {}
        missing = sorted(set(idmap) - set(om))
        extra = sorted(set(om) - set(idmap))
        if missing:
            errors.append(f'{b}: 缺少 {len(missing)} 个 id，示例 {missing[:5]}')
        if extra:
            errors.append(f'{b}: 多出 {len(extra)} 个 id，示例 {extra[:5]}')
        type_counts = collections.Counter()
        for mid, m in idmap.items():
            ov = om.get(mid)
            if not isinstance(ov, dict):
                errors.append(f'{b}/{mid}: 缺少有效对象')
                continue
            if ov.get('type') not in ALLOWED:
                errors.append(f'{b}/{mid}: 非法 type {ov.get("type")!r}')
            type_counts[ov.get('type')] += 1
            name = ov.get('name') or ''
            if not safe_name(name):
                errors.append(f'{b}/{mid}: 非法文件名 {name!r}')
            ext = m.get('ext') or ''
            if ext and ext != '(none)' and not name.lower().endswith(ext.lower()):
                errors.append(f'{b}/{mid}: 扩展名不一致 {name!r} vs {ext!r}')
            for k in ('volume', 'period', 'subdir'):
                v = ov.get(k) or ''
                if not isinstance(v, str):
                    errors.append(f'{b}/{mid}: {k} 不是字符串')
                elif k == 'subdir':
                    segs = v.split('/') if v else []
                    if (v.startswith('/') or v.endswith('/') or any(s in ('', '.', '..') for s in segs)
                            or any(c in v for c in '<>:"\\|?*')):
                        errors.append(f'{b}/{mid}: subdir 非法路径 {v!r}')
                elif any(c in v for c in BAD_CHARS) or '..' in v.split('/'):
                    errors.append(f'{b}/{mid}: {k} 非法路径 {v!r}')
            dup = (ov.get('duplicate_of') or '').strip()
            if dup:
                if dup == mid or dup not in all_ids:
                    errors.append(f'{b}/{mid}: duplicate_of 无效 {dup!r}')
                else:
                    all_dups.append((mid, dup, b))
            dk = (ov.get('dedupe_key') or '').strip()
            if dk:
                dk_groups[(m['category'], m['course'], dk)].append((mid, m.get('size'), m.get('ext'), name))
        batch_stats.append({'batch': b, 'count': len(om), 'types': dict(type_counts),
                            'missing': len(missing), 'extra': len(extra)})

    multi_dk = {k: v for k, v in dk_groups.items() if len(v) > 1}
    dup_by_hash = {}
    for mid, target, b in all_dups:
        dup_by_hash.setdefault(target, []).append(mid)
        if target in dup_by_hash and mid in dup_by_hash:
            errors.append(f'duplicate_of 环或链: {mid}->{target}')

    # 输出报告
    lines = ['# 精细化整理校验报告', '']
    lines.append(f'- 输入批次：{len(inputs)}；已有输出：{len(batch_stats)}')
    lines.append(f'- 校验错误：{len(errors)}；警告：{len(warnings)}')
    lines.append(f'- duplicate_of 标记：{len(all_dups)}；多条目 dedupe_key 组：{len(multi_dk)}')
    lines.append('')
    lines.append('| 批次 | 条数 | type 分布 | 缺失 | 多出 |')
    lines.append('|---|---:|---|---:|---:|')
    for s in batch_stats:
        tc = '、'.join(f'{k}{v}' for k, v in sorted(s['types'].items(), key=lambda x: -x[1]))
        lines.append(f"| {s['batch']} | {s['count']} | {tc} | {s['missing']} | {s['extra']} |")
    lines.append('')
    if warnings:
        lines.append('## 警告/未完成批次')
        lines.extend('- ' + w for w in warnings)
        lines.append('')
    if errors:
        lines.append('## 错误（前 100 条）')
        lines.extend('- ' + e for e in errors[:100])
        lines.append('')
    lines.append('## duplicate_of 列表（前 80 条）')
    for mid, target, b in all_dups[:80]:
        lines.append(f'- {b}: `{mid}` → `{target}`')
    if len(all_dups) > 80:
        lines.append(f'- … 其余 {len(all_dups)-80} 条')
    lines.append('')
    lines.append('## 同 dedupe_key 多条目组（前 80 组）')
    for (cat, course, dk), items in sorted(multi_dk.items(), key=lambda kv: -len(kv[1]))[:80]:
        lines.append(f'- [{cat}/{course}] `{dk}`：' + ', '.join(f"{n}({sz//1024}KB,{ext})" for _, sz, ext, n in items[:8]) + (' …' if len(items) > 8 else ''))
    if len(multi_dk) > 80:
        lines.append(f'- … 其余 {len(multi_dk)-80} 组')
    lines.append('')
    with open(os.path.join(ROOT, 'normalization', 'validation_report.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    print(f'batches={len(batch_stats)}/{len(inputs)} errors={len(errors)} warnings={len(warnings)} dups={len(all_dups)} multi_dk={len(multi_dk)}')
    if errors:
        for e in errors[:20]:
            print('ERR', e)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
