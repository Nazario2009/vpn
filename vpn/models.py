from django.db import models

from django.contrib.auth import get_user_model

User = get_user_model()


class Node(models.Model):
    """
    Сервер WireGuard в конкретной стране.
    """
    name = models.CharField(max_length=100, help_text="Название ноды (например, DE-1)")
    country = models.CharField(max_length=100, help_text="Страна (например, Germany)")
    city = models.CharField(max_length=100, blank=True, null=True)
    host = models.GenericIPAddressField(help_text="Публичный IP VPN-сервера")
    endpoint_port = models.PositiveIntegerField(default=51820)
    public_key = models.CharField(max_length=255, help_text="Публичный ключ WG-сервера")

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "VPN-нода"
        verbose_name_plural = "VPN-ноды"

    def __str__(self):
        return f"{self.name} ({self.country})"


class Peer(models.Model):
    """
    Клиент WireGuard, привязанный к конкретной ноде.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='vpn_peers'
    )
    node = models.ForeignKey(
        Node,
        on_delete=models.CASCADE,
        related_name='peers'
    )

    name = models.CharField(max_length=100, help_text="Имя клиента (например, iphone_ayzhana)")
    public_key = models.CharField(max_length=255)


    private_key = models.CharField(max_length=255, blank=True, null=True)
    ip_address = models.GenericIPAddressField(help_text="Внутренний IP в VPN-сети (10.x.x.x)")

    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "VPN-клиент"
        verbose_name_plural = "VPN-клиенты"
        # unique_together = ('node', 'ip_address')

    def __str__(self):
        return f"{self.name} @ {self.node}"
