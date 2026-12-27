# MIDI Captain STD setup for Ableton Live

Status: planned layout. Only Cmd and Shift have a device so far.

The pedal connects over USB as "Feather RP2040". macOS sees both a MIDI device and a keyboard, so some switches can send keystrokes with no helper app.

| Switch | Function | Planned MIDI (channel 1) | How it reaches Live |
| --- | --- | --- | --- |
| 1 | Record | Note 36 | MIDI Map Mode |
| 2 | Cmd (hold) | CC 65 | ModKeys |
| 3 | Shift (hold) | CC 64 | ModKeys |
| 4 | Space | none | Keystroke sent by the pedal |
| 5 | Solo | Note 40 | MIDI Map Mode |
| 6 | Arm | Note 41 | MIDI Map Mode |
| 7 | Mute | Note 42 | MIDI Map Mode |
| 8 | Metronome | Note 43 | MIDI Map Mode |
| 9, 10 | Spare | none | none |

Cmd and Shift use CCs with 127 on press and 0 on release. With notes, Live flips a mapped button on each press instead of holding it.

For Space, PaintAudio's [Super Mode manual](https://cdn.shopify.com/s/files/1/0656/8312/8548/files/Super_Mode_V1.2.en.pdf) gives this format: `short_dw1 = [-][HID][-][Space]`. It has not been tried on this pedal yet. The manual does not show how to hold a modifier on its own, which is why ModKeys is still needed.

## Which track each device goes on

| Device | Type | Where it goes |
| --- | --- | --- |
| ModKeys | Audio effect | Main track, or any audio track |
| KeyPedal | MIDI effect | A MIDI track only. Live won't accept it on the Main track. |

## Testing ModKeys

1. Open a new Live set and drag `devices/ModKeys/ModKeys.amxd` from Finder onto the Main track. Its status line should read **Ready**.
2. Press Cmd-M, click **Command**, press its pedal switch, click **Shift**, press its switch, then press Cmd-M again.
3. Hold each switch and click in Live. It should act as a Cmd-click or Shift-click, and let go when you release.
4. In Activity Monitor, search for `osascript`. One idle helper is normal while the device is loaded.
5. Delete the device, then check again. The helper should be gone within a few seconds. Repeat by quitting Live with the device loaded.
