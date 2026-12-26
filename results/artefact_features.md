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
| binary_LightGBM | 0.3010 ± 0.0000 | 0.9032 ± 0.0100 | -0.6022 |
| binary_RandomForest | 0.3166 ± 0.0000 | 0.9132 ± 0.0124 | -0.5966 |
| multiclass_LightGBM | 0.0982 ± 0.0000 | 0.8156 ± 0.0032 | -0.7174 |
| multiclass_RandomForest | 0.1895 ± 0.0143 | 0.8092 ± 0.0032 | -0.6198 |

## Top TreeSHAP features after removal (LightGBM, seed 42)

**binary_LightGBM**: `tcp.len` (3.804), `tcp.flags` (0.622), `tcp.connection.rst` (0.523), `http.content_length` (0.449), `mqtt.hdrflags` (0.340), `tcp.flags.ack` (0.197), `http.response` (0.072), `mqtt.msgtype` (0.061), `tcp.connection.syn` (0.033), `tcp.connection.fin` (0.026)

**binary_RandomForest**: `http.request.method` (0.014), `http.content_length` (0.014)

**multiclass_LightGBM**: `tcp.flags` (0.236), `tcp.connection.syn` (0.211), `http.request.version` (0.209), `dns.qry.name.len` (0.205), `http.content_length` (0.204), `http.request.method` (0.176), `tcp.flags.ack` (0.172), `tcp.len` (0.146), `tcp.connection.fin` (0.139), `http.tls_port` (0.138)

**multiclass_RandomForest**: `dns.qry.name.len` (0.015), `tcp.connection.rst` (0.005), `tcp.connection.fin` (0.005), `http.request.method` (0.005), `tcp.len` (0.005), `dns.qry.qu` (0.004), `http.request.version` (0.004), `http.content_length` (0.004), `tcp.connection.syn` (0.004), `tcp.flags` (0.003)
