from django.core.management.base import BaseCommand
from publications.models import Staff, Publication, Author

class Command(BaseCommand):
    help = "Create a demo publication if not present (idempotent)."

    def handle(self, *args, **opts):
        try:
            staff = Staff.objects.get(staff_id='MAHE001')
        except Staff.DoesNotExist:
            self.stdout.write(self.style.WARNING('Run bootstrap_roles first.'))
            return
        pub, created = Publication.objects.get_or_create(
            DOI='10.1000/xyz123',
            defaults={
                'staff': staff,
                'publication_title': 'A Study on Something',
                'publication_abstract': 'Abstract text...',
                'journal': 'Journal of Stuff',
                'quartile': 'Q2',
                'is_indexed_in_WOS': True,
                'is_indexed_in_scopus': True,
                'is_indexed_in_SCIE': True,
            }
        )
        if created:
            Author.objects.create(publication=pub, author_name='Alice Faculty', is_first_author=True, is_corresponding_author=True)
            Author.objects.create(publication=pub, author_name='Bob Coauthor')
            self.stdout.write(self.style.SUCCESS('Demo data created.'))
        else:
            self.stdout.write('Demo data already present.')
