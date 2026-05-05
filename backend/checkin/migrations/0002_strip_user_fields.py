from django.db import migrations


def strip_user_fields(apps, schema_editor):
    EventUser = apps.get_model('checkin', 'EventUser')
    for row in EventUser.objects.all():
        b = (row.barcode_id or '').strip()
        n = (row.name or '').strip()
        t = (row.user_type or '').strip()
        if row.barcode_id != b or row.name != n or row.user_type != t:
            row.barcode_id = b
            row.name = n
            row.user_type = t
            row.save(update_fields=['barcode_id', 'name', 'user_type'])


class Migration(migrations.Migration):
    dependencies = [
        ('checkin', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(strip_user_fields, migrations.RunPython.noop),
    ]
