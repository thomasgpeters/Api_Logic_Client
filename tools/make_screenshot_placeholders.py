#!/usr/bin/env python3
"""make_screenshot_placeholders.py - a grey placeholder for every screenshot a guide shows that is not taken yet.

    python3 tools/make_screenshot_placeholders.py [guide.md ...]     (default: the web app's guide and UAT guide)
    python3 tools/make_screenshot_placeholders.py --check            (exit 1 when a picture is missing)

Finds the pictures a guide refers to - Markdown images ![caption](images/...png) and the UAT guide's
"Screen: images/...png | caption" lines - relative to the guide's folder. A missing one is written as a placeholder
(1600 x 1000, its name and caption on it, "SCREENSHOT TO COME"). A real screenshot is saved over it with the same
name; this tool never touches a file that is there, so it is safe to run again. Needs Pillow.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUIDES = [os.path.join(ROOT, 'docs', 'WEB_APP_GUIDE.md'), os.path.join(ROOT, 'docs', 'WEB_APP_UAT.md')]
IMAGE = re.compile(r'!\[([^\]]*)\]\((images/[^)\s]+\.png)\)')
SCREEN = re.compile(r'^Screen:\s*(images/\S+\.png)\s*(?:\|\s*(.*))?$')


def pictures(guide):
    """[(path, caption)] the guide shows, in order, each once."""
    seen, found = set(), []
    folder = os.path.dirname(guide)
    for line in open(guide, encoding='utf-8'):
        line = line.rstrip('\n')
        hits = [(m.group(2), m.group(1)) for m in IMAGE.finditer(line)]
        m = SCREEN.match(line)
        if m:
            hits.append((m.group(1), m.group(2) or ''))
        for rel, caption in hits:
            path = os.path.normpath(os.path.join(folder, rel))
            if path not in seen:
                seen.add(path)
                found.append((path, caption))
    return found


def placeholder(path, caption):
    from PIL import Image, ImageDraw, ImageFont

    def font(size, bold=False):
        for name in (('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'), ('Arial Bold.ttf' if bold else 'Arial.ttf')):
            for folder in ('/usr/share/fonts/truetype/dejavu', '/Library/Fonts', '/System/Library/Fonts/Supplemental'):
                try:
                    return ImageFont.truetype(os.path.join(folder, name), size)
                except OSError:
                    pass
        return ImageFont.load_default()

    w, h = 1600, 1000
    img = Image.new('RGB', (w, h), (236, 239, 244))
    d = ImageDraw.Draw(img)
    for x in range(40, w - 40, 36):
        d.line([(x, 40), (x + 18, 40)], fill=(150, 158, 170), width=4)
        d.line([(x, h - 40), (x + 18, h - 40)], fill=(150, 158, 170), width=4)
    for y in range(40, h - 40, 36):
        d.line([(40, y), (40, y + 18)], fill=(150, 158, 170), width=4)
        d.line([(w - 40, y), (w - 40, y + 18)], fill=(150, 158, 170), width=4)

    def centred(text, y, f, colour):
        box = d.textbbox((0, 0), text, font=f)
        d.text(((w - (box[2] - box[0])) / 2, y), text, font=f, fill=colour)

    centred('SCREENSHOT TO COME', 330, font(64, True), (17, 40, 84))
    words, lines, line = (caption or '').split(), [], ''
    for word in words:
        if len(line) + len(word) > 52:
            lines.append(line)
            line = word
        else:
            line = (line + ' ' + word).strip()
    if line:
        lines.append(line)
    for i, text in enumerate(lines[:3]):
        centred(text, 450 + i * 56, font(40), (60, 66, 78))
    centred('Save the screenshot over this file: ' + os.path.basename(path), 680, font(30), (10, 100, 200))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, optimize=True)


def main(args):
    check = '--check' in args
    guides = [a for a in args if not a.startswith('--')] or GUIDES
    missing = written = 0
    for guide in guides:
        for path, caption in pictures(guide):
            if os.path.exists(path):
                continue
            missing += 1
            if check:
                print('missing:', os.path.relpath(path, ROOT))
            else:
                placeholder(path, caption)
                written += 1
                print('placeholder:', os.path.relpath(path, ROOT))
    if check:
        print(f'make_screenshot_placeholders: {missing} missing')
        return 1 if missing else 0
    print(f'make_screenshot_placeholders: {written} written')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
