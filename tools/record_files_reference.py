#!/usr/bin/env python3
"""record_files_reference.py - Record Files for FutureBasic: the file formats, read independently of the FB code.

Three kinds of file (docs/design/Record Files Design.md):
  - a record file (Record File.incl, FutureBasic's own random-access file I/O): a 32-byte header in slot 0, then one
    fixed-size slot per record: status (1 live, 2 free), the next free slot, the record's bytes;
  - an index file (Record Index.incl, a B-tree in C): 4 KB pages; page 0 the header, then nodes;
  - a memo file (Record Memo.incl, FutureBasic): long text beside a record file - 512-byte blocks; block 0 the header,
    then chains of blocks, each 8 bytes (next block, bytes used) and up to 504 bytes of UTF-8 text.

This module encodes keys the way Record Index.incl does, reads both formats, and checks an index's tree with its
own walk (tools/check_record_index.py uses it to check the C code's files). From the command line it shows what is
in a file made on a Mac:

    python3 tools/record_files_reference.py --index "Customers by Name.index"
    python3 tools/record_files_reference.py --records Customers.records
    python3 tools/record_files_reference.py --memo Orders.memo [Orders.records]   (with the record file: checked
                                                     against the notes the orders hold, the note column at byte 56)
    python3 tools/record_files_reference.py --test   (the memo file: written, read, freed, rebuilt, in Python)
"""
import struct
import sys

PAGE_SIZE = 4096
NODE_HEADER = 16
INDEX_MAGIC = 0x46425249          # "FBRI"
RECORDS_MAGIC = 0x46425244        # "FBRD"
RECORDS_HEADER = 32
SLOT_HEADER = 8
SLOT_LIVE, SLOT_FREE = 1, 2
MEMO_MAGIC = 0x46424D4F           # "FBMO"
MEMO_BLOCK = 512
MEMO_BLOCK_HEADER = 8
MEMO_BLOCK_TEXT = MEMO_BLOCK - MEMO_BLOCK_HEADER


# --- keys, as RIKeyAddLong / RIKeyAddBytes / RIKeyAddPascal build them ---
def key_long(value):
    """8 bytes: the sign flipped, big-endian - the bytes sort as the numbers do"""
    return ((value & 0xFFFFFFFFFFFFFFFF) ^ 0x8000000000000000).to_bytes(8, 'big')


def key_bytes(data, width, caseless=False):
    data = bytes(data[:width])
    if caseless:
        data = bytes(c - 32 if 97 <= c <= 122 else c for c in data)
    return data + bytes(width - len(data))


def key_text(text, width, caseless=False):
    """UTF-8, cut on a character's edge (as CFStringGetBytes with a byte limit does)"""
    out = b''
    for ch in text:
        b = ch.encode('utf-8')
        if len(out) + len(b) > width:
            break
        out += b
    return key_bytes(out, width, caseless)


def composite(key, record_number):
    return key + record_number.to_bytes(4, 'big')


# --- index files ---
def read_index_header(data):
    magic, version, page_size, key_length, root, pages, entries, height, clean = struct.unpack_from('<9I', data, 0)
    return {'magic': magic, 'version': version, 'pageSize': page_size, 'keyLength': key_length, 'root': root,
            'pages': pages, 'entries': entries, 'height': height, 'closedCleanly': clean}


def read_index(path):
    """the header, and every entry as (key bytes, record number), walked from the root (not the leaf chain)"""
    data = open(path, 'rb').read()
    header = read_index_header(data)
    problems = check_index_bytes(data, header)
    entries = []

    def walk(page_no):
        page = data[page_no * PAGE_SIZE:(page_no + 1) * PAGE_SIZE]
        count = struct.unpack_from('<I', page, 4)[0]
        c = header['keyLength'] + 4
        if page[0]:
            for i in range(count):
                e = page[NODE_HEADER + i * c:NODE_HEADER + (i + 1) * c]
                entries.append((e[:-4], int.from_bytes(e[-4:], 'big')))
            return
        for i in range(count + 1):
            walk(child(page, i, c))
    if not problems:
        walk(header['root'])
    return header, entries, problems


def child(page, i, c):
    if i == 0:
        return struct.unpack_from('<I', page, NODE_HEADER)[0]
    return struct.unpack_from('<I', page, NODE_HEADER + 4 + (i - 1) * (c + 4) + c)[0]


def check_index_bytes(data, header):
    """the tree's rules, checked with a walk of our own: [] when sound"""
    problems = []
    if header['magic'] != INDEX_MAGIC:
        return ['not an index file (magic)']
    if header['pageSize'] != PAGE_SIZE or len(data) % PAGE_SIZE:
        return ['the page size or the file length is wrong']
    k = header['keyLength']
    c = k + 4
    leaf_max = (PAGE_SIZE - NODE_HEADER) // c
    inner_max = (PAGE_SIZE - NODE_HEADER - 4) // (c + 4)
    pages = len(data) // PAGE_SIZE
    if header['pages'] > pages:
        problems.append(f"the header counts {header['pages']} pages, the file has {pages}")
    leaves = []
    seen = set()

    def node(page_no, depth, low, high):
        if problems:
            return
        if page_no == 0 or page_no >= pages or page_no in seen:
            problems.append(f'page {page_no}: outside the file, or reached twice')
            return
        seen.add(page_no)
        page = data[page_no * PAGE_SIZE:(page_no + 1) * PAGE_SIZE]
        count = struct.unpack_from('<I', page, 4)[0]
        if page[0]:
            if depth != header['height']:
                problems.append(f'page {page_no}: a leaf at depth {depth}, the height is {header["height"]}')
            if count > leaf_max:
                problems.append(f'page {page_no}: {count} entries, at most {leaf_max}')
                return
            items = [page[NODE_HEADER + i * c:NODE_HEADER + (i + 1) * c] for i in range(count)]
            for a, b in zip(items, items[1:]):
                if a >= b:
                    problems.append(f'page {page_no}: entries out of order')
            for e in items:
                if (low is not None and e < low) or (high is not None and e >= high):
                    problems.append(f'page {page_no}: an entry outside its range')
                if int.from_bytes(e[-4:], 'big') == 0:
                    problems.append(f'page {page_no}: an entry for record 0')
            leaves.append((page_no, struct.unpack_from('<I', page, 8)[0], struct.unpack_from('<I', page, 12)[0], count))
            return
        if count < 1 or count > inner_max:
            problems.append(f'page {page_no}: an internal node with {count} separators')
            return
        keys = [page[NODE_HEADER + 4 + i * (c + 4):NODE_HEADER + 4 + i * (c + 4) + c] for i in range(count)]
        for a, b in zip(keys, keys[1:]):
            if a >= b:
                problems.append(f'page {page_no}: separators out of order')
        for i in range(count + 1):
            node(child(page, i, c), depth + 1, keys[i - 1] if i > 0 else low, keys[i] if i < count else high)
    node(header['root'], 1, None, None)
    if problems:
        return problems
    # the leaf chain: in the walk's order, linked both ways
    for i, (no, nxt, prv, _) in enumerate(leaves):
        want_next = leaves[i + 1][0] if i + 1 < len(leaves) else 0
        want_prev = leaves[i - 1][0] if i > 0 else 0
        if nxt != want_next or prv != want_prev:
            problems.append(f'page {no}: leaf links next {nxt} / previous {prv}, expected {want_next} / {want_prev}')
    total = sum(n for *_, n in leaves)
    if total != header['entries']:
        problems.append(f"{total} entries in the leaves, {header['entries']} in the header")
    return problems


# --- record files (written by FutureBasic: little-endian UInt32 fields) ---
def read_records(path):
    data = open(path, 'rb').read()
    magic, version, record_size, slot_length, free_head, live, clean, _ = struct.unpack_from('<8I', data, 0)
    if magic != RECORDS_MAGIC:
        raise ValueError('not a record file (magic)')
    slots = []
    n = 1
    while n * slot_length < len(data):
        status, next_free = struct.unpack_from('<2I', data, n * slot_length)
        body = data[n * slot_length + SLOT_HEADER:n * slot_length + SLOT_HEADER + record_size]
        slots.append((n, status, next_free, body))
        n += 1
    header = {'version': version, 'recordSize': record_size, 'slotLength': slot_length, 'freeHead': free_head,
              'liveCount': live, 'closedCleanly': clean}
    return header, slots


def check_records(header, slots):
    """the free list reaches every free slot once; the live count matches"""
    problems = []
    live = sum(1 for _, s, _, _ in slots if s == SLOT_LIVE)
    if header['closedCleanly'] == 1 and live != header['liveCount']:
        problems.append(f"{live} live slots, the header says {header['liveCount']}")
    free = {n for n, s, _, _ in slots if s == SLOT_FREE}
    seen = set()
    n = header['freeHead']
    by_number = {n: nf for n, _, nf, _ in slots}
    while n:
        if n in seen or n not in free:
            problems.append(f'the free list reaches slot {n}, which is not free (or twice)')
            break
        seen.add(n)
        n = by_number[n]
    if header['closedCleanly'] == 1 and seen != free:
        problems.append(f'{len(free - seen)} free slots are not on the free list')
    return problems


# --- memo files (Record Memo.incl: little-endian UInt32 fields) ---
class MemoFile:
    """the memo file's rules, as Record Memo.incl follows them, on bytes in memory: a reference to test the format
    and the algorithm (the FB is checked against it on a Mac with --memo)"""

    def __init__(self, data=None):
        if data is None:
            self.data = bytearray(MEMO_BLOCK)
            self.free_head, self.recovered = 0, False
        else:
            self.data = bytearray(data)
            magic, version, size, free_head, clean = struct.unpack_from('<5I', self.data, 0)
            if magic != MEMO_MAGIC or version != 1 or size != MEMO_BLOCK:
                raise ValueError('not a memo file')
            self.recovered = clean != 1
            self.free_head = 0 if self.recovered else free_head
        self.write_header(0)

    def blocks(self):
        return (len(self.data) + MEMO_BLOCK - 1) // MEMO_BLOCK

    def write_header(self, clean):
        struct.pack_into('<8I', self.data, 0, MEMO_MAGIC, 1, MEMO_BLOCK, self.free_head, clean, 0, 0, 0)

    def close(self):
        """the file's bytes as RecordMemoClose leaves them (the object stays open)"""
        out = bytearray(self.data)
        struct.pack_into('<8I', out, 0, MEMO_MAGIC, 1, MEMO_BLOCK, self.free_head, 1, 0, 0, 0)
        return bytes(out)

    def block(self, n):
        return struct.unpack_from('<2I', self.data, n * MEMO_BLOCK)

    def put_block(self, n, next_block, used, text=b''):
        if len(self.data) < (n + 1) * MEMO_BLOCK:
            self.data.extend(bytes((n + 1) * MEMO_BLOCK - len(self.data)))
        struct.pack_into('<2I', self.data, n * MEMO_BLOCK, next_block, used)
        self.data[n * MEMO_BLOCK + 8:(n + 1) * MEMO_BLOCK] = text + bytes(MEMO_BLOCK_TEXT - len(text))

    def new_block(self):
        if self.free_head:
            n = self.free_head
            self.free_head = self.block(n)[0]
            return n
        n = self.blocks()
        self.data.extend(bytes(MEMO_BLOCK))   # reserved now (the FB counts it in memory and writes it whole)
        return n

    def write(self, text):
        raw = text.encode('utf-8')
        if not raw:
            return 0
        first = current = self.new_block()
        offset = 0
        while current:
            used = min(MEMO_BLOCK_TEXT, len(raw) - offset)
            nxt = self.new_block() if offset + used < len(raw) else 0
            self.put_block(current, nxt, used, raw[offset:offset + used])
            offset += used
            current = nxt
        return first

    def read(self, first):
        return memo_text(self.data, first)

    def free(self, first):
        if first < 1 or first >= self.blocks():
            return
        n, last, steps = first, 0, 0
        while n:
            if n >= self.blocks() or steps >= self.blocks():
                return
            last = n
            n = self.block(n)[0]
            steps += 1
        nb, _ = self.block(last)
        struct.pack_into('<2I', self.data, last * MEMO_BLOCK, self.free_head, 0)
        self.free_head = first

    def rebuild(self, firsts):
        used, problem = memo_chains(self.data, firsts)
        self.free_head = 0
        if problem:
            return problem
        for n in range(self.blocks() - 1, 0, -1):
            if n not in used:
                struct.pack_into('<2I', self.data, n * MEMO_BLOCK, self.free_head, 0)
                self.free_head = n
        self.recovered = False
        return ''


def memo_chains(data, firsts):
    """the blocks of the texts that start at firsts; (set, '' or what is wrong)"""
    count = (len(data) + MEMO_BLOCK - 1) // MEMO_BLOCK
    used = set()
    for first in firsts:
        n, steps = first, 0
        while n:
            if n < 1 or n >= count:
                return used, f'a text reaches block {n}, outside the file'
            if n in used:
                return used, f'block {n} is in two texts (or one text twice)'
            if steps >= count:
                return used, "a text's chain does not end"
            used.add(n)
            nxt, u = struct.unpack_from('<2I', data, n * MEMO_BLOCK)
            if u > MEMO_BLOCK_TEXT:
                return used, f'block {n} says it holds {u} bytes'
            n, steps = nxt, steps + 1
    return used, ''


def memo_text(data, first):
    """the text that starts at block first ('' for 0, or a chain that is not sound)"""
    count = (len(data) + MEMO_BLOCK - 1) // MEMO_BLOCK
    out, n, steps = bytearray(), first, 0
    while n:
        if n < 1 or n >= count or steps >= count:
            return ''
        nxt, used = struct.unpack_from('<2I', data, n * MEMO_BLOCK)
        if used > MEMO_BLOCK_TEXT:
            return ''
        out += data[n * MEMO_BLOCK + 8:n * MEMO_BLOCK + 8 + used]
        n, steps = nxt, steps + 1
    return out.decode('utf-8', 'replace')


def check_memo(data, firsts):
    """RecordMemoCheck: every text sound, no block twice, the free list apart, every block one or the other"""
    magic, version, size, free_head, clean = struct.unpack_from('<5I', data, 0)
    if magic != MEMO_MAGIC:
        return ['not a memo file (magic)']
    if len(data) % MEMO_BLOCK:
        return [f'the file is {len(data)} bytes, not whole blocks of {MEMO_BLOCK}']
    count = len(data) // MEMO_BLOCK
    used, problem = memo_chains(data, firsts)
    if problem:
        return [problem]
    if clean != 1:
        return []
    free, n = set(), free_head
    while n:
        if n < 1 or n >= count or n in free:
            return ['the free list leaves the file, or does not end']
        if n in used:
            return [f'block {n} is free and in a text']
        free.add(n)
        n = struct.unpack_from('<I', data, n * MEMO_BLOCK)[0]
    if len(used) + len(free) != count - 1:
        return [f'{len(used)} blocks in texts and {len(free)} free, of {count - 1}']
    return []


def test_memo():
    import random
    failed = []

    def check(name, ok, info=''):
        print(('ok    ' if ok else 'FAIL  ') + name + ('' if ok else '   ' + info))
        if not ok: failed.append(name)

    m = MemoFile()
    check('a new memo file: one block, the header', len(m.data) == MEMO_BLOCK and m.write('') == 0)
    short = 'A short note.'
    long_text = ('The customer asked for delivery to the loading dock at the back. ' * 40) + 'Caf\u00e9 \u2014 done.'
    a, b = m.write(short), m.write(long_text)
    check('a short text: one block', a == 1 and m.read(a) == short)
    blocks_b = (len(long_text.encode()) + MEMO_BLOCK_TEXT - 1) // MEMO_BLOCK_TEXT
    check(f'a text of {len(long_text)} characters: {blocks_b} blocks, read back whole (UTF-8 kept)', m.read(b) == long_text and m.blocks() == 2 + blocks_b, str(m.blocks()))
    check('every block written whole', len(m.data) % MEMO_BLOCK == 0)
    check('the file checks against its texts', check_memo(m.close(), [a, b]) == [])
    size = len(m.data)
    c = m.write(long_text.replace('back', 'front'))          # a revised note: the new text, then the old one freed
    m.free(b)
    check('a revised text: the new one read, the old one freed', m.read(c) == long_text.replace('back', 'front') and check_memo(m.close(), [a, c]) == [])
    d = m.write(long_text)
    check('freed blocks used again: the file does not grow', len(m.data) == size + blocks_b * MEMO_BLOCK and m.read(d) == long_text, f'{len(m.data)} vs {size + blocks_b * MEMO_BLOCK}')
    check('a block in two texts is found', check_memo(m.close(), [a, c, c]) != [])
    check('a block neither in a text nor free is found', check_memo(m.close(), [a, c]) != [])
    # a stop: the file not closed cleanly, a chain written that no record points to
    stopped = bytes(m.data)                                    # header still says "open"
    e = MemoFile(stopped)
    check('opened after a stop: no free list until rebuilt', e.recovered and e.free_head == 0)
    check('rebuilt from the records\' first blocks: sound again', e.rebuild([a, c, d]) == '' and check_memo(e.close(), [a, c, d]) == [])
    # random work against a dictionary
    rnd = random.Random(2026)
    m, texts = MemoFile(), {}
    for step in range(3000):
        k = rnd.randrange(60)
        if k in texts and rnd.random() < 0.4:
            m.free(texts.pop(k)[0])
        else:
            t = ''.join(rnd.choice('abcdefgh \u00e9\u4e2d') for _ in range(rnd.choice([0, 5, 200, 504, 505, 1500, 4000])))
            first = m.write(t)
            if k in texts: m.free(texts[k][0])
            if first: texts[k] = (first, t)
            elif k in texts: texts.pop(k)
    check('3,000 random writes, revisions and frees: every text reads back', all(m.read(f) == t for f, t in texts.values()))
    check('... and the file checks', check_memo(m.close(), [f for f, _ in texts.values()]) == [], str(check_memo(m.close(), [f for f, _ in texts.values()])))
    print(f'record_files_reference (memo): {len(failed)} failed')
    return 1 if failed else 0


def main(argv):
    if len(argv) == 3 and argv[1] == '--index':
        header, entries, problems = read_index(argv[2])
        print(header)
        print(f'{len(entries)} entries; first: {entries[:3]}')
        print('sound' if not problems else '\n'.join(problems))
        return 0 if not problems else 1
    if len(argv) == 3 and argv[1] == '--records':
        header, slots = read_records(argv[2])
        print(header)
        print(f'{len(slots)} slots, {sum(1 for _, s, _, _ in slots if s == SLOT_LIVE)} live')
        problems = check_records(header, slots)
        print('sound' if not problems else '\n'.join(problems))
        return 0 if not problems else 1
    if len(argv) >= 3 and argv[1] == '--memo':
        data = open(argv[2], 'rb').read()
        firsts = []
        if len(argv) == 4:
            header, slots = read_records(argv[3])
            firsts = [struct.unpack_from('<q', body, 56)[0] for _, status, _, body in slots if status == SLOT_LIVE]
            firsts = [f for f in firsts if f]
        print(f'{len(data) // MEMO_BLOCK} blocks; {len(firsts)} texts given')
        if firsts:
            print('the first text:', memo_text(data, firsts[0])[:300])
        problems = check_memo(data, firsts) if firsts else []
        print('sound' if not problems else '\n'.join(problems))
        return 0 if not problems else 1
    if len(argv) == 2 and argv[1] == '--test':
        return test_memo()
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
