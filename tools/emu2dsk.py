"""Decode a David Gesswein MFM emulator (.emu) file of a WD1010-format hard disk into a flat
sector image laid out like a DREM .dsk: sector index = (cyl*heads + head)*spt + (id - first_id).

usage: python3 -I emu2dsk.py in.emu out.img report.tsv [spt] [first_id] [out_size]
"""
import struct, sys

SYNC = '0100010010001001'  # A1 with a missing clock


def crc16(data, crc=0xFFFF):
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


def dec(bs, pos, n):
    return bytes(int(bs[pos + 16 * k:pos + 16 * k + 16][1::2], 2) for k in range(n))


def main():
    src, out, rep = sys.argv[1:4]
    spt = int(sys.argv[4]) if len(sys.argv) > 4 else 17
    first = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    f = open(src, 'rb')
    hdr = f.read(92)
    assert hdr[:4] == b'\xeeMFM', hdr[:8]
    _, hsize, tbytes, thsize, ncyl, nhead = struct.unpack('<6I', hdr[8:32])
    out_size = int(sys.argv[6]) if len(sys.argv) > 6 else ncyl * nhead * spt * 512
    img = bytearray(out_size)
    have = bytearray(ncyl * nhead * spt)
    stats = {'tracks': 0, 'ids': 0, 'id_crc_bad': 0, 'data_ok': 0, 'data_crc_bad': 0, 'wrong_cyl_head': 0, 'missing': 0}
    rows = []
    for t in range(ncyl * nhead):
        th = f.read(thsize)
        marker, cyl, head = struct.unpack('<3I', th)
        assert marker == 0x12345678 and (cyl, head) == divmod(t, nhead), (t, th.hex())
        raw = f.read(tbytes)
        w = struct.unpack(f'<{len(raw) // 4}I', raw[:len(raw) // 4 * 4])
        bs = ''.join(f'{x:032b}' for x in w)
        bs += bs[:16 * 600]  # let a sector that wraps past the index be read
        stats['tracks'] += 1
        found = {}
        i = bs.find(SYNC)
        limit = len(bs) - 16 * 600
        while i != -1 and i < limit:
            b = dec(bs, i + 16, 6)
            if b[0] in (0xFE, 0xFF, 0xFC, 0xFD):
                stats['ids'] += 1
                if crc16(bytes([0xA1]) + b[:4]) != int.from_bytes(b[4:6], 'big'):
                    stats['id_crc_bad'] += 1
                else:
                    c = b[1] | ({0xFE: 0, 0xFF: 1, 0xFC: 2, 0xFD: 3}[b[0]] << 8)
                    h = b[2] & 7
                    s = b[3]
                    if (c, h) != (cyl, head):
                        stats['wrong_cyl_head'] += 1
                    j = bs.find(SYNC, i + 16 * 7, i + 16 * 7 + 16 * 40)
                    if j != -1 and s not in found:
                        dm = dec(bs, j + 16, 1 + 512 + 2)
                        if dm[0] == 0xF8:
                            ok = crc16(bytes([0xA1]) + dm[:513]) == int.from_bytes(dm[513:515], 'big')
                            if ok or s not in found:
                                found[s] = (ok, dm[1:513])
                i += 16 * 7
            else:
                i += 16
            i = bs.find(SYNC, i)
        for s in range(first, first + spt):
            idx = (cyl * nhead + head) * spt + (s - first)
            if s in found:
                ok, data = found[s]
                img[idx * 512:(idx + 1) * 512] = data
                have[idx] = 1 if ok else 2
                stats['data_ok' if ok else 'data_crc_bad'] += 1
                if not ok:
                    rows.append(f'{cyl}\t{head}\t{s}\tdata_crc_bad')
            else:
                stats['missing'] += 1
                rows.append(f'{cyl}\t{head}\t{s}\tmissing')
        if t % 512 == 0:
            print('track', t, stats, flush=True)
    open(out, 'wb').write(img)
    open(rep, 'w').write('cyl\thead\tsector\tproblem\n' + '\n'.join(rows) + '\n')
    print('done', stats)


main()
