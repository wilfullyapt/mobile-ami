"""mobile-ami neighbors mesh — AMI contract parity (no hardware)."""

from __future__ import annotations

from core.neighbors import (
    MESH_MAGIC,
    Beacon,
    InMemoryMeshBus,
    InternetDirectory,
    LocalMeshFabric,
    MeshClient,
    Peer,
    PeerKind,
    decode_beacon,
    encode_beacon,
)


def test_beacon_codec_roundtrip():
    b = Beacon(
        peer_id="hand-1",
        display_name="Pocket",
        endpoint="ami-mesh://hand-1",
        capabilities=("mesh", "handheld"),
        ts=123.0,
    )
    raw = encode_beacon(b)
    assert MESH_MAGIC.encode() in raw
    back = decode_beacon(raw)
    assert back is not None
    assert back.peer_id == "hand-1"
    assert back.display_name == "Pocket"
    assert decode_beacon(b"not-json") is None
    assert decode_beacon(b'{"magic":"NOPE"}') is None


def test_local_mesh_discovers_peer():
    bus = InMemoryMeshBus()
    a = LocalMeshFabric(peer_id="a", display_name="A", bus=bus)
    b = LocalMeshFabric(peer_id="b", display_name="B", bus=bus, capabilities=("mesh", "hat"))
    a.announce()
    b.announce()
    seen = a.poll()
    assert any(p.peer_id == "b" for p in seen)
    assert all(p.peer_id != "a" for p in seen)


def test_mesh_client_merges_directory_static():
    bus = InMemoryMeshBus()
    fabric = LocalMeshFabric(peer_id="hand", display_name="Hand", bus=bus)
    other = LocalMeshFabric(peer_id="kiosk", display_name="Kiosk", bus=bus)
    other.announce()
    directory = InternetDirectory(
        static_peers=[
            Peer(
                peer_id="net-1",
                display_name="Cousin",
                kind=PeerKind.INTERNET,
                endpoint="https://ex/net-1",
                capabilities=("mesh",),
            )
        ]
    )
    client = MeshClient(fabric=fabric, directory=directory)
    client.sync()
    local = client.list_neighbors("local")
    internet = client.list_neighbors("internet")
    assert {p.peer_id for p in local} == {"kiosk"}
    assert {p.peer_id for p in internet} == {"net-1"}
    st = client.status()
    assert st["form"] == "mobile-ami"
    assert st["local_count"] == 1
    assert st["internet_count"] == 1


def test_peer_json_matches_ami_fields():
    p = Peer(
        peer_id="x",
        display_name="X",
        kind=PeerKind.LOCAL,
        endpoint="e",
        capabilities=("mesh", "voice"),
        last_seen=1.5,
    )
    d = p.to_dict()
    assert set(d) >= {"peer_id", "display_name", "kind", "endpoint", "capabilities", "last_seen"}
    assert Peer.from_dict(d).capabilities == ("mesh", "voice")
