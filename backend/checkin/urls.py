from django.urls import path

from .dashboard_views import DashboardStatsView
from .views import ScanCheckInView

urlpatterns = [
    path('scan/', ScanCheckInView.as_view(), name='scan-checkin'),
    path('dashboard/stats/', DashboardStatsView.as_view(), name='dashboard-stats'),
]
