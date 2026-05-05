from django.core.management.base import BaseCommand

from checkin.models import EventUser


class Command(BaseCommand):
    help = 'Insert sample users for local testing (idempotent by barcode_id).'

    def handle(self, *args, **options):
        samples = [
            {'barcode_id': '001', 'name': 'Rayyan', 'user_type': 'distributor'},
            {'barcode_id': '005', 'name': 'Aisha Khan', 'user_type': 'sales team'},
            {'barcode_id': 'KMR-1001', 'name': 'Aisha Khan', 'user_type': 'cross function'},
            {'barcode_id': 'KMR-1002', 'name': 'Rohan Malik', 'user_type': 'test'},
            {'barcode_id': 'KMR-1003', 'name': 'Sara Bhat', 'user_type': 'guest'},
        ]
        for row in samples:
            obj, created = EventUser.objects.update_or_create(
                barcode_id=row['barcode_id'],
                defaults={'name': row['name'], 'user_type': row['user_type']},
            )
            self.stdout.write(
                self.style.SUCCESS(
                    f"{'Created' if created else 'Updated'} {obj.barcode_id} — {obj.name}"
                )
            )
