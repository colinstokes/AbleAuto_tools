// ModKeys — Node for Max script
// Two buttons (Cmd, Shift) -> held macOS modifier keys via a JXA helper.
const maxApi = require("max-api");
const { spawn } = require("child_process");

const FLAG = { cmd: 0x100000, shift: 0x20000 };
const state = { cmd: 0, shift: 0 };

const HELPER = String.raw`
ObjC.import('Foundation');
ObjC.import('ApplicationServices');
var NAMES = [[0x100000, 'command'], [0x20000, 'shift']];
var scripts = {}, cur = 0;
function mk(src) {
  var s = $.NSAppleScript.alloc.initWithSource(src);
  var err = Ref();
  if (!s.compileAndReturnError(err)) report(err);
  return s;
}
function report(err) {
  var msg = '?';
  try { msg = ObjC.unwrap(err[0].objectForKey('NSAppleScriptErrorMessage')) + ' (' +
          ObjC.unwrap(err[0].objectForKey('NSAppleScriptErrorNumber')) + ')'; } catch (e) {}
  console.log('error ' + msg);
}
function run(s) {
  var err = Ref();
  var r = s.executeAndReturnError(err);
  if (!r || r.isNil()) report(err);
}
for (var i = 0; i < NAMES.length; i++) {
  var n = NAMES[i][1];
  scripts[NAMES[i][0]] = {
    down: mk('tell application "System Events" to key down ' + n),
    up: mk('tell application "System Events" to key up ' + n)
  };
}
function setMods(m) {
  for (var i = 0; i < NAMES.length; i++) {
    var bit = NAMES[i][0];
    var want = (m & bit) !== 0, was = (cur & bit) !== 0;
    if (want === was) continue;
    cur = want ? (cur | bit) : (cur & ~bit);
    run(want ? scripts[bit].down : scripts[bit].up);
    console.log('state ' + cur);
  }
}
function handle(line) {
  var p = line.split(' ');
  if (p[0] === 'set') setMods(parseInt(p[1], 10));
  else if (p[0] === 'release') {
    for (var i = 0; i < NAMES.length; i++) run(scripts[NAMES[i][0]].up);
    cur = 0;
  }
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
handle('release');
'';
`;

let helper = null, restarts = 0, shuttingDown = false, lastFlags = 0;
const status = (m) => maxApi.outlet("status", m);

function startHelper() {
  if (process.platform !== "darwin") { status("macOS only"); return; }
  helper = spawn("/usr/bin/osascript", ["-l", "JavaScript", "-e", HELPER], {
    stdio: ["pipe", "ignore", "pipe"],
  });
  let buf = "";
  helper.stderr.on("data", (c) => {
    buf += c.toString();
    let i;
    while ((i = buf.indexOf("\n")) >= 0) {
      const line = buf.slice(0, i).trim(); buf = buf.slice(i + 1);
      if (line === "trusted 1") status("Ready");
      else if (line === "trusted 0") status("Allow Live: Privacy › Accessibility, reload");
      else if (line.startsWith("state ")) {
        const m = Number(line.slice(6));
        const on = [m & FLAG.cmd ? "Cmd" : "", m & FLAG.shift ? "Shift" : ""].filter(Boolean);
        status(on.length ? "Holding " + on.join(" + ") : "Ready");
      }
      else if (/-1743|not authori[sz]ed/i.test(line)) status("Allow: Privacy › Automation › System Events");
      else if (/-25211|-1719|not allowed assistive|1002/i.test(line)) status("Allow Live: Privacy › Accessibility");
      else if (line) status(line.slice(0, 70));
    }
  });
  helper.stdin.on("error", () => {});
  helper.on("exit", () => {
    helper = null;
    if (shuttingDown) return;
    if (restarts++ < 5) setTimeout(startHelper, 500);
    else status("Helper stopped. Reload the device.");
  });
  lastFlags = 0;
  apply();
}

function send(line) { if (helper && helper.stdin.writable) helper.stdin.write(line + "\n"); }

function apply() {
  let m = 0;
  for (const k of Object.keys(FLAG)) if (state[k]) m |= FLAG[k];
  if (m !== lastFlags) { send("set " + m); lastFlags = m; }
}

for (const k of Object.keys(FLAG)) {
  maxApi.addHandler(k, (v) => { state[k] = Number(v) ? 1 : 0; apply(); });
}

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
