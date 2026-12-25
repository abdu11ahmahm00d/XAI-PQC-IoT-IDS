"""Edge-IIoTset transport-artefact columns (T-054).

Per-flow counters, packet checksums, the capture's stream index, inter-packet
deltas and Modbus transaction identifiers. These describe how a capture was
segmented or serialised rather than what the traffic does, so a model that leans
on them is fingerprinting the capture scenario, not detecting attack behaviour.
Shared by `58_artefact_feature_audit.py` and `62_artefact_control.py`.
"""

DROP_ARTEFACT = [
    "tcp.ack", "tcp.ack_raw", "tcp.seq", "tcp.checksum", "icmp.checksum",
    "icmp.seq_le", "icmp.unused", "udp.stream", "udp.time_delta",
    "mbtcp.trans_id", "mbtcp.unit_id",
]
