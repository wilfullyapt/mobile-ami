"""Handheld mesh client façade."""

from __future__ import annotations

from typing import List, Literal, Optional

from .directory import InternetDirectory
from .fabric import LocalMeshFabric
from .models import Peer, PeerKind, merge_peers

Scope = Literal["local", "internet", "all"]


class MeshClient:
    """Announce on local mesh + optional internet directory."""

    def __init__(
        self,
        *,
        fabric: LocalMeshFabric,
        directory: Optional[InternetDirectory] = None,
    ) -> None:
        self.fabric = fabric
        self.directory = directory or InternetDirectory()

    def announce(self) -> Peer:
        self.fabric.announce()
        return Peer(
            peer_id=self.fabric.peer_id,
            display_name=self.fabric.display_name,
            kind=PeerKind.LOCAL,
            endpoint=self.fabric.endpoint,
            capabilities=self.fabric.capabilities,
        )

    def sync(self) -> List[Peer]:
        self.fabric.poll()
        return self.list_neighbors("all")

    def list_neighbors(self, scope: Scope = "all") -> List[Peer]:
        local = merge_peers(self.fabric.snapshot(), self.fabric.poll())
        internet: List[Peer] = []
        if self.directory.enabled:
            internet = list(self.directory.list_peers())
        if scope == "local":
            return local
        if scope == "internet":
            return internet
        return merge_peers(local, internet)

    def status(self) -> dict:
        peers = self.list_neighbors("all")
        return {
            "peer_id": self.fabric.peer_id,
            "display_name": self.fabric.display_name,
            "form": "mobile-ami",
            "local_mesh": True,
            "internet_directory": bool(self.directory.enabled),
            "local_count": len([p for p in peers if p.kind is PeerKind.LOCAL]),
            "internet_count": len([p for p in peers if p.kind is PeerKind.INTERNET]),
            "endpoint": self.fabric.endpoint,
            "capabilities": list(self.fabric.capabilities),
        }

    def register_directory(self) -> bool:
        if not self.directory.enabled:
            return False
        peer = self.announce()
        return self.directory.register(peer)
