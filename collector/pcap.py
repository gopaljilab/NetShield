"""Streaming classic PCAP decoding; retain header metadata only."""
import ipaddress
import struct


class Stream:
    def __init__(self):
        self.buffer = bytearray()
        self.endian = None
        self.link = None

    def feed(self, chunk):
        self.buffer.extend(chunk)
        if self.endian is None:
            if len(self.buffer) < 24:
                return
            formats = {b'\xd4\xc3\xb2\xa1': ('<', 1e6), b'\xa1\xb2\xc3\xd4': ('>', 1e6),
                       b'\x4d\x3c\xb2\xa1': ('<', 1e9), b'\xa1\xb2\x3c\x4d': ('>', 1e9)}
            if bytes(self.buffer[:4]) not in formats:
                raise ValueError("Unsupported capture stream")
            self.endian, self.scale = formats[bytes(self.buffer[:4])]
            self.link = struct.unpack_from(self.endian+'I', self.buffer, 20)[0] & 0xffff
            if self.link not in (0, 1, 12, 101, 108, 113, 276):
                raise ValueError(f"Unsupported link type {self.link}")
            del self.buffer[:24]
        while len(self.buffer) >= 16:
            sec, frac, size, wire = struct.unpack_from(self.endian+'IIII', self.buffer)
            if size > 262144 or size > wire:
                raise ValueError("Invalid PCAP record size")
            if len(self.buffer) < 16+size:
                return
            packet = bytes(self.buffer[16:16+size])
            del self.buffer[:16+size]
            yield sec + frac/self.scale, packet


def decode(data, link, ts, packet_type):
    offset = {0:4, 108:4, 12:0, 101:0, 113:16, 276:20, 1:14}[link]
    if link == 1:
        protocol = int.from_bytes(data[12:14], 'big')
        while protocol in (0x8100, 0x88a8) and len(data) >= offset+4:
            protocol = int.from_bytes(data[offset+2:offset+4], 'big')
            offset += 4
        if protocol not in (0x0800, 0x86dd):
            return
    ip = data[offset:]
    if len(ip) < 20:
        return
    if ip[0] >> 4 == 4:
        length = int.from_bytes(ip[2:4], 'big')
        h = (ip[0] & 15)*4
        if h < 20 or length < h or int.from_bytes(ip[6:8], 'big') & 0x3fff:
            return
        ttl, proto, src, dst = ip[8], ip[9], ip[12:16], ip[16:20]
    elif ip[0] >> 4 == 6 and len(ip) >= 40:
        length = 40 + int.from_bytes(ip[4:6], 'big')
        h, ttl, proto, src, dst = 40, ip[7], ip[6], ip[8:24], ip[24:40]
        while proto in (0, 43, 60):
            if len(ip) < h+2:
                return
            proto, h = ip[h], h + (ip[h+1]+1)*8
    else:
        return
    segment = ip[h:length]
    names = {1:"icmp", 58:"ipv6-icmp", 6:"tcp", 17:"udp"}
    if proto not in names or len(segment) < (20 if proto == 6 else 8):
        return
    sport, dport = struct.unpack_from('!HH', segment) if proto in (6,17) else (0,0)
    flags, seq, ack, win, payload = "", None, None, 0, 0
    if proto == 6:
        header = (segment[12] >> 4)*4
        if header < 20 or length-h < header:
            return
        seq, ack = struct.unpack_from('!II', segment, 4)
        win = int.from_bytes(segment[14:16], 'big')
        flags = ''.join(flag for bit,flag in ((1,'F'),(2,'S'),(4,'R'),(16,'.')) if segment[13]&bit)
        payload = length-h-header
    return packet_type(ts, str(ipaddress.ip_address(src)), sport, str(ipaddress.ip_address(dst)),
                       dport, names[proto], length, payload, ttl, flags, seq, win, ack)
