"""Local AMI mesh fabric — same AMI-MESH1 beacon as desktop AMI."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Protocol, Tuple

from .models import Peer, PeerKind

MESH_MAGIC = "AMI-MESH1"
DEFAULT_MESH_PORT = 4177


@dataclass
class Beacon:
    peer_id: str
    display_name: str
    endpoint: str
    capabilities: Tuple[str, ...]
    ts: float = field(default_factory=time.time)

    def to_peer(self) -> Peer:
        return Peer(
            peer_id=self.peer_id,
            display_name=self.display_name,
            kind=PeerKind.LOCAL,
            endpoint=self.endpoint,
            capabilities=self.capabilities,
            last_seen=self.ts,
        )


class MeshBus(Protocol):
    def publish(self, beacon: Beacon) -> None: ...
    def collect(self, since: float) -> List[Beacon]: ...


class InMemoryMeshBus:
    def __init__(self) -> None:
        self._beacons: List[Beacon] = []

    def publish(self, beacon: Beacon) -> None:
        self._beacons.append(beacon)

    def collect(self, since: float) -> List[Beacon]:
        return [b for b in self._beacons if b.ts >= since]


def encode_beacon(beacon: Beacon) -> bytes:
    payload = {
        "magic": MESH_MAGIC,
        "peer_id": beacon.peer_id,
        "display_name": beacon.display_name,
        "endpoint": beacon.endpoint,
        "capabilities": list(beacon.capabilities),
        "ts": beacon.ts,
    }
    return json.dumps(payload, separators=(",", ":")).encode("utf-8")


def decode_beacon(data: bytes) -> Optional[Beacon]:
    try:
        payload = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    if not isinstance(payload, dict) or payload.get("magic") != MESH_MAGIC:
        return None
    try:
        caps = payload.get("capabilities") or []
        if isinstance(caps, str):
            caps = [c.strip() for c in caps.split(",") if c.strip()]
        return Beacon(
            peer_id=str(payload["peer_id"]),
            display_name=str(payload.get("display_name") or payload["peer_id"]),
            endpoint=str(payload.get("endpoint") or ""),
            capabilities=tuple(caps),
            ts=float(payload.get("ts") or time.time()),
        )
    except (KeyError, TypeError, ValueError):
        return None


class LocalMeshFabric:
    def __init__(
        self,
        *,
        peer_id: str,
        display_name: str,
        bus: MeshBus,
        capabilities: Tuple[str, ...] = ("mesh", "handheld"),
        endpoint: str = "",
    ) -> None:
        self.peer_id = peer_id
        self.display_name = display_name
        self.bus = bus
        self.capabilities = tuple(capabilities)
        self.endpoint = endpoint or f"ami-mesh://{peer_id}"
        self._last_poll = 0.0
        self._seen: Dict[str, Peer] = {}

    def set_display_name(self, name: str) -> None:
        self.display_name = name.strip() or self.display_name

    def announce(self) -> Beacon:
        beacon = Beacon(
            peer_id=self.peer_id,
            display_name=self.display_name,
            endpoint=self.endpoint,
            capabilities=self.capabilities,
            ts=time.time(),
        )
        self.bus.publish(beacon)
        return beacon

    def poll(self) -> List[Peer]:
        beacons = self.bus.collect(self._last_poll)
        self._last_poll = time.time()
        out: List[Peer] = []
        for b in beacons:
            if b.peer_id == self.peer_id:
                continue
            peer = b.to_peer()
            self._seen[peer.peer_id] = peer
            out.append(peer)
        return out

    def snapshot(self) -> List[Peer]:
        return list(self._seen.values())
