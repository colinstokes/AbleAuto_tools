# MIDI Captain STD setup for Ableton Live

Status: ModKeys is tested in Live. PedalTransport's first version worked there; its newer Record behavior is not yet confirmed.

The pedal connects over USB as "Feather RP2040". macOS sees both a MIDI device and a keyboard, so some switches can send keystrokes with no helper app.

| Function | Sent by the pedal (channel 1) | Device | Checked |
| --- | --- | --- | --- |
| Cmd (hold) | CC 64 or 65 | ModKeys | Works in Live |
| Shift (hold) | CC 64 or 65 | ModKeys | Works in Live |
| Solo | Note 3 | PedalTransport | Clear Futility's SOLO mapping first |
| Arm | Note 4 | PedalTransport | Works in Live |
| Mute | Note 28 | PedalTransport | Changed from Program Change 14, not yet confirmed |
| Play/Stop, Continue, Record, Metronome | Not recorded | PedalTransport | Worked in the first test |

Clear older mappings of the same notes in the set first. Live can drive two controls from one switch, and two on/off buttons for the same function cancel out. Check Live's own Record and Metronome buttons as well as other devices.

Live's MIDI mapping learns whatever each switch sends, but it can't map Program Change messages.

Cmd and Shift use CCs with 127 on press and 0 on release. With notes, Live flips a mapped button on each press instead of holding it.

[MapSpace](https://sonicbloom.gumroad.com/l/vcckR), a free device by Sonic Bloom, also does play/stop. Use it or PedalTransport for that switch, not both. It is not included in this repo because it is someone else's work.

The pedal may also be able to send Space itself. PaintAudio's [Super Mode manual](https://cdn.shopify.com/s/files/1/0656/8312/8548/files/Super_Mode_V1.2.en.pdf) gives this format: `short_dw1 = [-][HID][-][Space]`. That has not been tried. The manual does not show how to hold a modifier on its own, which is why ModKeys is needed.

## Which track each device goes on

| Device | Type | Where it goes |
| --- | --- | --- |
| ModKeys | Audio effect | Main track, or any audio track |
| PedalTransport | Audio effect | Main track |
| MapSpace | Audio effect | Main track |
| KeyPedal | MIDI effect | A MIDI track only. Live won't accept it on the Main track. |

## Testing ModKeys

1. Open a new Live set and drag `devices/ModKeys/ModKeys.amxd` from Finder onto the Main track. Its status line should read **Ready**.
2. Press Cmd-M, click **Command**, press its pedal switch, click **Shift**, press its switch, then press Cmd-M again.
3. Hold each switch and click in Live. It should act as a Cmd-click or Shift-click, and let go when you release.
4. In Activity Monitor, search for `osascript`. One idle helper is normal while the device is loaded.
5. Delete the device, then check again. The helper should be gone within a few seconds. Repeat by quitting Live with the device loaded.
