# KeyPedal — MIDI pedal → macOS modifier keys (Max for Live)

## Install
1. Keep `KeyPedal.amxd` and `keypedal.js` **in the same folder**, e.g.
   `~/Music/Ableton/User Library/Presets/MIDI Effects/Max MIDI Effect/KeyPedal/`
2. Drag KeyPedal onto a MIDI track whose input is your foot pedal (set Monitor to **In**).
3. **First run:** macOS needs to let Live send keystrokes. Open System Settings → Privacy & Security → **Accessibility** and turn on **Ableton Live**. Then delete and re-add the device, or reopen the set. When it's working, the status line at the bottom reads **Ready**.
4. Optional: open the device in Max (the wrench icon), then click **Freeze** and save. Freezing embeds `keypedal.js`, so the device works without the .js file.

## Controls (per pedal, A and B)
- **Learn**: click it, then press the pedal. The device picks up the pedal's CC or Note number.
- **Type / Num**: sets the trigger by hand: CC (≥64 = down) or Note (note on = down).
- **Invert**: for pedals whose polarity is reversed.
- **Mode**
  - **Hold**: the modifiers stay down while the pedal is down. Use this for Cmd-click, Shift-click, Shift-drag and similar.
  - **Toggle**: each press latches the modifiers on or off. Use this for pedals that send only one message per press.
  - **Tap**: each press fires one shortcut, such as Cmd+Shift+Z.
- **Cmd / Shift / Opt / Ctrl**: the modifiers this pedal sends. Several can be on at once.
- **Key**: optional key to send with the modifiers. In Hold mode it's held; in Toggle and Tap it's tapped.
- **Thru**: lets MIDI pass through to the rest of the track.
- **Release**: panic button that lets go of every key.

Defaults: Pedal A = CC 64 → Cmd (Hold); Pedal B = CC 65 → Shift (Hold).

## Notes
- macOS only. The keys go to whichever app has focus, including Live itself.
- Everything is released if the device is removed or Live quits.
- If the status line says **Grant Live Accessibility access**, follow step 3. If you're on Live 12 and the keys still don't arrive, also check **Max** in the Accessibility list.
