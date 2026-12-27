# Architecture

> Install: [INSTALL.md](INSTALL.md). User workflow: [USAGE.md](USAGE.md).

## Layer diagram
```
UI (PySide6)
  → MainWindow (orchestration)
    → JobManager (history)
      → Job (QThread) ──► operation function
                            ├─► FFmpeg subprocess (progress via pipe)
                            ├─► Demucs subprocess
                            └─► rights ledger (SQLite + Ed25519)
```

## Module map
| Package | Responsibility |
|---|---|
| `media/` | Probe, trim, mute, loudness, metadata (FFmpeg wrappers) |
| `audio/` | Stem separation (Demucs), audio replacement |
| `claims/` | CSV import → `Claim` dataclasses |
| `rights/` | Ed25519 signing, SQLite ledger, report export |
| `jobs/` | Job history + status records |
| `ui/` | Qt widgets, theme, thread workers |

## Design choices
- **Subprocess FFmpeg**, not ctypes — stable across versions/platforms; progress via `-progress pipe:1`.
- **Ed25519 signatures** — every rights record signed; export bundles the public key for offline verification.
- **QThread per job** — media work is blocking I/O; threads keep the UI responsive. Cancellation is passed into the FFmpeg/Demucs subprocess runners, which terminate the child process and remove incomplete output files when possible.
- **Dataclasses over Pydantic** — keeps dependency tree tiny.

## Data flow (one operation)
1. User clicks an operation button in `OperationsPanel`.
2. `MainWindow.run_operation` validates prerequisites, picks an output path.
3. `add_record(...)` writes an "operation started" entry to the rights ledger.
4. `_dispatch(...)` spawns a `Job` thread with a `progress_cb`.
5. Worker calls the operation function (`trim_keep_ranges`, etc.).
6. Function shells out to FFmpeg/Demucs, parses progress lines, emits signals.
7. On finish, ledger records the output, UI shows a completion dialog.

## Extending: add a new operation
1. Write the function in `media/` or `audio/`, accepting `progress_cb=None` kwarg.
2. Add a button in `OperationsPanel` emitting `operation_requested("my_op", {})`.
3. Handle `"my_op"` in `MainWindow.run_operation`: `add_record(...)`, then `_dispatch(label, lambda progress_cb=None: my_func(...), out_path)`.
