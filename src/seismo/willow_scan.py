"""Stream the public Willow d=29 repetition-code data and reduce it to per-shot counts (paper Sec. IV E, App. C).

Dataset: Zenodo record 13273331, google_72Q_repetition_code_d29.zip (65 GB; X and Z bases, 100
sequentially acquired blocks each; every block 100,000 shots x 1,000 cycles). The release reports
rare correlated error events about once per hour (~3e9 cycles) of unexplained origin; the full
dataset spans ~2e10 cycles, so several should be inside.

The archive is never stored: for each block the compressed `detection_events.b8` member (~116 MB) is
fetched with an HTTP range request, inflated in chunks, reduced, and deleted. Per block we keep
  site[shot, 28]   detector firings per measure qubit over the shot (uint16)
  tbin[shot, 10]   detector firings per ~100-round time bin, all sites (uint16)
  raw[k, 3507], raw_idx[k]   packed detection events of outlier shots: the top N_RAW shots by
                   total firings and by largest single time bin, plus 3 neighbors on each side
in data/willow_scan/<basis>_<nn>.npz (git-ignored). Detector index = cycle * 28 + site, 1002 cycles.

Run:  .venv/bin/python -m src.seismo.willow_scan [n_workers]      (resumable; skips finished blocks)
      .venv/bin/python -m src.seismo.willow_scan logical          per-shot logical failures (small files),
                                                                 used by willow_events.py
"""
from __future__ import annotations

import glob
import io
import json
import os
import struct
import subprocess
import sys
import time
import urllib.request
import zipfile
import zlib
from multiprocessing import Pool

import numpy as np

URL = "https://zenodo.org/records/13273331/files/google_72Q_repetition_code_d29.zip?download=1"
ROOT = os.path.join(os.path.dirname(__file__), "../..")
OUT = os.path.join(ROOT, "data/willow_scan")
N_DET, N_SITE, N_ROUND, SHOTS = 28056, 28, 1002, 100_000
BPS = (N_DET + 7) // 8
N_TBIN = 10
CHUNK = 4000
N_RAW = 20


class _Remote(io.RawIOBase):
    def __init__(self, url):
        """Read-only file object over a remote URL, fetching only the byte ranges that are read."""
        self.u, self.p = url, 0
        self.n = int(urllib.request.urlopen(urllib.request.Request(url, method="HEAD")).headers["Content-Length"])

    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.p

    def seek(self, o, w=0):
        self.p = {0: o, 1: self.p + o, 2: self.n + o}[w]
        return self.p

    def readinto(self, b):
        if self.p >= self.n:
            return 0
        e = min(self.n, self.p + len(b)) - 1
        d = urllib.request.urlopen(urllib.request.Request(self.u, headers={"Range": f"bytes={self.p}-{e}"})).read()
        b[:len(d)] = d
        self.p += len(d)
        return len(d)


def index():
    """Offsets of every detection_events.b8 member (cached)."""
    f = os.path.join(OUT, "index.json")
    if os.path.exists(f):
        return json.load(open(f))
    z = zipfile.ZipFile(io.BufferedReader(_Remote(URL), buffer_size=1 << 20))
    idx = {}
    for i in z.infolist():
        if i.filename.endswith("detection_events.b8"):
            b, s = i.filename.split("/")[1:3]
            idx[f"{b}_{s[-2:]}"] = dict(off=i.header_offset, csize=i.compress_size, size=i.file_size,
                                        method=i.compress_type)
    sites = z.read("google_72Q_repetition_code_d29/Z/sample_00/metadata.json")
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(blocks=idx, meta=json.loads(sites)), open(f, "w"))
    return json.load(open(f))


def reduce_block(key, tries=3):
    """Retry wrapper: a corrupted transfer is re-downloaded; persistent failures are reported, not raised."""
    for k in range(tries):
        try:
            return _reduce_block(key)
        except (zlib.error, ValueError, OSError) as e:
            for f in glob.glob(os.path.join(OUT, f".{key}.part")):
                os.remove(f)
            err = e
            time.sleep(15 * (k + 1))
    return key, f"FAILED after {tries} tries: {err}", 0.0


def _reduce_block(key):
    """Download, inflate and reduce one block to data/willow_scan/<key>.npz."""
    out = os.path.join(OUT, f"{key}.npz")
    if os.path.exists(out):
        return key, "cached", 0.0
    t = time.time()
    m = index()["blocks"][key]
    hdr = subprocess.run(["curl", "-s", "-L", "-r", f"{m['off']}-{m['off'] + 29}", URL], capture_output=True,
                         check=True).stdout
    n_name, n_extra = struct.unpack("<HH", hdr[26:30])
    start = m["off"] + 30 + n_name + n_extra
    tmp = os.path.join(OUT, f".{key}.part")
    for attempt in range(5):
        r = subprocess.run(["curl", "-s", "-L", "--retry", "5", "-r", f"{start}-{start + m['csize'] - 1}",
                            "-o", tmp, URL])
        if r.returncode == 0 and os.path.getsize(tmp) == m["csize"]:
            break
        time.sleep(10 * (attempt + 1))
    else:
        return key, "download failed", time.time() - t
    inflate = zlib.decompressobj(-15) if m["method"] == 8 else None
    site = np.zeros((SHOTS, N_SITE), np.uint16)
    tbin = np.zeros((SHOTS, N_TBIN), np.uint16)
    edges = np.linspace(0, N_ROUND, N_TBIN + 1).astype(int)
    buf, shot = b"", 0
    with open(tmp, "rb") as fh:
        while shot < SHOTS:
            raw = fh.read(8 << 20)
            buf += inflate.decompress(raw) if inflate else raw
            n = min(len(buf) // BPS, SHOTS - shot)
            if n == 0 and not raw:
                break
            for a in range(0, n, CHUNK):
                b = min(n, a + CHUNK)
                arr = np.frombuffer(buf, np.uint8, count=(b - a) * BPS, offset=a * BPS).reshape(b - a, BPS)
                bits = np.unpackbits(arr, axis=1, bitorder="little")[:, :N_DET].reshape(b - a, N_ROUND, N_SITE)
                site[shot + a:shot + b] = bits.sum(1)
                per_round = bits.sum(2)
                tbin[shot + a:shot + b] = np.add.reduceat(per_round, edges[:-1], axis=1)
            buf = buf[n * BPS:]
            shot += n
    tot = site[:shot].sum(1).astype(float)
    peak = tbin[:shot].max(1).astype(float)
    want = set()
    for v in (tot, peak):
        for i in np.argsort(v)[-N_RAW:]:
            want.update(range(max(0, i - 3), min(shot, i + 4)))
    raw_idx = np.array(sorted(want), int)
    raw = np.zeros((len(raw_idx), BPS), np.uint8)
    inflate = zlib.decompressobj(-15) if m["method"] == 8 else None      # second pass: keep wanted shots
    buf, pos, j = b"", 0, 0
    with open(tmp, "rb") as fh:
        while j < len(raw_idx):
            r_ = fh.read(8 << 20)
            buf += inflate.decompress(r_) if inflate else r_
            n = len(buf) // BPS
            while j < len(raw_idx) and raw_idx[j] < pos + n:
                raw[j] = np.frombuffer(buf, np.uint8, count=BPS, offset=(raw_idx[j] - pos) * BPS)
                j += 1
            buf = buf[n * BPS:]
            pos += n
            if not r_:
                break
    os.remove(tmp)
    np.savez_compressed(out, site=site[:shot], tbin=tbin[:shot], raw=raw, raw_idx=raw_idx)
    return key, f"{shot} shots", time.time() - t


def fetch_logical(keys=None):
    """Per-shot logical failure (actual obs flip XOR the released MWPM prediction) for every block.

    Small files (100 kB each, one byte per shot). Saved to data/willow_scan/logical.npz as {key: bool[shots]}.
    """
    out = os.path.join(OUT, "logical.npz")
    have = dict(np.load(out)) if os.path.exists(out) else {}
    z = zipfile.ZipFile(io.BufferedReader(_Remote(URL), buffer_size=1 << 20))
    keys = keys or sorted(index()["blocks"])
    for k in keys:
        if k in have:
            continue
        b, s = k.split("_")
        pre = f"google_72Q_repetition_code_d29/{b}/sample_{s}/"
        act = np.frombuffer(z.read(pre + "obs_flips_actual.b8"), np.uint8) & 1
        prd = np.frombuffer(z.read(pre + "decoding_results/MWPM_decoder_with_RL_optimized_prior/obs_flips_predicted.b8"),
                            np.uint8) & 1
        have[k] = (act != prd)
        np.savez_compressed(out, **have)
        print(k, int(have[k].sum()), "logical failures", flush=True)
    return have


def main():
    if sys.argv[1:] == ["logical"]:
        fetch_logical()
        return
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    idx = index()
    keys = sorted(idx["blocks"], key=lambda k: (k[0] != "Z", k))
    t = time.time()
    with Pool(workers) as pool:
        for i, (k, msg, dt) in enumerate(pool.imap_unordered(reduce_block, keys)):
            print(f"[{i + 1}/{len(keys)}] {k}: {msg} in {dt:.0f}s  (elapsed {time.time() - t:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
