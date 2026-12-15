# Cutting-edge PY86 development

The `development` branch tracks MicroPython's 1.30.0 preview series. It is not a release branch. `master` remains the qualified 1.29.0 DOS production line and retains its existing release process.

## Initial synchronization

- Stable fork parent: `f5c98cddb53da1effc94d57e877e84cf99192b53`
- Upstream parent: `52a96d352d6e8ff8a50bca72203e54b404bf6bbe` (December 12, 2026)
- 155 upstream commits merged into history. Retain all changes to included source paths; preserve existing removal of unrelated hardware ports and upstream workflows.
- The core declares MicroPython 1.30.0. All preview DOS binaries identify themselves as 1.30.0-preview.

## Preview build and validation

The dedicated development workflow builds from the exact branch revision, not the pinned production checkout. It constructs the existing C16 compatibility patch from the qualified 1.29.0 baseline in an isolated worktree and three-way applies it to a second worktree containing the preview source. Any conflicts are failures with diagnostics; they must be resolved explicitly before native testing. It does not apply the 1.29-only parser, custom GC scan-skip/root-batching or already-integrated upstream backports. The official upstream GC scan-table feature is explicitly enabled for this preview target.

A successful Open Watcom build and DOSBox regression will produce a temporary Actions artifact, never a GitHub release. Initial status: upstream merge complete; compilation and native regression pending. DOSBox validation does not replace Tandy/8086 hardware validation.

## Ongoing development

Merge upstream into development (not master), maintaining the DOS-only source-tree policy. Update compatibility changes for the preview as needed. Test the new GC on 24,000, 48,000 and 60,000 byte heaps, including pointer-bearing allocations, reallocations, repeated collection, JSON and raw buffers. Compare code size, heap overhead, throughput and collection time to the production branch. Promote individual qualified improvements or a future stable core only after explicit review. No automatic promotion or production release from development.
