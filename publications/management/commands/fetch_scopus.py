import json
from django.core.management.base import BaseCommand, CommandError
from publications.models import Staff, Publication, Author

class Command(BaseCommand):
    help = "Import publications from a Scopus-like JSON file (stub)."

    def add_arguments(self, parser):
        parser.add_argument('--file', required=True, help='Path to JSON with records')

    def handle(self, *args, **opts):
        path = opts['file']
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception as e:
            raise CommandError(f"Failed to read {path}: {e}")

        count = 0
        for rec in data:
            staff_id = rec.get('staff_id')
            try:
                staff = Staff.objects.get(staff_id=staff_id)
            except Staff.DoesNotExist:
                self.stderr.write(f"Skipping: staff {staff_id} not found"); continue

            pub, created = Publication.objects.get_or_create(
                DOI=rec.get('DOI',''),
                defaults={
                    'staff':staff,
                    'publication_title':rec.get('title',''),
                    'publication_abstract':rec.get('abstract',''),
                    'journal':rec.get('journal',''),
                    'scopus_id':rec.get('scopus_id',''),
                    'orcid':rec.get('orcid',''),
                    'published_date':rec.get('published_date','2024-01-01')
                }
            )
            if created:
                for a in rec.get('authors', []):
                    Author.objects.create(publication=pub, author_name=a)
                count += 1

        self.stdout.write(self.style.SUCCESS(f"Imported {count} new publications."))
