#!/usr/bin/env python3
"""App Builder's app icon and the site's favicon, made from the canonical Imagery logo (author, 2026-11-28: "AppBuilder
needs a favicon or an app ICON of the ib logo").

    python3 tools/make_app_icon.py

The "ib" mark of src/AppBuilder/imagery_logo.png (the canonical file, never edited; the words under the mark are left out:
they cannot be read at Dock size) on a white rounded square with a soft shadow, in Apple's proportions (a 1024-point
canvas, an 824-point body). Writes:
    src/AppBuilder/AppIcon.icns        the Studio's icon (data.fbproj: resources "AppIcon.icns";
                                       Studio for FB.main: #plist CFBundleIconFile @"AppIcon")
    src/Templates/App/AppIcon.icns     the same, the generated apps' icon until the developer puts in their own
    docs/design/App Icon.png           the same at 1024 points, to look at
    docs/design/App Icon 64.png        the site's favicon (tools/make_site.py copies it)
Needs Pillow (a tool that runs here; nothing of it goes into the app).
"""
import os
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
LOGO = os.path.join(ROOT, 'src', 'AppBuilder', 'imagery_logo.png')
MARK_BOTTOM = 346              # the mark ends at row 335 of the logo, the words start at 358
SIZE, BODY, RADIUS = 1024, 824, 185


def mark():
    logo = Image.open(LOGO).convert('RGBA')
    m = logo.crop((0, 0, logo.width, MARK_BOTTOM))
    return m.crop(m.getbbox())


def icon():
    off = (SIZE - BODY) // 2
    canvas = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    shadow = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((off, off + 12, off + BODY, off + BODY + 12), RADIUS, fill=(0, 0, 0, 70))
    canvas = Image.alpha_composite(canvas, shadow.filter(ImageFilter.GaussianBlur(14)))
    body = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    ImageDraw.Draw(body).rounded_rectangle((off, off, off + BODY, off + BODY), RADIUS, fill=(255, 255, 255, 255),
                                           outline=(0, 0, 0, 26), width=2)
    canvas = Image.alpha_composite(canvas, body)
    m = mark()
    height = int(BODY * 0.58)                              # the mark: 58% of the body, centred, a touch high
    width = int(m.width * height / m.height)
    canvas.alpha_composite(m.resize((width, height), Image.LANCZOS), ((SIZE - width) // 2, (SIZE - height) // 2 - 6))
    return canvas


def main():
    picture = icon()
    for folder in (('src', 'AppBuilder'), ('src', 'Templates', 'App')):
        picture.save(os.path.join(ROOT, *folder, 'AppIcon.icns'),
                     sizes=[(16, 16), (32, 32), (64, 64), (128, 128), (256, 256), (512, 512), (1024, 1024)])
    picture.save(os.path.join(ROOT, 'docs', 'design', 'App Icon.png'))
    picture.resize((64, 64), Image.LANCZOS).save(os.path.join(ROOT, 'docs', 'design', 'App Icon 64.png'))
    print('wrote both AppIcon.icns, docs/design/App Icon.png, docs/design/App Icon 64.png')


if __name__ == '__main__':
    main()
