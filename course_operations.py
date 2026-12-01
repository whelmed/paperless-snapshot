"""Persistent synthetic incident fixture for the course's local operations lab."""

import hashlib
import json
import os
import shutil
import sys
from pathlib import Path
from unittest import mock

from course_lab import ROOT
from course_lab import source_hashes

STATE = ROOT / "course_state"


def configure():
    for directory in ["data", "media/documents/originals", "media/documents/archive", "media/documents/thumbnails", "consume", "scratch"]:
        (STATE / directory).mkdir(parents=True, exist_ok=True)
    values = {
        "DJANGO_SETTINGS_MODULE": "paperless.settings",
        "PAPERLESS_SECRET_KEY": "synthetic-course-only-public-key",
        "PAPERLESS_DATA_DIR": str(STATE / "data"),
        "PAPERLESS_MEDIA_ROOT": str(STATE / "media"),
        "PAPERLESS_CONSUMPTION_DIR": str(STATE / "consume"),
        "PAPERLESS_SCRATCH_DIR": str(STATE / "scratch"),
        "PAPERLESS_DBENGINE": "sqlite",
        "PAPERLESS_CACHE_BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "PAPERLESS_CHANNELS_BACKEND": "channels.layers.InMemoryChannelLayer",
        "PAPERLESS_DISABLE_DBHANDLER": "true",
        "PAPERLESS_FILENAME_FORMAT": "{title}",
    }
    os.environ.update(values)
    sys.path.insert(0, str(ROOT / "src"))
    import django

    django.setup()


def initialize():
    from django.core.management import call_command

    from documents.models import Document
    from paperless_testing.samples import SIMPLE_DIGITAL_PDF
    from paperless_testing.samples import THUMBNAIL_WEBP

    call_command("migrate", interactive=False, verbosity=0)
    for title in ["alpha", "bravo", "charlie"]:
        payload = SIMPLE_DIGITAL_PDF.read_bytes() + title.encode()
        checksum = hashlib.sha256(payload).hexdigest()
        doc = Document.objects.create(
            title=title,
            content="Synthetic course fixture",
            mime_type="application/pdf",
            checksum=checksum,
        )
        Document.objects.filter(pk=doc.pk).update(
            filename=f"old-{title}.pdf",
            archive_filename=f"old-{title}.pdf",
            archive_checksum=checksum,
        )
        doc.refresh_from_db()
        doc.source_path.write_bytes(payload)
        doc.archive_path.write_bytes(payload)
        shutil.copyfile(THUMBNAIL_WEBP, doc.thumbnail_path)
    print("Initialized three synthetic documents in course_state.")


def inspect_state():
    from django.conf import settings

    from documents.models import Document

    documents = [
        {
            "id": d.pk,
            "title": d.title,
            "filename": d.filename,
            "archive_filename": d.archive_filename,
            "expected_checksum": d.checksum,
            "original_exists": d.source_path.is_file(),
            "archive_exists": d.archive_path.is_file(),
        }
        for d in Document.objects.order_by("pk")
    ]
    files = [
        {"path": str(p.relative_to(settings.MEDIA_ROOT)), "checksum": hashlib.sha256(p.read_bytes()).hexdigest()}
        for directory in [settings.ORIGINALS_DIR, settings.ARCHIVE_DIR]
        for p in sorted(directory.glob("*.pdf"))
    ]
    print(json.dumps({"documents": documents, "files": files}, indent=2))


def run_command(*, fault):
    from django.core.management import execute_from_command_line

    from documents.models import Document

    doc = Document.objects.get(title="bravo")
    archive_path = doc.archive_path
    new_source = doc.source_path.parent / "bravo.pdf"
    real_move = shutil.move

    def storage_outage(source, destination, *args, **kwargs):
        if Path(source) in {archive_path, new_source}:
            raise OSError("synthetic storage incident")
        return real_move(source, destination, *args, **kwargs)

    command = ["manage.py", "document_renamer", "--no-progress-bar", "--skip-checks"]
    if fault:
        with mock.patch("documents.signals.handlers.shutil.move", side_effect=storage_outage):
            execute_from_command_line(command)
    else:
        execute_from_command_line(command)


def main():
    step = sys.argv[1]
    if step == "preflight":
        expected = json.loads((ROOT / "course_snapshot.json").read_text())["candidate_hashes"]
        actual = source_hashes()
        print(json.dumps({"candidate_matches": actual == expected, "actual": actual}, indent=2))
        return 0 if actual == expected else 2
    if step == "init" and STATE.exists():
        print("course_state already exists. Inspect it or ask the trainer for a fresh snapshot.", file=sys.stderr)
        return 2
    if step != "init" and not (STATE / "data/db.sqlite3").is_file():
        print("Initialize the fixture with ops init first.", file=sys.stderr)
        return 2
    configure()
    if step == "init":
        initialize()
    elif step == "inspect":
        inspect_state()
    elif step == "check":
        from documents.sanity_checker import check_sanity

        messages = check_sanity()
        print(json.dumps(list(messages.iter_messages()), indent=2))
        return 1 if messages.has_error else 0
    elif step == "run":
        marker = STATE / "incident-used"
        if marker.exists():
            print("Incident already exercised. Inspect state, then choose a response.", file=sys.stderr)
            return 2
        marker.touch()
        run_command(fault=True)
    elif step == "retry":
        if not (STATE / "incident-used").exists():
            print("Run and inspect the incident before choosing a retry.", file=sys.stderr)
            return 2
        run_command(fault=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
