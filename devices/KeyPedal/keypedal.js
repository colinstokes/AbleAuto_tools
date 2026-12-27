// KeyPedal — Node for Max script
// Turns MIDI pedal input into macOS modifier keys (Cmd / Shift / Option / Ctrl)
// and optional key presses. Events are posted by a persistent JXA helper
// (osascript, built into macOS) using CoreGraphics CGEventPost.

const maxApi = require("max-api");
const { spawn } = require("child_process");

// ---------------------------------------------------------------- constants
const FLAG = { cmd: 0x100000, shift: 0x20000, opt: 0x80000, ctrl: 0x40000 };

// Must match the order of the "Key" live.menu items in the device.
const KEYS = [
  ["No key", -1],
  ["A", 0], ["B", 11], ["C", 8], ["D", 2], ["E", 14], ["F", 3], ["G", 5],
  ["H", 4], ["I", 34], ["J", 38], ["K", 40], ["L", 37], ["M", 46], ["N", 45],
  ["O", 31], ["P", 35], ["Q", 12], ["R", 15], ["S", 1], ["T", 17], ["U", 32],
  ["V", 9], ["W", 13], ["X", 7], ["Y", 16], ["Z", 6],
  ["0", 29], ["1", 18], ["2", 19], ["3", 20], ["4", 21], ["5", 23], ["6", 22],
  ["7", 26], ["8", 28], ["9", 25],
  ["Space", 49], ["Return", 36], ["Tab", 48], ["Esc", 53], ["Delete", 51],
  ["Left", 123], ["Right", 124], ["Up", 126], ["Down", 125],
  ["F1", 122], ["F2", 120], ["F3", 99], ["F4", 118], ["F5", 96], ["F6", 97],
  ["F7", 98], ["F8", 100], ["F9", 101], ["F10", 109], ["F11", 103], ["F12", 111],
];

// ------------------------------------------------------------ JXA helper
// Reads newline-separated commands on stdin:
//   set <flags>   set the held modifier state (bitmask of FLAG values)
//   down <kc> | up <kc> | tap <kc>   key events carrying current modifiers
// On EOF (device removed / Live quit) it releases everything and exits.
const HELPER = String.raw`
ObjC.import('Foundation');
ObjC.import('CoreGraphics');
ObjC.import('ApplicationServices');
var MODS = [[0x100000,55],[0x20000,56],[0x80000,58],[0x40000,59]];
var cur = 0, held = {};
var src = null;
try { src = $.CGEventSourceCreate(1); } catch (e) { src = null; }
function post(kc, down, flags, type) {
  var e = $.CGEventCreateKeyboardEvent(src, kc, down);
  if (type) $.CGEventSetType(e, type);
  $.CGEventSetFlags(e, flags);
  $.CGEventPost(0, e);
}
function setMods(m) {
  for (var i = 0; i < MODS.length; i++) {
    var bit = MODS[i][0], kc = MODS[i][1];
    var want = (m & bit) !== 0, was = (cur & bit) !== 0;
    if (want === was) continue;
    cur = want ? (cur | bit) : (cur & ~bit);
    post(kc, want, cur, 12); // 12 = kCGEventFlagsChanged
  }
}
function releaseAll() {
  for (var k in held) { if (held[k]) post(parseInt(k, 10), false, cur, 0); }
  held = {};
  setMods(0);
}
function handle(line) {
  var p = line.split(' '), n = parseInt(p[1], 10);
  try {
    if (p[0] === 'set') setMods(n);
    else if (p[0] === 'down') { post(n, true, cur, 0); held[n] = true; }
    else if (p[0] === 'up') { post(n, false, cur, 0); held[n] = false; }
    else if (p[0] === 'tap') { post(n, true, cur, 0); post(n, false, cur, 0); }
    else if (p[0] === 'release') releaseAll();
  } catch (e) { console.log('error ' + e); }
}
var trusted = false;
try {
  trusted = $.AXIsProcessTrusted();
  if (!trusted) {
    $.AXIsProcessTrustedWithOptions($.NSDictionary.dictionaryWithObjectForKey(
      $.NSNumber.numberWithBool(true), $('AXTrustedCheckOptionPrompt')));
  }
} catch (e) {}
console.log('trusted ' + (trusted ? 1 : 0));
var fh = $.NSFileHandle.fileHandleWithStandardInput, buf = '';
while (true) {
  var d = fh.availableData;
  if (!d || +d.length ===0) break;
  buf += $.NSString.alloc.initWithDataEncoding(d, 4).js;
  var i;
  while ((i = buf.indexOf('\n')) >= 0) {
    var line = buf.slice(0, i).trim(); buf = buf.slice(i + 1);
    if (line) handle(line);
  }
}
releaseAll();
'';
`;

let helper = null;
let helperRestarts = 0;
let shuttingDown = false;

function status(msg) { maxApi.outlet("status", msg); }

function startHelper() {
  if (process.platform !== "darwin") { status("KeyPedal: macOS only"); return; }
  helper = spawn("/usr/bin/osascript", ["-l", "JavaScript", "-e", HELPER], {
    stdio: ["pipe", "ignore", "pipe"],
  });
  let errBuf = "";
  helper.stderr.on("data", (chunk) => {
    errBuf += chunk.toString();
    let i;
    while ((i = errBuf.indexOf("\n")) >= 0) {
      const line = errBuf.slice(0, i).trim();
      errBuf = errBuf.slice(i + 1);
      if (line === "trusted 1") status("Ready");
      else if (line === "trusted 0")
        status("Grant Live Accessibility access (System Settings > Privacy), then reload");
      else if (line) status("Helper: " + line.slice(0, 80));
    }
  });
  helper.stdin.on("error", () => {});
  helper.on("exit", () => {
    helper = null;
    if (shuttingDown) return;
    if (helperRestarts++ < 5) setTimeout(startHelper, 500);
    else status("Helper stopped. Reload the device.");
  });
  lastFlags = 0;
}

function send(line) {
  if (helper && helper.stdin.writable) helper.stdin.write(line + "\n");
}

// ---------------------------------------------------------------- slots
function makeSlot(name, num, cmd, shift) {
  return {
    name, type: 0, num, mode: 0, invert: 0, key: 0,
    mods: { cmd, shift, opt: 0, ctrl: 0 },
    phys: false, active: false, keyHeld: -1,
  };
}
const slots = { a: makeSlot("A", 64, 1, 0), b: makeSlot("B", 65, 0, 1) };
let learning = null;
let lastFlags = 0;

function slotMask(s) {
  let m = 0;
  for (const k of Object.keys(FLAG)) if (s.mods[k]) m |= FLAG[k];
  return m;
}
function keyCode(s) { return (KEYS[s.key] || KEYS[0])[1]; }

function apply(extra = 0) {
  let m = extra;
  for (const s of Object.values(slots)) if (s.active) m |= slotMask(s);
  if (m !== lastFlags) { send("set " + m); lastFlags = m; }
  for (const [id, s] of Object.entries(slots)) maxApi.outlet(id + "_state", s.active ? 1 : 0);
}

function releaseSlot(s) {
  if (s.keyHeld >= 0) { send("up " + s.keyHeld); s.keyHeld = -1; }
  s.active = false;
}

function act(s, pressed) {
  const kc = keyCode(s);
  if (s.mode === 0) {            // Hold: mirror the pedal
    if (pressed) {
      s.active = true; apply();
      if (kc >= 0) { send("down " + kc); s.keyHeld = kc; }
    } else {
      releaseSlot(s); apply();
    }
  } else if (s.mode === 1) {     // Toggle: each press flips the modifiers
    if (!pressed) return;
    s.active = !s.active; apply();
    if (s.active && kc >= 0) send("tap " + kc);
  } else {                       // Tap: one-shot shortcut on press
    if (!pressed) return;
    apply(slotMask(s));
    if (kc >= 0) send("tap " + kc);
    apply();
  }
}

function onEvent(kind, num, pressed) {
  if (learning && (kind === 1 ? pressed : true)) {
    const id = learning; learning = null;
    maxApi.outlet(id + "_type", kind);
    maxApi.outlet(id + "_num", num);
    status(`Pedal ${slots[id].name} learned ${kind ? "Note" : "CC"} ${num}`);
    return;
  }
  for (const s of Object.values(slots)) {
    if (s.type !== kind || s.num !== num) continue;
    const p = s.invert ? !pressed : pressed;
    if (p === s.phys) continue;  // ignore repeated values (e.g. CC streams)
    s.phys = p;
    act(s, p);
  }
}

// ------------------------------------------------------------ MIDI parser
let runStatus = 0, data = [];
function onByte(b) {
  b = Math.round(Number(b));
  if (!(b >= 0 && b <= 255) || b >= 0xf8) return;      // realtime / junk
  if (b >= 0x80) { runStatus = b >= 0xf0 ? 0 : b; data = []; return; }
  if (!runStatus) return;
  data.push(b);
  const hi = runStatus & 0xf0;
  const need = hi === 0xc0 || hi === 0xd0 ? 1 : 2;
  if (data.length < need) return;
  const [d0, d1] = data; data = [];
  if (hi === 0xb0) onEvent(0, d0, d1 >= 64);
  else if (hi === 0x90) onEvent(1, d0, d1 > 0);
  else if (hi === 0x80) onEvent(1, d0, false);
}

// ---------------------------------------------------------------- handlers
maxApi.addHandler("midi", (...bytes) => bytes.forEach(onByte));

const truthy = (v) => v === undefined || v === "bang" || Number(v) !== 0;

for (const id of Object.keys(slots)) {
  const s = slots[id];
  maxApi.addHandler(id + "_type", (v) => { releaseSlot(s); s.phys = false; s.type = Number(v) | 0; apply(); });
  maxApi.addHandler(id + "_num", (v) => { releaseSlot(s); s.phys = false; s.num = Number(v) | 0; apply(); });
  maxApi.addHandler(id + "_mode", (v) => { releaseSlot(s); s.mode = Number(v) | 0; apply(); });
  maxApi.addHandler(id + "_invert", (v) => { s.invert = Number(v) | 0; });
  maxApi.addHandler(id + "_key", (v) => {
    if (s.keyHeld >= 0) { send("up " + s.keyHeld); s.keyHeld = -1; }
    s.key = Number(v) | 0;
  });
  for (const m of Object.keys(FLAG)) {
    maxApi.addHandler(`${id}_${m}`, (v) => { s.mods[m] = Number(v) | 0; apply(); });
  }
  maxApi.addHandler(id + "_learn", (v) => {
    if (!truthy(v)) return;
    learning = id;
    status(`Pedal ${s.name}: press the pedal to learn...`);
  });
}

maxApi.addHandler("panic", (v) => {
  if (!truthy(v)) return;
  for (const s of Object.values(slots)) { releaseSlot(s); s.phys = false; }
  send("release"); lastFlags = 0; apply();
  status("All keys released");
});

function shutdown() {
  if (shuttingDown) return;
  shuttingDown = true;
  send("release");
  if (helper) helper.stdin.end();
}
process.on("SIGTERM", () => { shutdown(); process.exit(0); });
process.on("SIGINT", () => { shutdown(); process.exit(0); });
process.on("exit", shutdown);

startHelper();
maxApi.outlet("ready");
