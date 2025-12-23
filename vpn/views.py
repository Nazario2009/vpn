from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import Node, Peer
from .serializers import NodeSerializer, PeerSerializer, PeerCreateSerializer
from django.views.generic import TemplateView
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
import os
import platform

@method_decorator(ensure_csrf_cookie, name='dispatch')
class DashboardView(TemplateView):
    template_name = "vpn_dashboard.html"

def build_config_for_peer(peer):
    """
    Собирает текст WireGuard-конфига для конкретного peer.
    """
    node = peer.node
    private_key = peer.private_key or "<PUT_YOUR_PRIVATE_KEY_HERE>"

    config = f"""[Interface]
PrivateKey = {private_key}
Address = {peer.ip_address}/32
DNS = 1.1.1.1

[Peer]
PublicKey = {node.public_key}
AllowedIPs = 0.0.0.0/0, ::/0
Endpoint = {node.host}:{node.endpoint_port}
PersistentKeepalive = 25
"""
    return config


class NodeViewSet(viewsets.ModelViewSet):
    """
    CRUD для VPN-нод (серверов).
    """
    queryset = Node.objects.all().order_by('-created_at')
    serializer_class = NodeSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        active = self.request.query_params.get('active')
        if active is not None:
            if active.lower() in ['1', 'true', 'yes']:
                qs = qs.filter(is_active=True)
        return qs

    def get_permissions(self):
        # Разрешаем публичный доступ только для списка нод (выбор страны на дашборде)
        if getattr(self, 'action', None) == 'list':
            return [AllowAny()]
        return [permission() for permission in self.permission_classes]


from django.shortcuts import get_object_or_404
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import Node, Peer
from .serializers import NodeSerializer, PeerSerializer, PeerCreateSerializer
from .wireguard import generate_keys, add_peer, remove_peer


class PeerViewSet(viewsets.ModelViewSet):
    """
    Управление клиентами (peers).
    """
    queryset = Peer.objects.select_related('node').all().order_by('-created_at')
    permission_classes = [IsAuthenticated]
    DEV_MODE = os.getenv("DEV_MODE", "").lower() in ("1", "true", "yes") or platform.system() == "Windows"
    if DEV_MODE:
        # В DEV отключаем аутентификацию целиком, чтобы избежать CSRF/сессий
        authentication_classes = []

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return PeerCreateSerializer
        return PeerSerializer

    def get_permissions(self):
        if self.DEV_MODE and self.action in ['create', 'config', 'switch', 'retrieve', 'list']:
            return [AllowAny()]
        return [permission() for permission in self.permission_classes]

    # Не переопределяем get_authenticators, т.к. self.action ещё не задан на этом этапе хуйсос 

    def perform_create(self, serializer):
        # 1. генерируем ключи
        private_key, public_key = generate_keys()

        # 2. достаём node и ip
        node = serializer.validated_data['node']
        ip_address = serializer.validated_data['ip_address']
        allowed_ip = f"{ip_address}/32"

        # 3. добавляем peer в WireGuard
        add_peer(public_key, allowed_ip)

        # 4. сохраняем в БД
        req_user = None
        try:
            if hasattr(self.request, "user") and getattr(self.request.user, "is_authenticated", False):
                req_user = self.request.user
        except Exception:
            req_user = None

        serializer.save(
            user=req_user,
            private_key=private_key,
            public_key=public_key,
        )

    def perform_destroy(self, instance):
        try:
            if instance.public_key:
                remove_peer(instance.public_key)
        except Exception as e:
            print("Error removing peer from WireGuard:", e)
        instance.delete()

    @action(detail=True, methods=['get'])
    def config(self, request, pk=None):
        """
        GET /api/peers/{id}/config/
        Вернёт WireGuard-конфиг для этого клиента.
        """
        peer = self.get_object()
        config = build_config_for_peer(peer)
        return Response(
            {
                "peer_id": peer.id,
                "node": peer.node.name,
                "config": config,
            },
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=['post'])
    def switch(self, request, pk=None):

        peer = self.get_object()

        node_id = request.data.get("node_id")
        if not node_id:
            return Response(
                {"detail": "node_id is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        new_node = get_object_or_404(Node, id=node_id, is_active=True)

        new_ip = request.data.get("ip_address")
        if new_ip:
            peer.ip_address = new_ip

        peer.node = new_node
        peer.save()

        config = build_config_for_peer(peer)
        return Response(
            {
                "peer_id": peer.id,
                "node": peer.node.name,
                "config": config,
            },
            status=status.HTTP_200_OK
        )