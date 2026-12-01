"""Local course rehearsal, generated with AI assistance using synthetic documents."""

import hashlib
import shutil
from io import StringIO
from pathlib import Path
from unittest import mock

import pytest
from django.core.management import CommandError
from django.core.management import call_command
from django.db import DatabaseError
from django.test import override_settings

from documents.management.commands.document_renamer import Command
from documents.models import Document
from documents.sanity_checker import check_sanity
from paperless_testing.samples import SIMPLE_DIGITAL_PDF


def make_document(title, *, archive=False):
    payload = SIMPLE_DIGITAL_PDF.read_bytes() + title.encode()
    document = Document.objects.create(
        title=title,
        mime_type="application/pdf",
        checksum=hashlib.sha256(payload).hexdigest(),
    )
    Document.objects.filter(pk=document.pk).update(filename=f"old-{title}.pdf")
    document.refresh_from_db()
    document.source_path.write_bytes(payload)
    if archive:
        Document.objects.filter(pk=document.pk).update(
            archive_filename=f"old-{title}.pdf",
            archive_checksum=hashlib.sha256(payload).hexdigest(),
        )
        document.refresh_from_db()
        document.archive_path.write_bytes(payload)
    return document, payload


@pytest.mark.django_db
@override_settings(FILENAME_FORMAT="{title}")
def test_failed_batch_is_visible_to_caller(paperless_dirs):
    first, first_bytes = make_document("alpha")
    second, second_bytes = make_document("bravo")
    failed_path = second.source_path
    real_move = shutil.move

    def move_with_one_failure(source, destination, *args, **kwargs):
        if Path(source) == failed_path:
            raise OSError("rehearsal storage fault")
        return real_move(source, destination, *args, **kwargs)

    output = StringIO()
    with (
        mock.patch(
            "documents.signals.handlers.shutil.move",
            side_effect=move_with_one_failure,
        ),
        pytest.raises(CommandError, match="2 attempted, 1 failed"),
    ):
        call_command("document_renamer", no_progress_bar=True, stdout=output)

    first.refresh_from_db()
    second.refresh_from_db()
    assert first.filename == "alpha.pdf"
    assert first.source_path.read_bytes() == first_bytes
    assert second.filename == "old-bravo.pdf"
    assert second.source_path.read_bytes() == second_bytes
    assert output.getvalue() == ""


@pytest.mark.django_db
@override_settings(FILENAME_FORMAT="{title}")
def test_success_and_rerun_preserve_document_bytes(paperless_dirs):
    document, payload = make_document("alpha", archive=True)
    output = StringIO()
    call_command("document_renamer", no_progress_bar=True, stdout=output)
    document.refresh_from_db()
    assert document.filename == "alpha.pdf"
    assert document.archive_filename == "alpha.pdf"
    assert document.source_path.read_bytes() == payload
    assert document.archive_path.read_bytes() == payload
    assert output.getvalue() == "1 attempted, 0 failed.\n"

    call_command("document_renamer", no_progress_bar=True)
    document.refresh_from_db()
    assert document.source_path.read_bytes() == payload
    assert document.archive_path.read_bytes() == payload


@pytest.mark.django_db
@pytest.mark.parametrize("restore_fails", [False, True])
@override_settings(FILENAME_FORMAT="{title}")
def test_archive_failure_exposes_actual_recovery_state(paperless_dirs, restore_fails):
    document, payload = make_document("bravo", archive=True)
    old_source = document.source_path
    old_archive = document.archive_path
    new_source = old_source.parent / "bravo.pdf"
    real_move = shutil.move

    def fail_archive_and_optionally_restore(source, destination, *args, **kwargs):
        if Path(source) == old_archive:
            raise OSError("rehearsal archive fault")
        if restore_fails and Path(source) == new_source:
            raise OSError("rehearsal restoration fault")
        return real_move(source, destination, *args, **kwargs)

    with (
        mock.patch(
            "documents.signals.handlers.shutil.move",
            side_effect=fail_archive_and_optionally_restore,
        ),
        pytest.raises(CommandError, match="1 attempted, 1 failed"),
    ):
        call_command("document_renamer", no_progress_bar=True)

    document.refresh_from_db()
    assert document.filename == "old-bravo.pdf"
    assert document.archive_filename == "old-bravo.pdf"
    assert old_archive.read_bytes() == payload
    if restore_fails:
        assert not old_source.exists()
        assert new_source.read_bytes() == payload
        messages = dict(check_sanity().iter_messages())
        assert any(
            message["message"] == "Original of document does not exist."
            for message in messages[document.pk]
        )
        assert hashlib.sha256(new_source.read_bytes()).hexdigest() == document.checksum
    else:
        assert old_source.read_bytes() == payload
        assert not new_source.exists()

    call_command("document_renamer", no_progress_bar=True)
    document.refresh_from_db()
    assert document.filename == "bravo.pdf"
    assert document.archive_filename == "bravo.pdf"
    assert document.source_path.read_bytes() == payload
    assert document.archive_path.read_bytes() == payload


@pytest.mark.django_db
@override_settings(FILENAME_FORMAT="{title}")
def test_ordinary_save_keeps_existing_failure_behavior(paperless_dirs):
    document, payload = make_document("bravo")
    old_source = document.source_path
    with mock.patch(
        "documents.signals.handlers.shutil.move",
        side_effect=OSError("rehearsal storage fault"),
    ):
        document.save()

    document.refresh_from_db()
    assert document.filename == "old-bravo.pdf"
    assert old_source.read_bytes() == payload


@pytest.mark.django_db
@override_settings(FILENAME_FORMAT="{title}")
def test_database_failure_restores_bytes_and_reports_failure(paperless_dirs):
    document, payload = make_document("bravo", archive=True)
    old_source = document.source_path
    old_archive = document.archive_path
    with (
        mock.patch(
            "documents.signals.handlers.Document.global_objects.filter",
            side_effect=DatabaseError("rehearsal database fault"),
        ),
        pytest.raises(CommandError, match="1 attempted, 1 failed"),
    ):
        call_command("document_renamer", no_progress_bar=True)

    document.refresh_from_db()
    assert document.filename == "old-bravo.pdf"
    assert document.archive_filename == "old-bravo.pdf"
    assert old_source.read_bytes() == payload
    assert old_archive.read_bytes() == payload


@pytest.mark.django_db
@override_settings(FILENAME_FORMAT="{title}")
def test_command_line_failure_exits_nonzero(paperless_dirs):
    document, payload = make_document("bravo")
    errors = StringIO()
    command = Command(stderr=errors)
    with (
        mock.patch(
            "documents.signals.handlers.shutil.move",
            side_effect=OSError("rehearsal storage fault"),
        ),
        pytest.raises(SystemExit) as result,
    ):
        command.run_from_argv(
            ["manage.py", "document_renamer", "--no-progress-bar", "--skip-checks"],
        )
    assert result.value.code == 1
    assert f"Document {document.pk}: rename failed" in errors.getvalue()
    assert "verify file and database state" in errors.getvalue()
    assert "1 attempted, 1 failed" in errors.getvalue()
    assert document.source_path.read_bytes() == payload


@pytest.mark.django_db
def test_empty_collection_has_zero_attempts(paperless_dirs):
    output = StringIO()
    call_command("document_renamer", no_progress_bar=True, stdout=output)
    assert output.getvalue() == "0 attempted, 0 failed.\n"


@pytest.mark.django_db
@override_settings(FILENAME_FORMAT="{title}")
def test_rehearsal_limitation_already_named_missing_file(paperless_dirs):
    document, _ = make_document("alpha")
    document.source_path.unlink()
    Document.objects.filter(pk=document.pk).update(filename="alpha.pdf")
    document.refresh_from_db()
    assert not document.source_path.exists()

    output = StringIO()
    call_command("document_renamer", no_progress_bar=True, stdout=output)

    document.refresh_from_db()
    assert not document.source_path.exists()
    assert output.getvalue() == "1 attempted, 0 failed.\n"
    messages = dict(check_sanity().iter_messages())
    assert any(
        message["message"] == "Original of document does not exist."
        for message in messages[document.pk]
    )
