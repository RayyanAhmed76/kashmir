from rest_framework import serializers


class ScanPayloadSerializer(serializers.Serializer):
    barcode_id = serializers.CharField(max_length=128, trim_whitespace=True)
    name = serializers.CharField(max_length=255, trim_whitespace=True)
