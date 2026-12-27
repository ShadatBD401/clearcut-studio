from __future__ import annotations
from pathlib import Path

from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QFileDialog, QHBoxLayout, QLabel, QMainWindow, QMessageBox,
    QProgressBar, QPushButton, QStackedWidget, QVBoxLayout, QWidget,
)

from clearcut.claims.model import Claim
from clearcut.config import APP_NAME, APP_VERSION
from clearcut.jobs.manager import JobManager, JobRecord, JobStatus
from clearcut.media.loudness import normalize
from clearcut.media.metadata import strip_own_metadata
from clearcut.media.probe import MediaInfo, probe
from clearcut.media.transcode import (
    mute_ranges, remux, trim_keep_ranges,
)
from clearcut.audio.separate import strip_music_keep_speech
from clearcut.audio.mix import replace_audio
from clearcut.rights.ledger import add_record
from clearcut.ui.claim_panel import ClaimPanel
from clearcut.ui.job_panel import JobPanel
from clearcut.ui.operations_panel import OperationsPanel
from clearcut.ui.rights_panel import RightsPanel
from clearcut.ui.sidebar import Sidebar
from clearcut.ui.theme import DEFAULT_THEME, build_qss, theme_dict
from clearcut.ui.timeline_widget import TimelineWidget
from clearcut.ui.waveform_widget import WaveformWidget, extract_envelope
from clearcut.ui.workers import Job


def _complement(claims: list[Claim], duration: float) -> list[tuple[float, float]]:
    """Return intervals *not* covered by any claim, in ascending order."""
    spans = sorted(
        (max(0.0, c.start), min(duration, c.end))
        for c in claims if c.end > 0 and c.start < duration
    )
    merged: list[tuple[float, float]] = []
    for s, e in spans:
        if merged and s <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    keep: list[tuple[float, float]] = []
    cursor = 0.0
    for s, e in merged:
        if s > cursor:
            keep.append((cursor, s))
        cursor = max(cursor, e)
    if cursor < duration:
        keep.append((cursor, duration))
    return keep


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} {APP_VERSION}")
        self.resize(1280, 800)

        self.media_path: str | None = None
        self.media_info: MediaInfo | None = None
        self.claims: list[Claim] = []
        self.project = "untitled"
        self._jobs = JobManager()
        self._active_jobs: list[Job] = []
        self._job_records: dict[Job, JobRecord] = {}
        self._close_when_idle = False

        self._build_menu()
        self._build_ui()
        self._apply_theme(DEFAULT_THEME)

    # ------- menu -------
    def _build_menu(self) -> None:
        m = self.menuBar()
        file_menu = m.addMenu("&File")
        open_act = QAction("&Open media…", self)
        open_act.setShortcut("Ctrl+O")
        open_act.triggered.connect(self.open_media)
        file_menu.addAction(open_act)
        quit_act = QAction("&Quit", self)
        quit_act.setShortcut("Ctrl+Q")
        quit_act.triggered.connect(self.close)
        file_menu.addAction(quit_act)

        help_menu = m.addMenu("&Help")
        about_act = QAction("&About", self)
        about_act.triggered.connect(self._about)
        help_menu.addAction(about_act)

    # ------- UI -------
    def _build_ui(self) -> None:
        root = QWidget()
        self.setCentralWidget(root)
        outer = QHBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self.sidebar = Sidebar()
        self.sidebar.page_selected.connect(self._goto_page)
        self.sidebar.theme_toggled.connect(self._toggle_theme)
        outer.addWidget(self.sidebar)

        right = QVBoxLayout()
        right.setContentsMargins(20, 16, 20, 12)
        right.setSpacing(12)

        # top bar
        top = QHBoxLayout()
        open_btn = QPushButton("Open video…")
        open_btn.setObjectName("Primary")
        open_btn.clicked.connect(self.open_media)
        top.addWidget(open_btn)
        self.info_label = QLabel("No file loaded")
        self.info_label.setObjectName("Muted")
        top.addWidget(self.info_label, 1)
        right.addLayout(top)

        # preview
        self.waveform = WaveformWidget()
        right.addWidget(self.waveform)
        self.timeline = TimelineWidget()
        self.timeline.playhead_moved.connect(self.waveform.set_playhead)
        right.addWidget(self.timeline)

        # pages
        self.stack = QStackedWidget()

        # page 0: source
        source = QWidget()
        sl = QVBoxLayout(source)
        sl.addWidget(QLabel(
            "Open a video that you own or are licensed to use. "
            "ClearCut never touches other people's content."
        ))
        sl.addStretch(1)
        self.stack.addWidget(source)

        self.claim_panel = ClaimPanel()
        self.claim_panel.claims_imported.connect(self.on_claims)
        self.stack.addWidget(self.claim_panel)

        self.operations_panel = OperationsPanel()
        self.operations_panel.operation_requested.connect(self.run_operation)
        self.stack.addWidget(self.operations_panel)

        self.rights_panel = RightsPanel(self.project)
        self.stack.addWidget(self.rights_panel)

        self.job_panel = JobPanel(self._jobs)
        self.job_panel.cancel_requested.connect(self._cancel_job)
        self.stack.addWidget(self.job_panel)

        right.addWidget(self.stack, 1)

        # bottom progress
        bottom = QHBoxLayout()
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        bottom.addWidget(self.progress, 1)
        self.status_label = QLabel("Ready")
        self.status_label.setObjectName("Muted")
        bottom.addWidget(self.status_label)
        right.addLayout(bottom)

        outer.addLayout(right, 1)
        self.statusBar().showMessage("Ready.")

    # ------- theme -------
    def _apply_theme(self, name: str) -> None:
        self.setStyleSheet(build_qss(theme_dict(name)))
        self._theme = name

    def _toggle_theme(self) -> None:
        self._apply_theme("light" if self._theme == "dark" else "dark")

    # ------- navigation -------
    def _goto_page(self, key: str) -> None:
        index = {"source": 0, "claims": 1, "operations": 2,
                 "rights": 3, "jobs": 4}[key]
        self.stack.setCurrentIndex(index)
        if key == "rights":
            self.rights_panel.refresh()
        if key == "jobs":
            self.job_panel.refresh()

    # ------- media -------
    def open_media(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Open media", "",
            "Media (*.mp4 *.mov *.mkv *.webm *.m4v *.mp3 *.wav *.flac)"
        )
        if not path:
            return
        try:
            info = probe(path)
        except Exception as e:
            QMessageBox.critical(self, "Probe failed", str(e))
            return
        if info.duration <= 0:
            QMessageBox.critical(self, "Invalid media",
                                 "Could not read duration.")
            return
        self.media_path = path
        self.media_info = info
        self.project = Path(path).stem
        self.info_label.setText(
            f"{Path(path).name} · {info.duration:.1f}s · "
            f"{info.width or '?'}×{info.height or '?'} {info.fps_label()}"
        )
        self.timeline.set_duration(info.duration)
        self.timeline.set_claims(self.claims)
        self.timeline.set_keep([])
        self.rights_panel.set_project(self.project)
        add_record(self.project, path, action="imported",
                   payload={"duration": info.duration,
                            "width": info.width, "height": info.height})

        # waveform (best-effort)
        try:
            env = extract_envelope(path, buckets=400)
            self.waveform.set_envelope(env, info.duration)
        except Exception:
            self.waveform.set_envelope(None, info.duration)

        self.statusBar().showMessage(f"Loaded {Path(path).name}")

    def on_claims(self, claims: list[Claim]) -> None:
        self.claims = claims
        self.timeline.set_claims(claims)
        for c in claims:
            add_record(self.project, c.title, action="claim_recorded",
                       payload={"start": c.start, "end": c.end,
                                "type": c.claim_type, "claimant": c.claimant})
        self.rights_panel.refresh()

    # ------- operations -------
    def run_operation(self, name: str, _meta: dict) -> None:
        if not self.media_path or not self.media_info:
            QMessageBox.warning(self, "No file", "Open a video first.")
            return
        info = self.media_info

        if name == "trim":
            if not self.claims:
                QMessageBox.warning(self, "No claims",
                                    "Import claims first — nothing to trim.")
                return
            out = self._save_as("-trimmed.mp4")
            if not out:
                return
            keep = _complement(self.claims, info.duration)
            self.timeline.set_keep(keep)
            add_record(self.project, self.media_path, action="trim",
                       payload={"keep": keep})
            self._dispatch(
                "Trim claimed segments",
                lambda progress_cb=None, cancel_cb=None: trim_keep_ranges(
                    self.media_path, out, keep, info, progress_cb, cancel_cb),
                out,
            )
        elif name == "mute":
            if not self.claims:
                QMessageBox.warning(self, "No claims", "Import claims first.")
                return
            out = self._save_as("-muted.mp4")
            if not out:
                return
            ranges = [(c.start, c.end) for c in self.claims]
            add_record(self.project, self.media_path, action="mute",
                       payload={"ranges": ranges})
            self._dispatch(
                "Mute claimed segments",
                lambda progress_cb=None, cancel_cb=None: mute_ranges(
                    self.media_path, out, ranges, info, progress_cb, cancel_cb),
                out,
            )
        elif name == "demucs":
            out = self._save_as("-music-stripped.mp4")
            if not out:
                return
            add_record(self.project, self.media_path,
                       action="stem_separation",
                       payload={"model": "htdemucs", "kept": "vocals"})
            self._dispatch(
                "Music separation",
                lambda progress_cb=None, cancel_cb=None: strip_music_keep_speech(
                    self.media_path, out, progress_cb, cancel_cb),
                out,
            )
        elif name == "replace_audio":
            audio = self.operations_panel.audio_path()
            if not audio:
                QMessageBox.warning(self, "No audio",
                                    "Choose an audio file to replace with.")
                return
            out = self._save_as("-replaced.mp4")
            if not out:
                return
            add_record(self.project, self.media_path, action="audio_replaced",
                       payload={"new_audio": audio,
                                "loop": self.operations_panel.loop()})
            self._dispatch(
                "Replace audio",
                lambda progress_cb=None, cancel_cb=None: replace_audio(
                    self.media_path, audio, out,
                    loop_audio=self.operations_panel.loop(), progress_cb=progress_cb,
                    cancel_cb=cancel_cb, duration=info.duration),
                out,
            )
        elif name == "loudness":
            out = self._save_as("-normalized.mp4")
            if not out:
                return
            add_record(self.project, self.media_path, action="loudness_norm",
                       payload={"target_lufs": -14.0})
            self._dispatch(
                "Loudness normalization",
                lambda progress_cb=None, cancel_cb=None: normalize(
                    self.media_path, out, progress_cb, cancel_cb),
                out,
            )
        elif name == "metadata":
            out = self._save_as("-clean-meta.mp4")
            if not out:
                return
            add_record(self.project, self.media_path,
                       action="metadata_scrub_own_file")
            self._dispatch(
                "Strip own metadata",
                lambda progress_cb=None, cancel_cb=None: strip_own_metadata(
                    self.media_path, out, progress_cb, cancel_cb),
                out,
            )
        elif name == "remux":
            out = self._save_as("-remux.mp4")
            if not out:
                return
            self._dispatch(
                "Fast remux",
                lambda progress_cb=None, cancel_cb=None: remux(
                    self.media_path, out, progress_cb, cancel_cb),
                out,
            )

    def _save_as(self, suffix: str) -> str | None:
        assert self.media_path is not None
        default = f"{Path(self.media_path).stem}{suffix}"
        path, _ = QFileDialog.getSaveFileName(
            self, "Save output", default, "Video (*.mp4)"
        )
        return path or None

    # ------- jobs -------
    def _dispatch(self, label: str, fn, out_path: str) -> None:
        rec = self._jobs.new(label, meta={"out": out_path})
        rec.status = JobStatus.RUNNING
        self.job_panel.refresh()

        # `fn` already accepts progress_cb as a keyword
        job = Job(fn)
        job.progress.connect(lambda v, r=rec: self._on_progress(r, v))
        job.finished_ok.connect(lambda _res, r=rec, o=out_path: self._on_done(r, o))
        job.failed.connect(lambda msg, r=rec: self._on_failed(r, msg))
        job.cancelled.connect(lambda r=rec: self._on_cancelled(r))
        job.finished.connect(lambda j=job: self._forget_job(j))
        self._active_jobs.append(job)
        self._job_records[job] = rec
        job.start()
        self.status_label.setText(f"Running: {label}")

    def _on_progress(self, rec, value: float) -> None:
        rec.progress = value
        rec.status = JobStatus.RUNNING
        self.progress.setValue(int(value * 100))
        self.job_panel.refresh()

    def _on_done(self, rec, out_path: str) -> None:
        rec.status = JobStatus.DONE
        rec.progress = 1.0
        rec.output = out_path
        self.status_label.setText(f"Done: {Path(out_path).name}")
        self.progress.setValue(100)
        self.job_panel.refresh()
        QMessageBox.information(self, "Done", f"Saved to:\n{out_path}")

    def _cancel_job(self, job_id: str) -> None:
        for job, record in self._job_records.items():
            if record.id == job_id and job.isRunning():
                job.cancel()
                self.status_label.setText(f"Cancelling: {record.label}")
                self.job_panel.refresh()
                return

    def _on_cancelled(self, rec) -> None:
        rec.status = JobStatus.CANCELLED
        rec.error = "Cancelled by user."
        self.status_label.setText(f"Cancelled: {rec.label}")
        self.job_panel.refresh()

    def _forget_job(self, job: Job) -> None:
        if job in self._active_jobs:
            self._active_jobs.remove(job)
        self._job_records.pop(job, None)
        if self._close_when_idle and not any(j.isRunning() for j in self._active_jobs):
            self._close_when_idle = False
            self.close()

    def _on_failed(self, rec, msg: str) -> None:
        rec.status = JobStatus.FAILED
        rec.error = msg
        self.job_panel.refresh()
        self.status_label.setText("Failed.")
        QMessageBox.critical(self, "Job failed", msg)

    # ------- misc -------
    def _about(self) -> None:
        QMessageBox.information(
            self, "About",
            f"{APP_NAME} {APP_VERSION}\n\n"
            "Prepare edits and rights records for video/audio YOU own or are authorized to use.\n\n"
            "Trim, mute, replace audio, or process stems to address claimed segments. "
            "Only the platform can release a claim; this tool does not bypass detection "
            "or remove other people's watermarks.",
        )

    def closeEvent(self, ev) -> None:
        running = [job for job in self._active_jobs if job.isRunning()]
        if running:
            answer = QMessageBox.question(
                self,
                "Cancel active media jobs?",
                "Media processing is still running. Cancel active jobs and exit? "
                "Incomplete output files will be removed where possible.",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if answer == QMessageBox.Yes:
                self._close_when_idle = True
                for job in running:
                    job.cancel()
                self.status_label.setText("Cancelling active jobs before exit…")
            ev.ignore()
            return
        ev.accept()
