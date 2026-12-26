"""Minimal Total War: Warhammer 3 .pack + DB table reader (read-only)."""
import struct, lzma, re, os
from compression import zstd

class Pack:
    def __init__(self, path):
        self.path = path
        self.f = open(path, 'rb')
        hdr = self.f.read(28)
        magic, ptype, pfc, pfis, fc, fis, ts = struct.unpack('<4sIIIIII', hdr)
        assert magic in (b'PFH5', b'PFH6'), magic
        ext = 20 if ptype & 0x100 else 0
        self.f.read(ext)
        self.f.read(pfis)
        idx = self.f.read(fis)
        has_ts = bool(ptype & 0x40)
        off = 28 + ext + pfis + fis
        self.entries = {}
        p = 0
        for _ in range(fc):
            size, = struct.unpack_from('<I', idx, p); p += 4
            if has_ts: p += 4
            comp = idx[p]; p += 1
            e = idx.index(b'\x00', p)
            name = idx[p:e].decode('utf-8', 'replace').lower(); p = e + 1
            self.entries[name] = (off, size, comp)
            off += size

    def read(self, name):
        off, size, comp = self.entries[name]
        self.f.seek(off); raw = self.f.read(size)
        if not comp:
            return raw
        usize, = struct.unpack_from('<I', raw, 0)
        body = raw[4:]
        if body[:4] == b'\x28\xb5\x2f\xfd':
            return zstd.decompress(body)
        props = body[:5]
        return lzma.LZMADecompressor(format=lzma.FORMAT_ALONE).decompress(props + struct.pack('<Q', usize) + body[5:])

def load_schema(path, wanted):
    txt = open(path, encoding='utf-8').read()
    out = {}
    for t in wanted:
        i = txt.find(f'"{t}": [')
        if i < 0:
            continue
        # find end of this table's list: next '\n        "' at same indent
        j = txt.find('\n        "', i + 10)
        block = txt[i:j if j > 0 else len(txt)]
        vers = {}
        for vm in re.finditer(r'\(\s*version: (\d+),\s*fields: \[(.*?)\n\s{16}\],', block, re.S):
            v = int(vm.group(1))
            fields = re.findall(r'name: "([^"]+)",\s*field_type: ([A-Za-z0-9_]+)', vm.group(2))
            vers[v] = fields
        out[t] = vers
    return out

def parse_db(b, versions):
    p = 0
    version = 0
    if b[p:p+4] == b'\xfd\xfe\xfc\xff':
        p += 4
        n, = struct.unpack_from('<H', b, p); p += 2 + 2 * n
    if b[p:p+4] == b'\xfc\xfd\xfe\xff':
        p += 4
        version, = struct.unpack_from('<I', b, p); p += 4
    p += 1  # unknown byte
    cnt, = struct.unpack_from('<I', b, p); p += 4
    fields = versions.get(version)
    if fields is None:
        raise ValueError(f'no schema for version {version}')
    rows = []
    for _ in range(cnt):
        r = {}
        for name, ft in fields:
            if ft == 'Boolean':
                r[name] = b[p] != 0; p += 1
            elif ft in ('I32',):
                r[name], = struct.unpack_from('<i', b, p); p += 4
            elif ft in ('I16',):
                r[name], = struct.unpack_from('<h', b, p); p += 2
            elif ft in ('I64',):
                r[name], = struct.unpack_from('<q', b, p); p += 8
            elif ft == 'F32':
                r[name], = struct.unpack_from('<f', b, p); p += 4
            elif ft == 'F64':
                r[name], = struct.unpack_from('<d', b, p); p += 8
            elif ft == 'ColourRGB':
                r[name], = struct.unpack_from('<I', b, p); p += 4
            elif ft == 'StringU8':
                n, = struct.unpack_from('<H', b, p); p += 2
                r[name] = b[p:p+n].decode('utf-8', 'replace'); p += n
            elif ft == 'StringU16':
                n, = struct.unpack_from('<H', b, p); p += 2
                r[name] = b[p:p+2*n].decode('utf-16-le', 'replace'); p += 2 * n
            elif ft == 'OptionalStringU8':
                has = b[p]; p += 1
                if has:
                    n, = struct.unpack_from('<H', b, p); p += 2
                    r[name] = b[p:p+n].decode('utf-8', 'replace'); p += n
                else:
                    r[name] = ''
            elif ft == 'OptionalStringU16':
                has = b[p]; p += 1
                if has:
                    n, = struct.unpack_from('<H', b, p); p += 2
                    r[name] = b[p:p+2*n].decode('utf-16-le', 'replace'); p += 2 * n
                else:
                    r[name] = ''
            else:
                raise ValueError(f'unsupported field type {ft}')
        rows.append(r)
    if p != len(b):
        raise ValueError(f'trailing bytes {len(b)-p} (version {version})')
    return rows

def load_table(packs, schema, table):
    """Merge table rows across packs; later packs override earlier by first key field."""
    merged = {}
    order = []
    for pk in packs:
        names = sorted(n for n in pk.entries if n.startswith(f'db\\{table}\\'))
        for n in names:
            rows = parse_db(pk.read(n), schema[table])
            for r in rows:
                kf = next((f for f in ('key', 'vortex_key', 'bombardment_key', 'id') if f in r), None)
                k = r[kf] if kf else next(iter(r.values()))
                if k not in merged:
                    order.append(k)
                merged[k] = r
    return merged

def load_loc(packs):
    out = {}
    for pk in packs:
        for n in pk.entries:
            if n.endswith('.loc'):
                b = pk.read(n)
                p = 2 + 4
                ver, cnt = struct.unpack_from('<II', b, p); p += 8
                for _ in range(cnt):
                    k_n, = struct.unpack_from('<H', b, p); p += 2
                    k = b[p:p+2*k_n].decode('utf-16-le', 'replace'); p += 2 * k_n
                    t_n, = struct.unpack_from('<H', b, p); p += 2
                    t = b[p:p+2*t_n].decode('utf-16-le', 'replace'); p += 2 * t_n
                    p += 1
                    out[k] = t
    return out
