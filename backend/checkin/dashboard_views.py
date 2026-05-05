from datetime import datetime

from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Scan
from .scan_types import DASHBOARD_LABELS, DASHBOARD_TYPE_ORDER, bucket_for_scan_type


class DashboardStatsView(APIView):
    """
    Today's scans: total count and breakdown into exactly four categories
    (distributor, sales team, cross function, test). Every scan is assigned to one bucket.
    """

    authentication_classes = []
    permission_classes = []

    def get(self, request, *args, **kwargs):
        date_str = request.query_params.get('date')
        if date_str:
            try:
                target = datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                return Response(
                    {'detail': 'Invalid date. Use YYYY-MM-DD.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        else:
            target = timezone.localdate()

        scans = Scan.objects.filter(scanned_at__date=target)
        by_type = {k: 0 for k in DASHBOARD_TYPE_ORDER}
        for scan in scans.iterator(chunk_size=500):
            bucket = bucket_for_scan_type(scan.scan_type)
            by_type[bucket] += 1

        total = sum(by_type.values())
        labels = {k: DASHBOARD_LABELS[k] for k in DASHBOARD_TYPE_ORDER}

        return Response(
            {
                'date': target.isoformat(),
                'total': total,
                'by_type': by_type,
                'labels': labels,
            }
        )
