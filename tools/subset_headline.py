"""重新生成封面标题字体子集（ZCOOL QingKe HuangYou / 站酷庆科黄油体，OFL）。

封面标题文案改动后运行：
    python tools/subset_headline.py

流程：从 index.html 抓取封面 h2 文案 -> 定位 Google Fonts woff2 分片 ->
只保留用到的字 -> 输出 assets/fonts/zcool-huangyou-sub*.woff2
若输出文件数量变化，需同步 index.html 里的 @font-face unicode-range。
"""

import io
import os
import re
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'index.html')
OUT_DIR = os.path.join(ROOT, 'assets', 'fonts')
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/120.0 Safari/537.36')
FAMILY = 'ZCOOL+QingKe+HuangYou'


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def headline_text():
    html = io.open(INDEX, encoding='utf-8').read()
    m = re.search(r"cover\.querySelector\('h2'\)\.replaceChildren\(([^;]+)\);", html)
    if not m:
        raise SystemExit('未找到封面标题脚本，请确认 index.html 结构未变')
    parts = re.findall(r"'([^']*)'", m.group(1))
    # 只保留含汉字的文案串，跳过 el() 的标签名/类名
    parts = [p for p in parts if any('\u4e00' <= ch <= '\u9fff' for ch in p)]
    text = ''.join(parts)
    return ''.join(ch for ch in text if ch.strip())


def parse_ranges(spec):
    out = []
    for part in spec.split(','):
        part = part.strip()
        if not part.startswith('U+'):
            continue
        if '-' in part:
            a, z = part[2:].split('-')
            out.append((int(a, 16), int(z, 16)))
        else:
            v = int(part[2:], 16)
            out.append((v, v))
    return out


def main():
    text = headline_text()
    print('标题字符:', text)

    css = fetch('https://fonts.googleapis.com/css2?family=%s&display=swap' % FAMILY).decode('utf-8')
    blocks = re.findall(r'@font-face\s*\{([^}]*)\}', css)

    slices = []
    for b in blocks:
        um = re.search(r'unicode-range:\s*([^;]+);', b)
        sm = re.search(r'url\((https://[^)]+\.woff2)\)', b)
        if not (um and sm):
            continue
        ranges = parse_ranges(um.group(1))
        chars = [c for c in text if any(a <= ord(c) <= z for a, z in ranges)]
        if chars:
            slices.append((sm.group(1), chars, ranges))

    if not slices:
        raise SystemExit('没有匹配到字体分片')

    os.makedirs(OUT_DIR, exist_ok=True)
    for old in os.listdir(OUT_DIR):
        if old.startswith('zcool-huangyou-sub'):
            os.remove(os.path.join(OUT_DIR, old))

    for i, (url, chars, ranges) in enumerate(slices):
        tmp = os.path.join(OUT_DIR, '_raw%d.woff2' % i)
        with open(tmp, 'wb') as f:
            f.write(fetch(url))
        out = os.path.join(OUT_DIR, 'zcool-huangyou-sub%d.woff2' % i)
        subprocess.run([
            sys.executable, '-m', 'fontTools.subset', tmp,
            '--text=' + ''.join(chars), '--flavor=woff2',
            '--output-file=' + out, '--layout-features=*',
            '--no-hinting', '--desubroutinize', '--drop-tables+=DSIG',
        ], check=True)
        os.remove(tmp)
        cps = ','.join('U+%04X' % ord(c) for c in chars)
        print('sub%d <- %s  %d bytes  unicode-range: %s' % (i, ''.join(chars), os.path.getsize(out), cps))

    print('\n把上面的 unicode-range 同步到 index.html 的 @font-face（如字符有变化）。')


if __name__ == '__main__':
    main()
