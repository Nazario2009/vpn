from rest_framework import serializers
from .models import Node, Peer


class NodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Node
        fields = [
            'id',
            'name',
            'country',
            'city',
            'host',
            'endpoint_port',
            'public_key',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class PeerSerializer(serializers.ModelSerializer):
    node = NodeSerializer(read_only=True)

    class Meta:
        model = Peer
        fields = [
            'id',
            'name',
            'node',
            'public_key',
            'ip_address',
            'created_at',
            'is_active',
        ]
        read_only_fields = ['id', 'created_at', 'node']

class PeerCreateSerializer(serializers.ModelSerializer):
    node_id = serializers.PrimaryKeyRelatedField(
        queryset=Node.objects.filter(is_active=True),
        source='node',
        write_only=True
    )

    class Meta:
        model = Peer
        fields = [
            'id',
            'name',
            'node_id',
            'ip_address',
        ]
        read_only_fields = ['id']
