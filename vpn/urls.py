from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import NodeViewSet, PeerViewSet, DashboardView

router = DefaultRouter()
router.register(r'nodes', NodeViewSet, basename='node')
router.register(r'peers', PeerViewSet, basename='peer')

urlpatterns = [
    path('', DashboardView.as_view(), name='vpn-dashboard'),
    path('api/', include(router.urls)),
]

