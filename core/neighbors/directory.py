"""Internet neighbors directory client — AMI HTTP v1."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import List, Optional, Sequence

from .models import Peer, PeerKind


def _as_internet(peer: Peer) -> Peer:
    if peer.kind is PeerKind.INTERNET:
        return peer
    return Peer(
        peer_id=peer.peer_id,
        display_name=peer.display_name,
        kind=PeerKind.INTERNET,
        endpoint=peer.endpoint,
        capabilities=peer.capabilities,
        last_seen=peer.last_seen,
    )


def peers_from_directory_payload(payload: object) -> List[Peer]:
    if isinstance(payload, dict):
        items = payload.get("peers") or []
    elif isinstance(payload, list):
        items = payload
    else:
        return []
    out: List[Peer] = []
    if not isinstance(items, list):
        return out
    for item in items:
        if not isinstance(item, dict):
            continue
        try:
            out.append(_as_internet(Peer.from_dict(item)))
        except (KeyError, TypeError, ValueError):
            continue
    return out


class InternetDirectory:
    def __init__(
        self,
        *,
        base_url: Optional[str] = None,
        token: Optional[str] = None,
        static_peers: Optional[Sequence[Peer]] = None,
        timeout: float = 5.0,
    ) -> None:
        self.base_url = (base_url or "").rstrip("/") or None
        self.token = token
        self._static = list(static_peers or [])
        self.timeout = float(timeout)

    @property
    def enabled(self) -> bool:
        return bool(self.base_url) or bool(self._static)

    def _headers(self) -> dict:
        headers = {"Accept": "application/json", "User-Agent": "amini-neighbors/1"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def list_peers(self) -> List[Peer]:
        if not self.enabled:
            return []
        peers: List[Peer] = [_as_internet(p) for p in self._static]
        if not self.base_url:
            return peers
        req = urllib.request.Request(
            f"{self.base_url}/v1/neighbors",
            headers=self._headers(),
            method="GET",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8")
                payload = json.loads(raw) if raw else {}
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError, OSError):
            return peers
        by_id = {p.peer_id: p for p in peers}
        for p in peers_from_directory_payload(payload):
            by_id[p.peer_id] = p
        return list(by_id.values())

    def register(self, peer: Peer) -> bool:
        if not self.base_url:
            return False
        body = json.dumps(_as_internet(peer).to_dict()).encode("utf-8")
        headers = self._headers()
        headers["Content-Type"] = "application/json"
        req = urllib.request.Request(
            f"{self.base_url}/v1/neighbors",
            data=body,
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return 200 <= getattr(resp, "status", 200) < 300
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError):
            return False
