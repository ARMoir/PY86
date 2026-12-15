"""Reconcile only C16-specific changes on top of the official 1.30 core.
Do not copy 1.29 gc.c/objint.c or change upstream collector policy.
Every transformation is anchored and fails closed when upstream drifts.
"""
import argparse
from pathlib import Path

TRANSFORMS = [
  [
    "py/gc.c",
    "(total_byte_len - GC_AREA_TABLE_OVERHEAD_BYTES) * MP_BITS_PER_BYTE",
    "((uint32_t)total_byte_len - GC_AREA_TABLE_OVERHEAD_BYTES) * MP_BITS_PER_BYTE",
    1
  ],
  [
    "py/gc.c",
    "end = (void *)((uintptr_t)end & (~(BYTES_PER_BLOCK - 1)));",
    "end = (void *)((uintptr_t)end & (~((uintptr_t)BYTES_PER_BLOCK - 1)));",
    2
  ],
  [
    "py/gc.c",
    "    gc_collect_root(ptrs + root_start / sizeof(void *), (root_end - root_start) / sizeof(void *));",
    "    // C16 far pointers can start on any two-byte boundary.\n    for (size_t off = root_start; off + sizeof(void *) <= root_end; off += 2) {\n        gc_collect_root((void **)((char *)ptrs + off), 1);\n    }",
    1
  ],
  [
    "py/gc.c",
    "for (size_t i = n_blocks * BYTES_PER_BLOCK / sizeof(void *); i > 0; i--, ptrs++) {",
    "// The upstream no-pointer fast path leaves n_blocks at zero.\n        // Guard against unsigned underflow before scanning overlapping C16 far pointers.\n        for (size_t i = n_blocks ? (n_blocks * BYTES_PER_BLOCK - sizeof(void *)) / 2 + 1 : 0;\n             i > 0; i--, ptrs = (void **)((char *)ptrs + 2)) {",
    1
  ],
  [
    "py/gc.c",
    "\nfound:\n",
    "\n;\n;\n;\n;\n;\n;\nfound:\n",
    1
  ],
  [
    "py/objint.c",
    "} u = {val};",
    "} u; u.f = val;",
    1
  ],
  [
    "py/objint.c",
    "mp_float_union_t u = {val};",
    "mp_float_union_t u; u.f = val;",
    1
  ],
  [
    "py/objint.c",
    "1U << MP_FLOAT_EXP_BITS",
    "1UL << MP_FLOAT_EXP_BITS",
    2
  ],
  [
    "py/objint.c",
    "1U << MP_FLOAT_SIGN_SHIFT_I32",
    "1UL << MP_FLOAT_SIGN_SHIFT_I32",
    1
  ],
  [
    "py/objint.c",
    "1U << MP_FLOAT_EXP_SHIFT_I32",
    "1UL << MP_FLOAT_EXP_SHIFT_I32",
    1
  ],
  [
    "py/objint.c",
    "8 * sizeof(uintptr_t) + MP_FLOAT_EXP_BIAS",
    "8UL * sizeof(uintptr_t) + MP_FLOAT_EXP_BIAS",
    2
  ]
]

def adapt(root):
    contents = {}
    for path, old, new, count in TRANSFORMS:
        if path not in contents:
            contents[path] = (root / path).read_text()
        source = contents[path]
        actual = source.count(old)
        if actual != count:
            raise RuntimeError(f"{path}: expected {count} C16 anchor(s), found {actual}: {old}")
        contents[path] = source.replace(old, new)
    for path, source in contents.items():
        (root / path).write_text(source)
        print("C16 compatibility:", path)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True, type=Path)
    adapt(parser.parse_args().source.resolve())
