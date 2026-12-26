"""Sends commands to a running CS2 that was started with -netconport 29000 (the protocol of VConsole2), and prints the answers.
    python tools/cs2_console.py SECONDS "command" "wait 1.5" "command" ...      SECONDS = how long to listen after the last command"""
import socket, struct, sys, time
class Game:
    def __init__(self, port=29000): self.s = socket.create_connection(("127.0.0.1", port), 5); self.s.settimeout(.1); self.b = b""; self.version = b"\0\xd4"; self.hear(1)
    def hear(self, t):
        end = time.time() + t; out = []
        while time.time() < end:
            try: self.b += self.s.recv(1 << 20)
            except socket.timeout: pass
            while len(self.b) >= 12:
                n = struct.unpack(">I", self.b[6:10])[0]; assert n >= 12, self.b[:12]     # type 4, version 2, length 4, handle 2
                if len(self.b) < n: break
                p, self.b = self.b[:n], self.b[n:]
                if p[:4] == b"PRNT": self.version = p[4:6]; out.append(p[12 + 28:].split(b"\0")[0].decode("utf8", "replace"))
        return "".join(out)
    def send(self, c): d = c.encode() + b"\0"; self.s.sendall(b"CMND" + self.version + struct.pack(">IH", 12 + len(d), 0) + d)
if __name__ == "__main__":
    g = Game(); out = ""
    for c in sys.argv[2:]:
        if c.startswith("wait "): out += g.hear(float(c[5:])); continue
        g.send(c); out += g.hear(.15)
    sys.stdout.buffer.write((out + g.hear(float(sys.argv[1]))).encode())
