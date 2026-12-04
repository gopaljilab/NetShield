# Capture feature mapping

The raw dataset dictionary is in `dataset/NUSW-NB15_features.csv`. The named train/test CSVs use revised column names. Flow direction is relative to the first observed packet. Missing a handshake, asymmetric routing, capture drops, segmentation offload, and timeout choices can alter measurements. The capture classifier uses only the seven rows marked **used**.

| Feature | Dataset definition | Live extraction method | Availability | Limitation |
|---|---|---|---|---|
| dur | Record total duration | Last minus first packet timestamp | Used | Single packet has zero duration. |
| proto | Transaction protocol | IP protocol or IPv6 next header | Displayed | Only supported transport headers are decoded. |
| service | http, ftp, smtp, ssh, dns, ftp-data ,irc  and (-) if not much used service | Excluded | Unused | Port alone does not identify an application. |
| state | Indicates to the state and its dependent protocol, e.g. ACC, CLO, CON, ECO, ECR, FIN, INT, MAS, PAR, REQ, RST, TST, TXD, URH, URN, and (-) (if not used state) | Excluded | Unused | Full Argus state and TTL category mapping unavailable. |
| spkts | Source to destination packet count | Directional packet count | Used | Zero for an unseen direction. Byte accounting follows the IP header. |
| dpkts | Destination to source packet count | Directional packet count | Used | Zero for an unseen direction. Byte accounting follows the IP header. |
| sbytes | Source to destination transaction bytes | Directional sum of IP lengths | Used | Zero for an unseen direction. Byte accounting follows the IP header. |
| dbytes | Destination to source transaction bytes | Directional sum of IP lengths | Used | Zero for an unseen direction. Byte accounting follows the IP header. |
| rate | Packets per second over the flow duration. | Excluded | Unused | Derivable from observed packets; excluded from the trained capture contract. |
| sttl | Source to destination time to live value | Directional first TTL or IPv6 hop limit | Used | Zero for an unseen direction. Byte accounting follows the IP header. |
| dttl | Destination to source time to live value | Directional first TTL or IPv6 hop limit | Used | Zero for an unseen direction. Byte accounting follows the IP header. |
| sload | Source bits per second | Excluded | Unused | Derivable from observed packets; excluded from the trained capture contract. |
| dload | Destination bits per second | Excluded | Unused | Derivable from observed packets; excluded from the trained capture contract. |
| sloss | Source packets retransmitted or dropped | Excluded | Unused | Duplicate sequences can indicate retransmission. They cannot establish original-path loss. |
| dloss | Destination packets retransmitted or dropped | Excluded | Unused | Duplicate sequences can indicate retransmission. They cannot establish original-path loss. |
| sinpkt | Source interpacket arrival time (ms). | Excluded | Unused | Dataset timing aggregation and timestamp precision can differ. |
| dinpkt | Destination interpacket arrival time (ms). | Excluded | Unused | Dataset timing aggregation and timestamp precision can differ. |
| sjit | Source jitter (mSec) | Excluded | Unused | Dataset timing aggregation and timestamp precision can differ. |
| djit | Destination jitter (mSec) | Excluded | Unused | Dataset timing aggregation and timestamp precision can differ. |
| swin | Source TCP window advertisement value | Excluded | Unused | Partial sessions, window scaling and missed handshakes can change values. |
| stcpb | Source TCP base sequence number | Excluded | Unused | Partial sessions, window scaling and missed handshakes can change values. |
| dtcpb | Destination TCP base sequence number | Excluded | Unused | Partial sessions, window scaling and missed handshakes can change values. |
| dwin | Destination TCP window advertisement value | Excluded | Unused | Partial sessions, window scaling and missed handshakes can change values. |
| tcprtt | TCP connection setup round-trip time, the sum of ’synack’ and ’ackdat’. | Excluded | Unused | Partial sessions, window scaling and missed handshakes can change values. |
| synack | TCP connection setup time, the time between the SYN and the SYN_ACK packets. | Excluded | Unused | Partial sessions, window scaling and missed handshakes can change values. |
| ackdat | TCP connection setup time, the time between the SYN_ACK and the ACK packets. | Excluded | Unused | Partial sessions, window scaling and missed handshakes can change values. |
| smean | Mean of the flow packet size transmitted by the src | Excluded | Unused | Derivable from observed packets; excluded from the trained capture contract. |
| dmean | Mean of the flow packet size transmitted by the dst | Excluded | Unused | Derivable from observed packets; excluded from the trained capture contract. |
| trans_depth | Represents the pipelined depth into the connection of http request/response transaction | Excluded | Unused | Requires application semantics. Capture stores no application payload. |
| response_body_len | Actual uncompressed content size of the data transferred from the server’s http service. | Excluded | Unused | Requires application semantics. Capture stores no application payload. |
| ct_srv_src | No. of connections that contain the same service (14) and source address (1) in 100 connections according to the last time (26). | Excluded | Unused | Port alone does not identify an application. |
| ct_state_ttl | No. for each state (6) according to specific range of values for source/destination time to live (10) (11). | Excluded | Unused | Full Argus state and TTL category mapping unavailable. |
| ct_dst_ltm | No. of connections of the same destination address (3) in 100 connections according to the last time (26). | Excluded | Unused | Requires compatible capture scope, flow termination and ordering over 100 flows. |
| ct_src_dport_ltm | No of connections of the same source address (1) and the destination port (4) in 100 connections according to the last time (26). | Excluded | Unused | Requires compatible capture scope, flow termination and ordering over 100 flows. |
| ct_dst_sport_ltm | No of connections of the same destination address (3) and the source port (2) in 100 connections according to the last time (26). | Excluded | Unused | Requires compatible capture scope, flow termination and ordering over 100 flows. |
| ct_dst_src_ltm | No of connections of the same source (1) and the destination (3) address in in 100 connections according to the last time (26). | Excluded | Unused | Requires compatible capture scope, flow termination and ordering over 100 flows. |
| is_ftp_login | If the ftp session is accessed by user and password then 1 else 0. | Excluded | Unused | Requires application semantics. Capture stores no application payload. |
| ct_ftp_cmd | No of flows that has a command in ftp session. | Excluded | Unused | Requires application semantics. Capture stores no application payload. |
| ct_flw_http_mthd | No. of flows that has methods such as Get and Post in http service. | Excluded | Unused | Requires application semantics. Capture stores no application payload. |
| ct_src_ltm | No. of connections of the same source address (1) in 100 connections according to the last time (26). | Excluded | Unused | Requires compatible capture scope, flow termination and ordering over 100 flows. |
| ct_srv_dst | No. of connections that contain the same service (14) and destination address (3) in 100 connections according to the last time (26). | Excluded | Unused | Port alone does not identify an application. |
| is_sm_ips_ports | If source (1) and destination (3)IP addresses equal and port numbers (2)(4)  equal then, this variable takes value 1 else 0 | Excluded | Unused | Derivable from observed packets; excluded from the trained capture contract. |
