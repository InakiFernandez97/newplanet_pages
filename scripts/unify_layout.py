#!/usr/bin/env python3
"""
unify_layout.py

Creates a backup of the project, extracts a common header and footer
from `index.html` and generates a `dist/` folder where each HTML page
that contained the original header/footer is rebuilt by inserting the
single `partials/header.html` and `partials/footer.html`.

Run from the repository root:
    python scripts/unify_layout.py

This script is conservative: it only inserts partials into pages that
already contained a `banner` (header) or `footer` div (matched by
class names containing those keywords).
"""

import os
import re
import shutil
from datetime import datetime


def find_outer_div(content, class_keyword):
    """Find outer HTML of first <div> whose class attribute contains class_keyword.
    Returns (start_idx, end_idx, outer_html) or (None, None, None) if not found."""
    m = re.search(r'<div[^>]*class=["\']([^"\']*\b' + re.escape(class_keyword) + r'\b[^"\']*)["\'][^>]*>', content, flags=re.IGNORECASE)
    if not m:
        return None, None, None
    start = m.start()
    # Now scan forward to find matching closing </div> taking nested divs into account
    idx = m.end()
    depth = 1
    tag_re = re.compile(r'<div[^>]*>|</div>', flags=re.IGNORECASE)
    while True:
        t = tag_re.search(content, idx)
        if not t:
            # malformed HTML
            return start, len(content), content[start:]
        tag = t.group(0)
        if tag.lower().startswith('<div'):
            depth += 1
        else:
            depth -= 1
        idx = t.end()
        if depth == 0:
            end = idx
            return start, end, content[start:end]


def ensure_dir(path):
    if not os.path.exists(path):
        os.makedirs(path, exist_ok=True)


def main():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    print('Project root:', root)

    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    backup_dir = os.path.join(root, f'backup_restructure_{timestamp}')
    print('Creating backup at', backup_dir)
    shutil.copytree(root, backup_dir, dirs_exist_ok=False, ignore=shutil.ignore_patterns('backup_restructure_*', 'dist', '__pycache__'))

    index_path = os.path.join(root, 'index.html')
    if not os.path.exists(index_path):
        print('No index.html found at', index_path)
        return

    with open(index_path, 'r', encoding='utf-8') as f:
        index_html = f.read()

    # Extract header (banner) and footer (any div whose class contains 'footer')
    h_start, h_end, header_html = find_outer_div(index_html, 'banner')
    f_start, f_end, footer_html = find_outer_div(index_html, 'footer')

    partials_dir = os.path.join(root, 'partials')
    ensure_dir(partials_dir)

    if header_html:
        with open(os.path.join(partials_dir, 'header.html'), 'w', encoding='utf-8') as fh:
            fh.write(header_html)
        print('Wrote partials/header.html')
    else:
        print('Header (banner) not found in index.html; header partial not created')

    if footer_html:
        with open(os.path.join(partials_dir, 'footer.html'), 'w', encoding='utf-8') as fh:
            fh.write(footer_html)
        print('Wrote partials/footer.html')
    else:
        print('Footer not found in index.html; footer partial not created')

    # Create dist folder
    dist_dir = os.path.join(root, 'dist')
    if os.path.exists(dist_dir):
        print('Removing existing dist/ folder')
        shutil.rmtree(dist_dir)
    ensure_dir(dist_dir)

    # Walk project and process HTML files
    html_files = []
    for dirpath, dirnames, filenames in os.walk(root):
        # Skip backup, dist, .git and partials
        if any(x in dirpath for x in ('backup_restructure_', 'backup_flatten_', 'backup_', os.path.join(root, 'dist'), os.path.join(root, 'partials'))):
            continue
        for fn in filenames:
            if fn.lower().endswith('.html'):
                full = os.path.join(dirpath, fn)
                # skip files inside dist or partials or backup
                if '\\dist\\' in full or '\\partials\\' in full or '\\backup_restructure_' in full:
                    continue
                html_files.append(full)

    print('Found', len(html_files), 'html files to process')

    for src in html_files:
        rel = os.path.relpath(src, root)
        dst = os.path.join(dist_dir, rel)
        ensure_dir(os.path.dirname(dst))
        with open(src, 'r', encoding='utf-8') as f:
            content = f.read()

        # Decide whether this page had header/footer by searching for the same div patterns
        had_header = re.search(r'<div[^>]*class=["\'][^"\']*banner[^"\']*["\']', content, flags=re.IGNORECASE) is not None
        had_footer = re.search(r'<div[^>]*class=["\'][^"\']*footer[^"\']*["\']', content, flags=re.IGNORECASE) is not None

        # Remove existing header/footer outer HTML if present (using extracted header/footer from index as anchor)
        if header_html and had_header:
            # try to find and remove the first banner div
            s, e, _ = find_outer_div(content, 'banner')
            if s is not None:
                content = content[:s] + content[e:]
        if footer_html and had_footer:
            s, e, _ = find_outer_div(content, 'footer')
            if s is not None:
                content = content[:s] + content[e:]

        # Insert partials into content: after opening <body...>
        body_open = re.search(r'<body[^>]*>', content, flags=re.IGNORECASE)
        if body_open and header_html and had_header:
            insert_pos = body_open.end()
            content = content[:insert_pos] + '\n' + header_html + '\n' + content[insert_pos:]

        if footer_html and had_footer:
            # insert before </body>
            body_close = re.search(r'</body>', content, flags=re.IGNORECASE)
            if body_close:
                pos = body_close.start()
                content = content[:pos] + '\n' + footer_html + '\n' + content[pos:]
            else:
                content = content + '\n' + footer_html

        with open(dst, 'w', encoding='utf-8') as f:
            f.write(content)
        print('Wrote', dst)

    # Copy static asset folders so dist is runnable: css, js, images, webcard, g
    static_dirs = ['css', 'js', 'images', 'webcard', 'g']
    for d in static_dirs:
        srcd = os.path.join(root, d)
        if os.path.exists(srcd):
            dstd = os.path.join(dist_dir, d)
            print('Copying', srcd, '->', dstd)
            shutil.copytree(srcd, dstd, dirs_exist_ok=True)

    print('\nDone. dist/ generated. Backup saved to', backup_dir)


if __name__ == '__main__':
    main()
