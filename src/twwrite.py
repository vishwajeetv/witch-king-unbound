"""Minimal writers for Total War: Warhammer 3 DB tables, .loc files and PFH5 mod packs."""
import struct, uuid, time

def _s8(v):
    b = v.encode('utf-8'); return struct.pack('<H', len(b)) + b

def _s16(v):
    b = v.encode('utf-16-le'); return struct.pack('<H', len(b) // 2) + b

def write_db(rows, fields, version):
    out = bytearray()
    g = str(uuid.uuid4())
    out += b'\xfd\xfe\xfc\xff' + struct.pack('<H', len(g)) + g.encode('utf-16-le')
    out += b'\xfc\xfd\xfe\xff' + struct.pack('<I', version)
    out += b'\x01' + struct.pack('<I', len(rows))
    for r in rows:
        for name, ft in fields:
            v = r[name]
            if ft == 'Boolean': out += b'\x01' if v else b'\x00'
            elif ft == 'I32': out += struct.pack('<i', int(v))
            elif ft == 'I16': out += struct.pack('<h', int(v))
            elif ft == 'I64': out += struct.pack('<q', int(v))
            elif ft == 'F32': out += struct.pack('<f', float(v))
            elif ft == 'F64': out += struct.pack('<d', float(v))
            elif ft == 'ColourRGB': out += struct.pack('<I', int(v or 0))
            elif ft == 'StringU8': out += _s8(v)
            elif ft == 'StringU16': out += _s16(v)
            elif ft == 'OptionalStringU8': out += (b'\x01' + _s8(v)) if v else b'\x00'
            elif ft == 'OptionalStringU16': out += (b'\x01' + _s16(v)) if v else b'\x00'
            else: raise ValueError(ft)
    return bytes(out)

def write_loc(entries):
    out = bytearray(b'\xff\xfeLOC\x00' + struct.pack('<II', 1, len(entries)))
    for k, v in entries.items():
        out += _s16(k) + _s16(v) + b'\x00'
    return bytes(out)

def write_pack(path, files):
    names = sorted(files, key=lambda n: n.lower())
    idx = bytearray(); data = bytearray()
    for n in names:
        b = files[n]
        idx += struct.pack('<I', len(b)) + b'\x00' + n.encode('utf-8') + b'\x00'
        data += b
    hdr = struct.pack('<4sIIIIII', b'PFH5', 3, 0, 0, len(names), len(idx), int(time.time()))
    with open(path, 'wb') as f:
        f.write(hdr + idx + data)
