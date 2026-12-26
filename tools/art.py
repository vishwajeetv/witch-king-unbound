"""Paint the page art with Google's Nano Banana Pro (Gemini 3 Pro Image).

    set GEMINI_API_KEY=...            # never stored in the repo
    python tools/art.py               # paints whatever is missing, about 0.13 USD an image
    python tools/art.py cover         # only the named ones

Originals are cached in .art_cache/ (git-ignored); delete one to repaint it. Needs: pip install pillow
The cover is painted first and sets the light and palette for everything else.
"""
import base64
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parent.parent
CACHE = REPO / '.art_cache'
OUT = REPO / 'docs' / 'art'
MODEL = 'gemini-3-pro-image-preview'

STYLE = """ Grim dark-fantasy key art for a strategy game, painted like the splash art of a major studio: painterly,
sharp silhouettes, deep blacks, cinematic depth. World of the Dark Elves of Naggaroth: cruel barbed black steel, tall
needle-thin towers, frozen wastes. Palette: violet-black shadows, royal purple cloth, cold moon-silver edges, and one
accent of crimson-magenta sorcerous fire. Cold moonlight falls from the upper right. No gore, no nudity, everyone fully
armoured or robed. No text, letters, runes, numbers, logos, watermark, border or frame anywhere."""

ART = {
    'cover': ('16:9', '2K', """Malekith, the Witch King of Naggaroth: a towering Dark Elf king sealed in ancient black
plate armour that has fused to his body, a tall crown-like horned iron helm with a narrow face opening in deep shadow and
two burning eyes, a long ragged royal purple cloak, a long jagged black sword held low in one hand, crimson-magenta
sorcery coiling around his other raised gauntlet. Behind him rears his huge black dragon, wings spread, half lost in
snow and storm. Far below and behind, the needle towers of a black fortress city and a host with spears and banners.
Low camera looking up at him. Malekith and the dragon stand in the right half. The left 45 percent stays dark, calm and
nearly empty: storm cloud, falling snow, distant towers only, because a title goes there.""" + STYLE),
    'sorcery': ('16:9', '2K', """A gigantic sphere of violet-black death magic edged in crimson-magenta fire grinds
across a snowy battlefield while a burning comet falls from the storm above, tiny armoured ranks scattering before it.
Seen from behind and above the small dark silhouette of the horned Witch King on a cliff at the lower right, one arm
raised, commanding it.""" + STYLE),
    'regiments': ('16:9', '2K', """Elite Dark Elf regiments drawn up shoulder to shoulder in the snow, eye level: at the
centre heavily armoured Black Guard with tall halberds and closed barbed helms, to the left executioners with huge
two-handed draich blades and skull-like masks, to the right knights on scaled cold-blooded reptile mounts, a multi-headed
hydra looming in mist behind. Purple banners without any emblem.""" + STYLE),
    'court': ('4:5', '2K', """Three heroes standing at the foot of a black iron throne, on which the horned Witch King is
only a dark silhouette with burning eyes: a sorceress in heavy high-collared purple robes with a crooked staff, a hooded
assassin in dark leather armour with two long blades, and a scarred master in sea-dragon scale cloak and full plate.
Loyal, dangerous, looking at the viewer.""" + STYLE),
    'citadel': ('21:9', '2K', """Wide view of Naggarond, the Tower of Cold: an immense black fortress city of
needle-thin barbed towers on a frozen mountainside at night, hundreds of tiny crimson-magenta lit windows, high walls,
smoke from forges, a black river of marching soldiers entering the gate.""" + STYLE),
    'emblem': ('1:1', '1K', """Emblem for a dark-fantasy game mod: the front view of an empty, ancient, horned iron crown-helm of a
Dark Elf king, tall barbed crest, narrow face opening filled with darkness and two burning crimson-magenta eyes. Black
steel with cold silver edges, perfectly symmetrical, monumental, filling the image height, readable at 64 pixels, on a
plain flat very dark violet-black background, nothing else in the picture.""" + STYLE),
}

# Spell paintings, four to a sheet (cheaper than one image each), cut into docs/art/spells/*.jpg
SHEET = """ Exactly four separate paintings of the same size arranged in a strict 2 by 2 grid that fills the image, divided by
one thin straight black line across the middle and one down the middle. Each shows one battlefield spell striking tiny
silhouetted soldiers in the snow, one bold readable shape per painting, no caster visible. Top left: %s. Top right: %s.
Bottom left: %s. Bottom right: %s."""
SPELLS = {
    'spells-a': (('doombolt', 'a single huge bolt of black and magenta energy slamming straight down into the ranks, shockwave around it'),
                 ('bladewind', 'a tornado made of hundreds of whirling dark steel blades'),
                 ('power-of-darkness', 'ribbons of violet-black energy streaming up into a glowing orb of darkness above the soldiers'),
                 ('chillwind', 'a narrow pale-blue freezing gale racing along the ground, turning soldiers to ice')),
    'spells-b': (('word-of-pain', 'soldiers clutching their helmets inside a cage of thin magenta lightning'),
                 ('soul-stealer', 'pale ghostly souls torn out of armoured warriors and streaming together to one side'),
                 ('comet', 'a gigantic burning comet with a long tail about to hit the middle of an army'),
                 ('purple-sun', 'an immense rolling sphere of purple death magic with a black core, crushing ranks')),
    'spells-c': (('piercing-bolts', 'dozens of thin fiery bolts raining down at a steep angle and bursting'),
                 ('burning-wrath', 'a fan of heavy fireballs of dark red flame flying low into the enemy, explosions behind'),
                 ('soul-quench', 'a lance of white and violet spirit light blasting through one huge monster'),
                 ('curse-of-hashut', 'a towering armoured lord bound by burning red-hot chains, smoke pouring off')),
}
SINGLE = {'final-transmutation': """One battlefield spell: a towering armoured lord, frozen mid-stride, half of the body already
turned to solid gold, golden cracks spreading, tiny silhouetted soldiers recoiling in the snow."""}
for _n, _four in SPELLS.items():
    ART[_n] = ('4:3', '2K', SHEET % tuple(d for _, d in _four) + STYLE)
for _n, _text in SINGLE.items():
    ART[_n] = ('4:3', '1K', _text + STYLE)


def cut_spells(name, img):
    """trim a little off every edge so no divider line is left"""
    (OUT / 'spells').mkdir(exist_ok=True)
    w, h = img.width // 2, img.height // 2
    m = round(w * .03)
    boxes = [(x * w + m, y * h + m, (x + 1) * w - m, (y + 1) * h - m) for y in (0, 1) for x in (0, 1)]
    for (key, _), box in zip(SPELLS[name], boxes):
        img.crop(box).resize((640, 480), Image.LANCZOS).save(OUT / 'spells' / f'{key}.jpg', quality=84)


def paint(name, ref=None):
    ratio, size, text = ART[name]
    path = CACHE / f'{name}.png'
    if path.exists():
        return path
    key = os.environ.get('GEMINI_API_KEY')
    if not key:
        raise SystemExit('set GEMINI_API_KEY first')
    parts = [{'text': text}]
    if ref:
        parts[0]['text'] += (' Match the light, palette, brushwork and, where he appears, the Witch King\'s design of the'
                             ' attached painting, not its composition.')
        parts.append({'inline_data': {'mime_type': 'image/png', 'data': base64.b64encode(ref.read_bytes()).decode()}})
    body = json.dumps({'contents': [{'role': 'user', 'parts': parts}],
                       'generationConfig': {'responseModalities': ['IMAGE'],
                                            'imageConfig': {'aspectRatio': ratio, 'imageSize': size}}}).encode()
    url = f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent'
    for attempt in range(3):
        req = urllib.request.Request(url, body, {'Content-Type': 'application/json', 'x-goog-api-key': key})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                data = json.loads(r.read())
            break
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 503) or attempt == 2:
                raise SystemExit(f'{name}: {e.code} {e.read().decode(errors="replace")[:300]}')
            time.sleep(10 * (attempt + 1))
    for cand in data.get('candidates', []):
        for part in cand.get('content', {}).get('parts', []):
            if 'inlineData' in part:
                Image.open(io.BytesIO(base64.b64decode(part['inlineData']['data']))).convert('RGB').save(path)
                return path
    raise SystemExit(f'{name}: no image returned: {json.dumps(data)[:300]}')


def main():
    CACHE.mkdir(exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    names = sys.argv[1:] or list(ART)
    cover = paint('cover')
    with ThreadPoolExecutor(3) as ex:
        paths = dict(zip(names, ex.map(lambda n: cover if n == 'cover' else paint(n, cover), names)))
    for name, path in paths.items():
        img = Image.open(path)
        if name in SPELLS:
            cut_spells(name, img)
            continue
        if name in SINGLE:
            (OUT / 'spells').mkdir(exist_ok=True)
            img.resize((640, 480), Image.LANCZOS).save(OUT / 'spells' / f'{name}.jpg', quality=84)
            continue
        if name == 'emblem':
            img.resize((512, 512), Image.LANCZOS).save(OUT / 'emblem.png', optimize=True)
            img.resize((256, 256), Image.LANCZOS).save(OUT / 'emblem-256.png', optimize=True)
            continue
        width = min(img.width, 1200 if name == 'court' else 2000)
        img.resize((width, round(img.height * width / img.width)), Image.LANCZOS).save(OUT / f'{name}.jpg', quality=84)
        print(name, img.size)


if __name__ == '__main__':
    main()
