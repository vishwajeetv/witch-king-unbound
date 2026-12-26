"""Create and update the two Steam Workshop items, through the Steam client you are signed in to (no password needed).

usage: python steam_publish.py STEAM_API64_DLL STEP
  create    make both items, hidden and empty, and save their ids in tools/steam_items.json
  upload    pack, thumbnail, title, description, tags and required items, for both; visibility stays as it is
  text      only the title and description, for both; no new pack for subscribers to download
  gallery   replace the screenshots: the cover first, then the cards from docs/art/steam. Pictures added by hand are kept
  public    make both items public
"""
import ctypes as C
import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

APP = 1142710  # Total War: WARHAMMER III
SFO = 2792731173
TAGS = ('mod', 'campaign')
PUBLIC, HIDDEN = 0, 2
REPO = Path(__file__).resolve().parent.parent
IDS = REPO / 'tools' / 'steam_items.json'
ART = REPO / 'docs' / 'art'
ITEMS = {
    'main': ('Witch King Unbound (Unofficial SFO Submod)', '!witch_king_unbound.pack', 'steam-description.txt'),
    'cap': ('Level 75 Cap (Unofficial SFO Submod)', '!witch_king_level75.pack', 'steam-description-cap.txt'),
}


class Created(C.Structure):
    ID = 3403
    _fields_ = [('result', C.c_int32), ('item', C.c_uint64), ('legal', C.c_bool)]


class Submitted(C.Structure):
    ID = 3404
    _fields_ = [('result', C.c_int32), ('legal', C.c_bool), ('item', C.c_uint64)]


class Dependency(C.Structure):
    ID = 3412
    _fields_ = [('result', C.c_int32), ('item', C.c_uint64), ('child', C.c_uint64)]


class Queried(C.Structure):
    ID = 3401
    _fields_ = [('query', C.c_uint64), ('result', C.c_int32), ('count', C.c_uint32), ('total', C.c_uint32),
                ('cached', C.c_bool), ('cursor', C.c_char * 256)]


class Strings(C.Structure):
    _fields_ = [('items', C.POINTER(C.c_char_p)), ('count', C.c_int32)]


class Steam:
    def __init__(self, dll):
        os.environ['SteamAppId'] = os.environ['SteamGameId'] = str(APP)
        self.lib = C.CDLL(str(dll))
        if not self.fn('SteamAPI_InitSafe', C.c_bool)():
            raise SystemExit('Steam did not accept the connection: is Steam running and signed in?')
        self.ugc = self.fn('SteamAPI_SteamUGC_v017', C.c_void_p)()
        self.utils = self.fn('SteamAPI_SteamUtils_v010', C.c_void_p)()
        user = self.fn('SteamAPI_SteamUser_v023', C.c_void_p)()
        if not self.fn('SteamAPI_ISteamUser_BLoggedOn', C.c_bool, C.c_void_p)(user):
            raise SystemExit('Steam is offline')
        if self.fn('SteamAPI_ISteamUtils_GetAppID', C.c_uint32, C.c_void_p)(self.utils) != APP:
            raise SystemExit('wrong app id')

    def fn(self, name, res, *args):
        f = getattr(self.lib, name)
        f.restype, f.argtypes = res, args
        return f

    def wait(self, call, kind, seconds=120):
        done = self.fn('SteamAPI_ISteamUtils_IsAPICallCompleted', C.c_bool, C.c_void_p, C.c_uint64, C.POINTER(C.c_bool))
        get = self.fn('SteamAPI_ISteamUtils_GetAPICallResult', C.c_bool, C.c_void_p, C.c_uint64, C.c_void_p, C.c_int,
                      C.c_int, C.POINTER(C.c_bool))
        failed, out, end = C.c_bool(), kind(), time.time() + seconds
        while not done(self.utils, call, C.byref(failed)):
            if time.time() > end:
                raise SystemExit(f'{kind.__name__}: no answer from Steam in {seconds}s')
            self.fn('SteamAPI_RunCallbacks', None)()
            time.sleep(0.1)
        if not get(self.utils, call, C.byref(out), C.sizeof(out), kind.ID, C.byref(failed)) or failed:
            raise SystemExit(f'{kind.__name__}: Steam reported a call failure')
        if out.result != 1:
            raise SystemExit(f'{kind.__name__}: Steam error code {out.result} (EResult)')
        return out

    def create(self):
        f = self.fn('SteamAPI_ISteamUGC_CreateItem', C.c_uint64, C.c_void_p, C.c_uint32, C.c_int)
        return self.wait(f(self.ugc, APP, 0), Created)

    def start(self, item):
        return self.fn('SteamAPI_ISteamUGC_StartItemUpdate', C.c_uint64, C.c_void_p, C.c_uint32, C.c_uint64)(self.ugc, APP, item)

    def put(self, name, update, value):
        kind = C.c_int if isinstance(value, int) else C.c_char_p
        value = value if isinstance(value, int) else str(value).encode('utf-8')
        if not self.fn('SteamAPI_ISteamUGC_' + name, C.c_bool, C.c_void_p, C.c_uint64, kind)(self.ugc, update, value):
            raise SystemExit(f'{name} refused')

    def tags(self, update):
        arr = (C.c_char_p * len(TAGS))(*[t.encode() for t in TAGS])
        s = Strings(C.cast(arr, C.POINTER(C.c_char_p)), len(TAGS))
        f = self.fn('SteamAPI_ISteamUGC_SetItemTags', C.c_bool, C.c_void_p, C.c_uint64, C.POINTER(Strings), C.c_bool)
        if not f(self.ugc, update, C.byref(s), False):
            raise SystemExit('SetItemTags refused')

    def submit(self, update, note):
        f = self.fn('SteamAPI_ISteamUGC_SubmitItemUpdate', C.c_uint64, C.c_void_p, C.c_uint64, C.c_char_p)
        return self.wait(f(self.ugc, update, note.encode('utf-8')), Submitted, 300)

    def picture(self, update, path):
        f = self.fn('SteamAPI_ISteamUGC_AddItemPreviewFile', C.c_bool, C.c_void_p, C.c_uint64, C.c_char_p, C.c_int)
        if not f(self.ugc, update, str(path).encode('utf-8'), 0):
            raise SystemExit(f'AddItemPreviewFile refused {path.name}')

    def pictures(self, item):
        """file names of the screenshots now on the item, in order"""
        p, u32, u64 = C.c_void_p, C.c_uint32, C.c_uint64
        ids = (u64 * 1)(item)
        q = self.fn('SteamAPI_ISteamUGC_CreateQueryUGCDetailsRequest', u64, p, C.POINTER(u64), u32)(self.ugc, ids, 1)
        self.fn('SteamAPI_ISteamUGC_SetReturnAdditionalPreviews', C.c_bool, p, u64, C.c_bool)(self.ugc, q, True)
        done = self.wait(self.fn('SteamAPI_ISteamUGC_SendQueryUGCRequest', u64, p, u64)(self.ugc, q), Queried)
        if done.count != 1:
            raise SystemExit('Steam did not return the item')
        get = self.fn('SteamAPI_ISteamUGC_GetQueryUGCAdditionalPreview', C.c_bool, p, u64, u32, u32, C.c_char_p, u32,
                      C.c_char_p, u32, C.POINTER(C.c_int))
        names = []
        for i in range(self.fn('SteamAPI_ISteamUGC_GetQueryUGCNumAdditionalPreviews', u32, p, u64, u32)(self.ugc, q, 0)):
            url, name, kind = C.create_string_buffer(1024), C.create_string_buffer(1024), C.c_int()
            if not get(self.ugc, q, 0, i, url, 1024, name, 1024, C.byref(kind)):
                raise SystemExit(f'could not read screenshot {i}')
            names.append(Path(name.value.decode('utf-8', 'replace')).name)
        self.fn('SteamAPI_ISteamUGC_ReleaseQueryUGCRequest', C.c_bool, p, u64)(self.ugc, q)
        return names

    def replace_pictures(self, item, files, ours):
        old = self.pictures(item)
        print('screenshots before:', old)
        drop = [i for i, n in enumerate(old) if n in ours]
        if drop:
            up = self.start(item)
            remove = self.fn('SteamAPI_ISteamUGC_RemoveItemPreview', C.c_bool, C.c_void_p, C.c_uint64, C.c_uint32)
            for i in reversed(drop):
                if not remove(self.ugc, up, i):
                    raise SystemExit(f'could not remove screenshot {i}')
            self.submit(up, '')
        up = self.start(item)
        for f in files:
            self.picture(up, f)
        self.submit(up, '')
        print('screenshots after:', self.pictures(item))

    def require(self, item, child):
        f = self.fn('SteamAPI_ISteamUGC_AddDependency', C.c_uint64, C.c_void_p, C.c_uint64, C.c_uint64)
        self.wait(f(self.ugc, item, child), Dependency)


def main():
    step = sys.argv[2]
    steam = Steam(Path(sys.argv[1]).resolve())
    ids = json.loads(IDS.read_text()) if IDS.exists() else {}
    try:
        for key, (title, pack, text) in ITEMS.items():
            if step == 'create':
                if key not in ids:
                    ids[key] = steam.create().item
                    IDS.write_text(json.dumps(ids, indent=2) + '\n')
                    up = steam.start(ids[key])
                    steam.put('SetItemVisibility', up, HIDDEN)
                    steam.put('SetItemTitle', up, title)
                    steam.submit(up, '')
            elif step == 'upload':
                body = (REPO / 'docs' / text).read_text('utf-8')
                src, thumb = REPO / 'pack' / pack, ART / 'emblem-256.png'
                if '@@' in body or src.read_bytes()[:4] != b'PFH5' or thumb.stat().st_size >= 1_000_000:
                    raise SystemExit('description, pack or thumbnail is not ready')
                with tempfile.TemporaryDirectory() as tmp:
                    shutil.copy(src, Path(tmp) / pack)
                    shutil.copy(thumb, Path(tmp) / (src.stem + '.png'))
                    up = steam.start(ids[key])
                    steam.put('SetItemTitle', up, title)
                    steam.put('SetItemDescription', up, body)
                    steam.tags(up)
                    steam.put('SetItemContent', up, tmp)
                    steam.put('SetItemPreview', up, thumb)
                    res = steam.submit(up, sys.argv[3] if len(sys.argv) > 3 else 'Update')
                    print('uploaded; Workshop agreement still to accept:', res.legal)
                steam.require(ids[key], SFO)
            elif step == 'text':
                up = steam.start(ids[key])
                steam.put('SetItemTitle', up, title)
                steam.put('SetItemDescription', up, (REPO / 'docs' / text).read_text('utf-8'))
                steam.submit(up, '')
            elif step == 'gallery':
                cards = sorted((ART / 'steam').glob('*.jpg'))
                files = [ART / 'cover.jpg', *(cards if key == 'main' else cards[:1])]
                steam.replace_pictures(ids[key], files, {f.name for f in [ART / 'cover.jpg', *cards]})
            elif step == 'public':
                up = steam.start(ids[key])
                steam.put('SetItemVisibility', up, PUBLIC)
                steam.submit(up, '')
            else:
                raise SystemExit('unknown step')
            print(step, key, f'https://steamcommunity.com/sharedfiles/filedetails/?id={ids[key]}')
    finally:
        steam.fn('SteamAPI_Shutdown', None)()


if __name__ == '__main__':
    main()
