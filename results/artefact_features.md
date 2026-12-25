# Edge-IIoTset transport-artefact audit and artefact-free rerun

Dropped 11 of 42 features (31 remain): `tcp.ack`, `tcp.ack_raw`, `tcp.seq`, `tcp.checksum`, `icmp.checksum`, `icmp.seq_le`, `icmp.unused`, `udp.stream`, `udp.time_delta`, `mbtcp.trans_id`, `mbtcp.unit_id`.

## Single-feature separation

| Feature | AUC vs binary | Separation | Distinct values |
|---|---:|---:|---:|
| `tcp.ack` | 0.4719 | 0.5281 | 27929 |
| `tcp.ack_raw` | 0.3843 | 0.6157 | 94716 |
| `tcp.seq` | 0.3370 | 0.6630 | 18199 |
| `tcp.checksum` | 0.3811 | 0.6189 | 55513 |
| `icmp.checksum` | 0.5553 | 0.5553 | 13187 |
| `icmp.seq_le` | 0.5590 | 0.5590 | 13824 |
| `icmp.unused` | — | — | 1 |
| `udp.stream` | 0.5539 | 0.5539 | 14492 |
| `udp.time_delta` | 0.5006 | 0.5006 | 39 |
| `mbtcp.trans_id` | — | — | 1 |
| `mbtcp.unit_id` | — | — | 1 |

## Eight-seed rerun (same seeds, new grouped splits)

| Task / model | Macro-F1 artefact-free | Macro-F1 with artefacts | Delta |
|---|---:|---:|---:|
| binary_LightGBM | 0.4476 ± 0.0390 | 0.9106 ± 0.0021 | -0.4630 |
| binary_RandomForest | 0.4571 ± 0.0266 | 0.9343 ± 0.0017 | -0.4772 |
| multiclass_LightGBM | 0.1939 ± 0.0321 | 0.8488 ± 0.0018 | -0.6549 |
| multiclass_RandomForest | 0.1782 ± 0.0210 | 0.8704 ± 0.0025 | -0.6922 |

## Top TreeSHAP features after removal (LightGBM, seed 42)

**binary_LightGBM**: `tcp.len` (1.683), `tcp.connection.rst` (0.576), `tcp.flags` (0.540), `http.content_length` (0.386), `mqtt.hdrflags` (0.362), `http.response` (0.167), `tcp.flags.ack` (0.164), `mqtt.msgtype` (0.069), `tcp.connection.syn` (0.032), `tcp.connection.synack` (0.018)

**binary_RandomForest**: `http.request.method` (0.015), `http.content_length` (0.015)

**multiclass_LightGBM**: `dns.qry.name.len` (0.217), `tcp.connection.syn` (0.193), `dns.qry.qu` (0.193), `tcp.connection.synack` (0.187), `http.request.method` (0.186), `tcp.flags` (0.180), `http.tls_port` (0.174), `tcp.flags.ack` (0.170), `tcp.connection.fin` (0.146), `tcp.len` (0.142)

**multiclass_RandomForest**: `dns.qry.name.len` (0.010), `tcp.connection.fin` (0.008), `dns.qry.qu` (0.007), `http.request.method` (0.006), `tcp.connection.synack` (0.004), `tcp.len` (0.004), `http.request.version` (0.004), `tcp.flags.ack` (0.004), `http.content_length` (0.004), `tcp.connection.rst` (0.003)
