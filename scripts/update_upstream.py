# -*- coding: utf-8 -*-
"""按「本地记录的上次提交哈希 + GitHub 增量对比」更新 raw/ 快照（不依赖 git clone / .git）。

本地状态: upstream_state.json
    {"repos": {"<id>": {"owner": "...", "repo": "...", "branch": "...", "commit": "<上次获取的 SHA>", "fetched_at": "..."}}}

流程:
    1. 用 `git ls-remote --heads <url> <branch>` 取远端最新 SHA（不消耗 GitHub API 配额，也不需要本地 .git）；
    2. 与状态里的上次 SHA 比较；相同则跳过；
    3. 不同则调用 GitHub Compare API: GET /repos/{owner}/{repo}/compare/{old}...{new}，
       取变更文件列表（added/modified/removed/renamed/copied）；
    4. 只下载新增/修改的文件到 raw/<dir>/<path>，删除 removed/旧路径；
       LFS 文件（raw.githubusercontent 返回指针）自动改用 media.githubusercontent.com 下载并校验 sha256；
    5. 更新 upstream_state.json 的提交哈希，并默认依次重建:
         inventory.py → build_catalog.py → build_repos.py --clean
       （可用 --no-rebuild 跳过）。

用法:
    python -I scripts/update_upstream.py --check        # 只看各仓是否有更新（不改任何文件）
    python -I scripts/update_upstream.py --dry-run      # 只列出增量变更，不下载、不改状态
    python -I scripts/update_upstream.py                # 拉取增量并重建 catalog/repos
    python -I scripts/update_upstream.py --only cs,ai   # 只更新部分仓
    python -I scripts/update_upstream.py --no-rebuild   # 只更新 raw 与 state

环境变量:
    GITHUB_TOKEN（可选）: 提高 GitHub API 限额（未认证 60 次/小时/IP，仅 compare 调用消耗）
退出码: 0 成功；1 更新失败；2 参数/状态错误。

注意:
    - GitHub Compare API 的 files 最多返回 300 个文件；超过会报错并要求人工全量重取该仓，
      避免只应用一半变更。
    - 若上游发生 force-push/历史重写，Compare 仍会返回 old→new 的文件差异，可继续应用；
      但若 compare 返回 404（旧提交已不存在），需要人工重新全量拉取该仓。
"""
import argparse
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE_PATH = os.path.join(ROOT, 'upstream_state.json')
SOURCES_PATH = os.path.join(ROOT, 'sources.json')
RAW_DIR = os.path.join(ROOT, 'raw')
UA = 'AhuPlus-materials-updater/1.0'


def load_json(p, default=None):
    if not os.path.exists(p):
        return default
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def save_state(state):
    tmp = STATE_PATH + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
    os.replace(tmp, STATE_PATH)


def remote_head(url, branch):
    cmd = ['git', 'ls-remote', '--heads', url, branch]
    p = subprocess.run(cmd, text=True, encoding='utf-8', errors='replace',
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    if p.returncode != 0:
        raise RuntimeError(f'git ls-remote 失败: {p.stderr.strip() or p.stdout.strip()}')
    line = p.stdout.strip().splitlines()[0] if p.stdout.strip() else ''
    if not line:
        raise RuntimeError(f'远端找不到分支 {branch}: {url}')
    return line.split()[0]


def api_get(path, token=''):
    url = 'https://api.github.com' + path
    headers = {
        'Accept': 'application/vnd.github+json',
        'X-GitHub-Api-Version': '2022-11-28',
        'User-Agent': UA,
    }
    if token:
        headers['Authorization'] = f'Bearer {token}'
    last_err = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            body = ''
            try:
                body = e.read().decode('utf-8', 'replace')[:400]
            except Exception:
                pass
            if e.code in (429, 500, 502, 503, 504) and attempt < 2:
                last_err = RuntimeError(f'HTTP {e.code} {url}: {body}')
                time.sleep(2 * (attempt + 1))
                continue
            hint = ''
            if e.code in (403, 429) and not token:
                hint = '（可能是 GitHub API 限额；可设置环境变量 GITHUB_TOKEN）'
            raise RuntimeError(f'GitHub API HTTP {e.code} {url}: {body} {hint}') from None
        except Exception as e:
            last_err = e
            if attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            raise
    raise last_err


def download_url(url, dst_tmp, token=''):
    headers = {'User-Agent': UA}
    if token and 'api.github.com' in url:
        headers['Authorization'] = f'Bearer {token}'
    last_err = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=120) as r, open(dst_tmp, 'wb') as out:
                shutil.copyfileobj(r, out, 1024 * 1024)
            return
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < 2:
                last_err = e
                time.sleep(2 * (attempt + 1))
                continue
            raise RuntimeError(f'下载失败 HTTP {e.code}: {url}') from None
        except Exception as e:
            last_err = e
            if attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            raise
    raise RuntimeError(f'下载失败: {url}: {last_err}')


def sha256_of_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        while True:
            b = f.read(1024 * 1024)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def safe_relpath(path):
    path = path.replace('\\', '/')
    if path.startswith('/') or any(part in ('..', '') for part in path.split('/')):
        raise RuntimeError(f'非法路径: {path!r}')
    return path


def fetch_source_file(owner, repo, commit, path, dst_path, token=''):
    """下载单个文件；自动识别 LFS 指针并改走 media.githubusercontent.com。"""
    quoted = urllib.parse.quote(path, safe='/')
    raw_url = f'https://raw.githubusercontent.com/{owner}/{repo}/{commit}/{quoted}'
    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    tmp = dst_path + '.download.tmp'
    try:
        download_url(raw_url, tmp, token)
        head = b''
        if os.path.getsize(tmp) < 512:
            with open(tmp, 'rb') as f:
                head = f.read(256)
        if head.startswith(b'version https://git-lfs.github.com/spec/v1'):
            # 解析 LFS 指针中的 oid/size 用于校验
            txt = head.decode('utf-8', 'replace')
            expected_sha = None
            expected_size = None
            for line in txt.splitlines():
                if line.startswith('oid sha256:'):
                    expected_sha = line.split(':', 1)[1].strip()
                elif line.startswith('size '):
                    try:
                        expected_size = int(line.split(' ', 1)[1].strip())
                    except ValueError:
                        pass
            media_url = (f'https://media.githubusercontent.com/media/'
                         f'{owner}/{repo}/{commit}/{quoted}')
            download_url(media_url, tmp, token)
            actual_sha = sha256_of_file(tmp)
            actual_size = os.path.getsize(tmp)
            if expected_size is not None and actual_size != expected_size:
                raise RuntimeError(f'LFS 大小不符 {path}: {actual_size} != {expected_size}')
            if expected_sha and actual_sha != expected_sha:
                raise RuntimeError(f'LFS sha256 不符 {path}: {actual_sha} != {expected_sha}')
            print(f'    [LFS] {path} ({actual_size} B)')
        os.replace(tmp, dst_path)
    except Exception:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except OSError:
            pass
        raise


def apply_compare(repo_meta, old_sha, new_sha, token, dry_run=False):
    """调用 Compare API 并落地文件增量；返回变更文件数量。"""
    owner, repo = repo_meta['owner'], repo_meta['repo']
    cmp = api_get(f'/repos/{owner}/{repo}/compare/{old_sha}...{new_sha}', token)
    files = cmp.get('files') or []
    if len(files) >= 300:
        raise RuntimeError('Compare API 返回 300 个文件（可能被截断），请人工全量重取该仓')
    if cmp.get('status') == 'diverged':
        print(f'  [注意] 上游历史已分叉/force-push（status=diverged），仍按 old→new 文件差异应用')
    raw_repo = os.path.join(RAW_DIR, repo_meta['dir'])
    os.makedirs(raw_repo, exist_ok=True)
    n_add = n_del = n_mod = 0
    for f in files:
        path = safe_relpath(f.get('filename', ''))
        status = f.get('status', 'modified')
        prev = f.get('previous_filename')
        dst = os.path.join(raw_repo, path.replace('/', os.sep))
        if dry_run:
            if status == 'removed':
                n_del += 1
                print(f'    [删除] {path}')
            elif status in ('renamed', 'copied') and prev:
                n_add += 1
                print(f'    [{"重命名" if status == "renamed" else "复制"}] {prev} -> {path}')
            else:
                n_mod += 1
                print(f'    [{"新增" if status == "added" else "修改"}] {path}')
            continue
        if status == 'removed':
            if os.path.exists(dst):
                os.remove(dst)
            n_del += 1
        else:
            if status == 'renamed' and prev:
                prev_safe = safe_relpath(prev)
                prev_dst = os.path.join(raw_repo, prev_safe.replace('/', os.sep))
                if os.path.exists(prev_dst):
                    os.remove(prev_dst)
            fetch_source_file(owner, repo, new_sha, path, dst, token)
            if status == 'added':
                n_add += 1
            else:
                n_mod += 1
        print(f'  [{status}] {path}')
    print(f'  差异文件 {len(files)} 个（新增 {n_add} / 修改+其他 {n_mod} / 删除 {n_del}）')
    commit_date = None
    commits = cmp.get('commits') or []
    if commits:
        c = commits[-1].get('commit') or {}
        commit_date = ((c.get('committer') or {}).get('date') or (c.get('author') or {}).get('date'))
    return len(files), commit_date


def run_rebuild():
    scripts = [
        ('inventory.py', [sys.executable, '-I', os.path.join(ROOT, 'scripts', 'inventory.py'),
                          'raw', os.path.join(ROOT, 'reports', 'inventory.json')]),
        ('build_catalog.py', [sys.executable, '-I', os.path.join(ROOT, 'scripts', 'build_catalog.py')]),
        ('build_repos.py', [sys.executable, '-I', os.path.join(ROOT, 'scripts', 'build_repos.py'), '--clean']),
    ]
    for name, cmd in scripts:
        print(f'==> 运行 {name} ...')
        p = subprocess.run(cmd, cwd=ROOT)
        if p.returncode != 0:
            raise RuntimeError(f'{name} 失败，退出码 {p.returncode}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default='', help='只处理指定 id，逗号分隔，例如 cs,ai')
    ap.add_argument('--check', action='store_true', help='只检查远端是否有更新')
    ap.add_argument('--dry-run', action='store_true', help='列出增量差异，不下载、不改状态')
    ap.add_argument('--no-rebuild', action='store_true', help='更新 raw 与 state 后不自动重建 catalog/repos')
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')

    sources_doc = load_json(SOURCES_PATH)
    state = load_json(STATE_PATH)
    if not sources_doc or not state:
        print('缺少 sources.json 或 upstream_state.json', file=sys.stderr)
        return 2
    token = os.environ.get('GITHUB_TOKEN', '').strip()
    only = {x.strip() for x in args.only.split(',') if x.strip()}
    repos_state = state.get('repos') or {}

    changed = []
    errors = []
    for src in sources_doc['repositories']:
        rid = src['id']
        if only and rid not in only:
            continue
        st = repos_state.get(rid)
        if not st or not st.get('commit'):
            errors.append(f'{rid}: upstream_state.json 缺少上次提交哈希')
            continue
        old = st['commit']
        try:
            new = remote_head(src['url'], src['branch'])
        except Exception as e:
            errors.append(f'{rid}: {e}')
            continue
        if new == old:
            print(f'{rid}: 已最新 ({old[:12]})')
            continue
        print(f'{rid}: {src["owner"]}/{src["repo"]} {old[:12]} -> {new[:12]}')
        changed.append((src, old, new))
        if args.check:
            continue
        try:
            _, new_commit_date = apply_compare(src, old, new, token, dry_run=args.dry_run)
            if not args.dry_run:
                st['commit'] = new
                st['fetched_at'] = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
                if new_commit_date:
                    st['commit_date'] = new_commit_date
        except Exception as e:
            errors.append(f'{rid}: {e}')
            print(f'  [FAIL] {rid}: {e}', file=sys.stderr)

    if args.check:
        print(f'\n检查完成：{len(changed)} 个仓有更新，{len(errors)} 个失败')
        if errors:
            for e in errors:
                print('  -', e, file=sys.stderr)
            return 1
        return 0
    if args.dry_run:
        print(f'\nDry-run 完成：{len(changed)} 个仓有更新（未下载、未改状态）')
        return 1 if errors else 0
    if errors:
        print('\n存在失败，未保存状态：', file=sys.stderr)
        for e in errors:
            print('  -', e, file=sys.stderr)
        return 1
    if not changed:
        print('全部上游仓已是最新，无需更新。')
        return 0

    save_state(state)
    if args.no_rebuild:
        print('已更新 raw 与 upstream_state.json；按要求跳过重建（可手动运行 inventory/build_catalog/build_repos）。')
        return 0
    try:
        run_rebuild()
    except Exception as e:
        print(f'重建失败: {e}', file=sys.stderr)
        print('注意：upstream_state.json 已写入新提交哈希；如重建未完成，可修好原因后手动运行:')
        print('  python -I scripts/inventory.py raw reports/inventory.json')
        print('  python -I scripts/build_catalog.py')
        print('  python -I scripts/build_repos.py --clean')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
