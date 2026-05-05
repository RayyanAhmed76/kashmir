from django.db.models.functions import Lower, Trim
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import EventUser, Scan
from .serializers import ScanPayloadSerializer


class ScanCheckInView(APIView):
    """
    Accept barcode_id + name from the QR payload.
    - Unknown user -> 404-style error payload
    - Already scanned today -> validation error
    - OK -> create Scan and return welcome payload
    """

    authentication_classes = []
    permission_classes = []

    def post(self, request, *args, **kwargs):
        ser = ScanPayloadSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        barcode_id = ser.validated_data['barcode_id'].strip()
        name = ser.validated_data['name'].strip()

        # Match DB rows even if barcode_id was saved with accidental spaces (e.g. " 001 ").
        name_key = name.lower()
        user = (
            EventUser.objects.annotate(
                _bid=Trim('barcode_id'),
                _nm_key=Lower(Trim('name')),
            )
            .filter(_bid=barcode_id, _nm_key=name_key)
            .first()
        )
        if user is None:
            return Response(
                {
                    'ok': False,
                    'code': 'user_not_found',
                    'detail': 'No registered user matches this barcode and name.',
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        today = timezone.localdate()
        already = Scan.objects.filter(user=user, scanned_at__date=today).exists()
        if already:
            return Response(
                {
                    'ok': False,
                    'code': 'already_scanned_today',
                    'detail': 'This badge was already used today.',
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        scan = Scan.objects.create(
            user=user,
            barcode_id=user.barcode_id,
            scan_type=user.user_type,
        )

        return Response(
            {
                'ok': True,
                'name': user.name,
                'barcode_id': user.barcode_id,
                'type': user.user_type,
                'scanned_at': scan.scanned_at.isoformat(),
            },
            status=status.HTTP_201_CREATED,
        )
