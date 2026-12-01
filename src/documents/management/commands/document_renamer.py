from django.core.management import CommandError
from django.db.models.signals import post_save

from documents.management.commands.base import PaperlessCommand
from documents.models import Document
from documents.signals.handlers import CannotMoveFilesException


class Command(PaperlessCommand):
    help = "Rename all documents"

    supports_progress_bar = True
    supports_multiprocessing = False

    def handle(self, *args, **options):
        attempted = 0
        failed = 0
        for document in self.track(Document.objects.all(), description="Renaming..."):
            attempted += 1
            try:
                post_save.send(
                    Document,
                    instance=document,
                    created=False,
                    raise_on_error=True,
                )
            except CannotMoveFilesException as error:
                failed += 1
                self.stderr.write(str(error))

        summary = f"{attempted} attempted, {failed} failed."
        if failed:
            raise CommandError(summary)
        self.stdout.write(summary)
