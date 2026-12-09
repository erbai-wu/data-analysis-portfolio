"""重新生成封面标题字体子集（Google Fonts 中文圆体，OFL 授权）。

封面标题文案改动后运行：
    python tools/subset_headline.py            # 站酷快乐体（当前使用）
    python tools/subset_headline.py huangyou   # 站酷庆科黄油体

流程：从 index.html 抓取封面 h2 文案 -> 定位 Google Fonts woff2 分片 ->
只保留用到的字 -> 输出 assets/fonts/<slug>-sub*.woff2
若输出文件数量变化，需同步 index.html 里 @font-face 的 src 与 unicode-range。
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

FONTS = {
    'noto900': ('Noto+Sans+SC:wght@900', 'noto-sc-900', 'Noto Sans SC 900（超粗方正）'),
    'kuaile': ('ZCOOL+KuaiLe', 'zcool-kuaile', '站酷快乐体'),
    'huangyou': ('ZCOOL+QingKe+HuangYou', 'zcool-huangyou', '站酷庆科黄油体'),
}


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
    return ''.join(''.join(parts).split())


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
    key = (sys.argv[1] if len(sys.argv) > 1 else 'kuaile').lower()
    if key not in FONTS:
        raise SystemExit('可选字体: ' + ', '.join(FONTS))
    family_query, slug, label = FONTS[key]

    text = headline_text()
    print('[%s] 标题字符: %s' % (label, text))

    css = fetch('https://fonts.googleapis.com/css2?family=%s&display=swap' % family_query).decode('utf-8')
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
            slices.append((sm.group(1), chars))

    if not slices:
        raise SystemExit('没有匹配到字体分片')

    os.makedirs(OUT_DIR, exist_ok=True)
    for old in os.listdir(OUT_DIR):
        if old.startswith(slug + '-sub'):
            os.remove(os.path.join(OUT_DIR, old))

    for i, (url, chars) in enumerate(slices):
        tmp = os.path.join(OUT_DIR, '_raw%d.woff2' % i)
        with open(tmp, 'wb') as f:
            f.write(fetch(url))
        out = os.path.join(OUT_DIR, '%s-sub%d.woff2' % (slug, i))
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
