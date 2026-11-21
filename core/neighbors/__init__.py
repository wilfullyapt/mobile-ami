"""AMI-family neighbors mesh client for mobile-ami.

Peer schema matches ArtificialModularIntelligence docs/NEIGHBORS_CONTRACT.md.
Do not fork peer_id/kind/capabilities fields.
"""

from .directory import InternetDirectory
from .fabric import (
    DEFAULT_MESH_PORT,
    MESH_MAGIC,
    Beacon,
    InMemoryMeshBus,
    LocalMeshFabric,
    decode_beacon,
    encode_beacon,
)
from .models import Peer, PeerKind, merge_peers
from .service import MeshClient

__all__ = [
    "Peer",
    "PeerKind",
    "merge_peers",
    "Beacon",
    "InMemoryMeshBus",
    "LocalMeshFabric",
    "encode_beacon",
    "decode_beacon",
    "MESH_MAGIC",
    "DEFAULT_MESH_PORT",
    "InternetDirectory",
    "MeshClient",
]
