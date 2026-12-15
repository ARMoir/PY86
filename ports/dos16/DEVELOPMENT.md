# Cutting-edge PY86 development

The `development` branch tracks MicroPython's 1.30.0 preview series. It is not a release branch. `master` remains the qualified 1.29.0 DOS production line and retains its existing release process.

## Initial synchronization

- Stable fork parent: `f5c98cddb53da1effc94d57e877e84cf99192b53`
- Upstream parent: `52a96d352d6e8ff8a50bca72203e54b404bf6bbe` (December 12, 2026)
- 155 upstream commits merged into history. Retain all changes to included source paths; preserve existing removal of unrelated hardware ports and upstream workflows.
- The core declares MicroPython 1.30.0. All preview DOS binaries identify themselves as 1.30.0-preview.

## Preview build and validation

The dedicated development workflow builds from the exact branch revision, not the pinned production checkout. It constructs the existing C16 compatibility patch from the qualified 1.29.0 baseline in an isolated worktree and three-way applies it to a second worktree containing the preview source. Any conflicts are failures with diagnostics; they must be resolved explicitly before native testing. It does not apply the 1.29-only parser, custom GC scan-skip/root-batching or already-integrated upstream backports. The official upstream GC scan-table feature is explicitly enabled for this preview target.

A successful Open Watcom build and DOSBox regression will produce a temporary Actions artifact, never a GitHub release. Initial successful preview compilation and DOSBox regression: [run 49655772408](https://github.com/ARMoir/PY86/actions/runs/49655772408). DOSBox validation does not replace Tandy/8086 hardware validation.

## Ongoing development

Merge upstream into development (not master), maintaining the DOS-only source-tree policy. Update compatibility changes for the preview as needed. Test the new GC on 24,000, 48,000 and 60,000 byte heaps, including pointer-bearing allocations, reallocations, repeated collection, JSON and raw buffers. Compare code size, heap overhead, throughput and collection time to the production branch. Promote individual qualified improvements or a future stable core only after explicit review. No automatic promotion or production release from development.

## Upstream-first implementation policy

The initial preview build (run 49655181949) reached compatibility application but reported conflicts only in gc.c and objint.c. The preview now explicitly reconciles these two files using the merged upstream source, rather than reintroducing old collector or float-classification implementations. The C16 adapter keeps two-byte-aligned far-pointer scanning (including root pointers), guards the zero-block scan case introduced by upstream, widens the new GC table sizing arithmetic to 32 bits to avoid 16-bit size_t overflow, and preserves the upstream subnormal/repr-B fixes with wide integer masks and Watcom-compatible union initialization.

| Feature | Preview decision |
| --- | --- |
| Data-aware garbage collection | Official upstream scan table only; no custom 512-byte side bitmap or root-batching patch. |
| JSON string serialization | Official upstream optimization, enabled; no old backport. |
| Runtime correctness fixes | Official upstream commits, not duplicated backports. |
| Map lookup cache | Existing upstream implementation, retained; not a fork-specific replacement. |
| ASCII QSTR cache, lazy hashing, fast VM decode | Not upstream equivalents; exclude legacy performance patches from preview baseline, keep historical 1.29 experiments. |
| Parser arena and geometric vstr growth | No legacy parser patch in preview; upstream geometric vstr growth available but not enabled until separately measured and 16-bit bounds verified. |
| DOS-specific JSON load, exit/open, REPL builtins, SHA256 word widths, C16 syntax | Retain port compatibility where no equivalent exists. |

The regression harness adds native 24/48/60 KB GC tests covering live object references, buffer growth and JSON, and current integer/string correctness fixes. Old patch files are retained solely for reproducing the pinned baseline. No production changes. New compilation and emulator validation are required before qualifying the preview.

## Experimental build tag

After a successful native build, DOSBox regression and artifact upload, CI updates the lightweight rolling Git tag `experimental` to the tested development commit (only if it is still the branch head). Failed or superseded builds cannot advance the tag. The downloadable binary is a SHA-labeled Actions artifact retained for 30 days, not a GitHub Release. The tag marks source; the binary is downloaded from the corresponding Actions run. It is intentionally outside the production `v0.*` tag namespace, and no production release or release-cleanup rules are changed. The preview banner remains `MicroPython 1.30.0-preview`.
