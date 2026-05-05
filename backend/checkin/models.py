from django.db import models


class EventUser(models.Model):
    """Participant row in the `users` table."""

    barcode_id = models.CharField(max_length=128, unique=True, db_index=True)
    name = models.CharField(max_length=255)
    user_type = models.CharField(max_length=64, db_column='type')

    class Meta:
        db_table = 'users'

    def save(self, *args, **kwargs):
        if self.barcode_id is not None:
            self.barcode_id = self.barcode_id.strip()
        if self.name is not None:
            self.name = self.name.strip()
        if self.user_type is not None:
            self.user_type = self.user_type.strip()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f'{self.name} ({self.barcode_id})'


class Scan(models.Model):
    """One successful check-in row in the `scans` table."""

    user = models.ForeignKey(
        EventUser,
        on_delete=models.CASCADE,
        related_name='scans',
        db_column='user_id',
    )
    barcode_id = models.CharField(max_length=128, db_index=True)
    scan_type = models.CharField(max_length=64, db_column='type')
    scanned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'scans'
        ordering = ['-scanned_at']

    def __str__(self) -> str:
        return f'Scan {self.barcode_id} @ {self.scanned_at}'
