// W5-R19 gate transport workaround (PREREG Amendment 2/3): make the read-only upstream
// `server.mjs` listen on a unix domain socket instead of TCP, so the gate proxy's
// upstream hop does not cross the host's throttled loopback TCP (~148 KB/s per conn).
// Loaded via `node --import scripts/upstream-uds.mjs server.mjs --port 0` with W5FOG_UDS set.
// Patches ONLY the listen call of the server process; no game-ui / server logic is changed.
import http from 'node:http';
import fs from 'node:fs';
const UDS = process.env.W5FOG_UDS;
if (UDS) {
  const origListen = http.Server.prototype.listen;
  http.Server.prototype.listen = function (...args) {
    const cb = args.find((a) => typeof a === 'function');
    const self = this;
    try { fs.rmSync(UDS, { force: true }); } catch (_) {}
    const onListen = () => {
      try { if (typeof self.address() === 'string') self.address = () => ({ address: '127.0.0.1', family: 'IPv4', port: 0 }); } catch (_) {}
      if (cb) cb();
    };
    return origListen.call(self, UDS, onListen);
  };
  process.env.W5FOG_UDS_ACTIVE = UDS;
}
