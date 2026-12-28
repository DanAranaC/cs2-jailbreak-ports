// Saved games of the cartridges (their battery memory), in the save file that CS2 keeps for every addon. And base64, because a script has neither atob nor files.
const B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/", FROM64 = new Uint8Array(128); for(let i = 0; i < 64; i++) FROM64[B64.charCodeAt(i)] = i;
function fromBase64(text) {
  let n = text.length; while(n && text[n - 1] === "=") n--; const out = new Uint8Array(n * 3 >> 2); let at = 0, bits = 0, have = 0;
  for(let i = 0; i < n; i++) { bits = (bits << 6 | FROM64[text.charCodeAt(i)]) & 0xffffff; have += 6; if(have >= 8) { have -= 8; out[at++] = bits >> have; } } return out;
}
function toBase64(bytes) { let s = ""; for(let i = 0; i < bytes.length; i += 3) { const n = bytes[i] << 16 | (bytes[i + 1] ?? 0) << 8 | (bytes[i + 2] ?? 0); s += B64[n >> 18] + B64[n >> 12 & 63] + (i + 1 < bytes.length ? B64[n >> 6 & 63] : "") + (i + 2 < bytes.length ? B64[n & 63] : ""); } return s; }
/** most of a saved game is empty: runs of one byte become (count, byte), the rest (128 + count, bytes) */
function pack(b) { const out = []; for(let i = 0; i < b.length;) { let n = 1; while(n < 127 && i + n < b.length && b[i + n] === b[i]) n++; if(n > 2) { out.push(n, b[i]); i += n; continue; } const from = i; while(i < b.length && i - from < 127 && !(b[i] === b[i + 1] && b[i] === b[i + 2])) i++; out.push(128 + i - from); for(let k = from; k < i; k++) out.push(b[k]); } return out; }
function unpack(p, to) { let at = 0; for(let i = 0; i < p.length && at < to.length;) { const n = p[i++]; if(n < 128) { to.fill(p[i++], at, Math.min(to.length, at + n)); at += n; } else for(let k = 0; k < n - 128 && at < to.length; k++) to[at++] = p[i++]; } }

const FORMAT = "game boy color console 1", written = new Map();
function allSaves() { try { const d = JSON.parse(Instance.GetSaveData() || "{}"); return d.format === FORMAT && d.games ? d : { format: FORMAT, games: {} }; } catch { return { format: FORMAT, games: {} }; } }
const keyOf = rom => { let sum = 0; for(let i = 0; i < rom.bytes.length; i++) sum = (sum * 31 + rom.bytes[i]) | 0; return `${rom.head.title} ${(sum >>> 0).toString(16)}`; };
function load(key, sram) { const t = allSaves().games[key]; if(t) unpack(fromBase64(t), sram); written.set(key, toBase64(pack(sram))); }
/** writes only when something changed: every call goes to the disk */
function save(key, sram) { const t = toBase64(pack(sram)); if(written.get(key) === t) return false; const all = allSaves(); all.games[key] = t; Instance.SetSaveData(JSON.stringify(all)); written.set(key, t); return true; }
