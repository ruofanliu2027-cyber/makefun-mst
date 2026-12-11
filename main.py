import os

try:
    from _json import make_scanner

    class _Ctx:
        __slots__ = (
            "object_hook",
            "object_pairs_hook",
            "parse_float",
            "parse_int",
            "parse_constant",
            "strict",
            "memo",
        )

    _ctx = _Ctx()
    _ctx.object_hook = None
    _ctx.object_pairs_hook = None
    _ctx.parse_float = float
    _ctx.parse_int = int
    _ctx.parse_constant = int
    _ctx.strict = True
    _ctx.memo = {}
    _scan = make_scanner(_ctx)
except Exception:
    _scan = None

# Maps both input separators (space and newline) to commas.
_TO_COMMAS = bytes.maketrans(b" \n", b",,")


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    if name is None:
        name = os.listdir(in_dir)[0]
    fd = os.open(in_dir + "/" + name, os.O_RDONLY)
    chunks = []
    while True:
        chunk = os.read(fd, 1 << 22)
        if not chunk:
            break
        chunks.append(chunk)
    os.close(fd)
    data = chunks[0] if len(chunks) == 1 else b"".join(chunks)

    if _scan is not None:
        # The input is plain decimal integers separated by single spaces
        # and newlines, so it becomes a JSON array by swapping the
        # separators for commas. The trailing 0 absorbs the final comma
        # and is dropped by the triple-wise zip below.
        text = data.translate(_TO_COMMAS).decode()
        vals = _scan("[" + text + "0]", 0)[0]
    else:
        vals = list(map(int, data.split()))

    n = vals[0]
    m = vals[1]
    if n == 1:
        answer = 0
    elif m < n - 1:
        answer = -1
    else:
        parent = list(range(n))
        size = [1] * n
        need = n - 1
        total = 0
        if m > 4096 and len(set(vals[4:772:3])) <= 8:
            # Few distinct weights: bucket edges by weight instead of
            # sorting. Kruskal processes the buckets in ascending order.
            buckets = {}
            it = iter(vals[2:])
            for u, v, w in zip(it, it, it):
                try:
                    buckets[w].append(u << 16 | v)
                except KeyError:
                    buckets[w] = [u << 16 | v]
            for w in sorted(buckets):
                taken = 0
                for p in buckets[w]:
                    u = p >> 16
                    v = p & 65535
                    pu = parent[u]
                    pv = parent[v]
                    if pu == pv:
                        continue
                    ru = pu
                    while parent[ru] != ru:
                        parent[ru] = parent[parent[ru]]
                        ru = parent[ru]
                    rv = pv
                    while parent[rv] != rv:
                        parent[rv] = parent[parent[rv]]
                        rv = parent[rv]
                    if ru != rv:
                        if size[ru] < size[rv]:
                            ru, rv = rv, ru
                        parent[rv] = ru
                        size[ru] += size[rv]
                        taken += 1
                        need -= 1
                        if not need:
                            break
                total += w * taken
                if not need:
                    break
        else:
            # Pack each edge into one integer (weight, then endpoints)
            # so sorting the edges is a plain integer sort.
            it = iter(vals[2:])
            edges = [w << 32 | u << 16 | v for u, v, w in zip(it, it, it)]
            edges.sort()
            for p in edges:
                u = (p >> 16) & 65535
                v = p & 65535
                pu = parent[u]
                pv = parent[v]
                if pu == pv:
                    continue
                ru = pu
                while parent[ru] != ru:
                    parent[ru] = parent[parent[ru]]
                    ru = parent[ru]
                rv = pv
                while parent[rv] != rv:
                    parent[rv] = parent[parent[rv]]
                    rv = parent[rv]
                if ru != rv:
                    if size[ru] < size[rv]:
                        ru, rv = rv, ru
                    parent[rv] = ru
                    size[ru] += size[rv]
                    total += p >> 32
                    need -= 1
                    if not need:
                        break
        answer = total if not need else -1

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    fd = os.open(out_dir + "/" + out_name, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    os.write(fd, (str(answer) + "\n").encode())
    os.close(fd)
    # The answer is written and closed; skip interpreter teardown,
    # which would otherwise spend milliseconds freeing the hundreds
    # of thousands of integers the parse created.
    os._exit(0)


main()
