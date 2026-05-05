"""
Load EventUser rows from output_with_barcodes.xlsx (four sheets).

Sheet → stored `type` (matches dashboard mapping in scan_types.py):
  Dist.List      → distributor
  Sales team     → sales_team
  cross function → cross_function
  test           → test
"""

from __future__ import annotations

import re
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from checkin.models import EventUser

try:
    import openpyxl
except ImportError as e:  # pragma: no cover
    raise CommandError(
        'openpyxl is required. Install with: pip install openpyxl'
    ) from e

# (exact workbook sheet name, EventUser.user_type value)
SHEET_USER_TYPES: tuple[tuple[str, str], ...] = (
    ('Dist.List', 'distributor'),
    ('Sales team', 'sales_team'),
    ('cross function', 'cross_function'),
    ('test', 'test'),
)


def _norm_header(value) -> str:
    s = str(value or '').strip().lower()
    s = re.sub(r'\s+', '_', s)
    return s


def _find_columns(header_row: tuple) -> tuple[int, int]:
    """Return (name_col_idx, barcode_col_idx) from first row values."""
    headers = [_norm_header(v) for v in header_row]
    try:
        name_i = next(i for i, h in enumerate(headers) if h == 'name')
    except StopIteration as err:
        raise CommandError(f'No "Name" column in header row: {header_row!r}') from err
    barcode_i = None
    for i, h in enumerate(headers):
        if 'barcode' in h:
            barcode_i = i
            break
    if barcode_i is None:
        raise CommandError(f'No Barcode column in header row: {header_row!r}')
    return name_i, barcode_i


def _cell_str(value) -> str:
    if value is None:
        return ''
    if isinstance(value, float) and value == int(value):
        return str(int(value))
    s = str(value).strip()
    return s


class Command(BaseCommand):
    help = (
        'Import users from the Kashmir barcodes workbook '
        '(Name + Barcode columns; one user_type per sheet).'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            'xlsx',
            nargs='?',
            type=str,
            default=r'c:\Users\Administrator\Desktop\barcodes\output_with_barcodes.xlsx',
            help='Path to output_with_barcodes.xlsx',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Parse and report counts without writing to the database.',
        )

    def handle(self, *args, **options):
        path = Path(options['xlsx'])
        if not path.is_file():
            raise CommandError(f'File not found: {path}')

        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        dry = options['dry_run']

        total_created = 0
        total_updated = 0
        total_skipped = 0

        for sheet_name, user_type in SHEET_USER_TYPES:
            if sheet_name not in wb.sheetnames:
                raise CommandError(
                    f'Missing sheet {sheet_name!r}. Found: {wb.sheetnames!r}'
                )
            ws = wb[sheet_name]
            rows = ws.iter_rows(values_only=True)
            try:
                header = next(rows)
            except StopIteration:
                self.stdout.write(self.style.WARNING(f'{sheet_name}: empty sheet'))
                continue
            name_i, barcode_i = _find_columns(tuple(header))

            sheet_created = 0
            sheet_updated = 0
            sheet_skipped = 0

            for row in rows:
                if row is None or all(c is None or str(c).strip() == '' for c in row):
                    continue
                name = _cell_str(row[name_i] if name_i < len(row) else '')
                barcode = _cell_str(row[barcode_i] if barcode_i < len(row) else '')
                if not barcode and not name:
                    sheet_skipped += 1
                    continue
                if not barcode or not name:
                    self.stdout.write(
                        self.style.WARNING(
                            f'{sheet_name}: skip incomplete row {row!r}'
                        )
                    )
                    sheet_skipped += 1
                    continue

                if dry:
                    sheet_created += 1
                    continue

                obj, created = EventUser.objects.update_or_create(
                    barcode_id=barcode,
                    defaults={'name': name, 'user_type': user_type},
                )
                if created:
                    sheet_created += 1
                else:
                    sheet_updated += 1

            self.stdout.write(
                f'{sheet_name} ({user_type}): '
                f'created={sheet_created}, updated={sheet_updated}, skipped={sheet_skipped}'
                + (' [dry-run]' if dry else '')
            )
            total_created += sheet_created
            total_updated += sheet_updated
            total_skipped += sheet_skipped

        wb.close()

        if dry:
            self.stdout.write(
                self.style.SUCCESS(
                    f'Dry-run finished (rows that would be written): {total_created}'
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    f'Done. created={total_created}, updated={total_updated}, skipped={total_skipped}'
                )
            )
