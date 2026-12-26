"""Render docs/steam-cards.html to docs/art/steam/*.jpg with headless Chrome. Needs: pip install pillow

usage: python steam_cards.py PATH_TO_CHROME
"""
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

DOCS = Path(__file__).resolve().parent.parent / 'docs'
CARDS = ('growth', 'spells', 'regiments', 'heroes', 'skills', 'techs')


def main():
    out = DOCS / 'art' / 'steam'
    out.mkdir(exist_ok=True)

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        def shoot(job):
            i, card = job
            png = Path(tmp) / f'{card}.png'
            subprocess.run([sys.argv[1], '--headless=new', '--disable-gpu', '--hide-scrollbars',
                            f'--user-data-dir={tmp}/profile_{card}', '--window-size=1920,1080',
                            '--virtual-time-budget=6000', f'--screenshot={png}',
                            (DOCS / 'steam-cards.html').as_uri() + '#' + card],
                           check=True, capture_output=True, timeout=60)
            Image.open(png).convert('RGB').save(out / f'{i}-{card}.jpg', quality=90)

        with ThreadPoolExecutor(3) as ex:
            list(ex.map(shoot, enumerate(CARDS, 1)))
    for f in sorted(out.glob('*.jpg')):
        print(f.name, f.stat().st_size)


if __name__ == '__main__':
    main()
