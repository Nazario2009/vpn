from django.contrib import admin
from .models import Node, Peer


@admin.register(Node)
class NodeAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "country", "city", "host", "is_active", "created_at")
    list_filter = ("country", "is_active")
    search_fields = ("name", "country", "host")


@admin.register(Peer)
class PeerAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "user", "node", "ip_address", "public_key", "is_active", "created_at")
    list_filter = ("node", "is_active")
    search_fields = ("name", "ip_address", "public_key")
