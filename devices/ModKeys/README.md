# ModKeys: Command / Shift buttons for the master track (Max for Live)

## Install (do this once)
1. Unzip the ModKeys folder into your User Library, keeping `ModKeys.amxd` and `modkeys.js` together.
2. Drag ModKeys from Live's browser onto the Master track.
3. **Freeze it** so the script travels inside the device:
   click the wrench icon on the device to open it in Max, click the **Freeze Device** button (the snowflake in the patcher's bottom toolbar), press Cmd-S, and close Max.
4. Map the buttons: press Cmd-M, click **Command**, press its pedal, click **Shift**, press its pedal, then press Cmd-M again.
5. If you want it in every new set, save the set as your default (Settings > File & Folder > Save Current Set as Default).

## Permissions
When a key is first used, macOS asks whether Live may control "System Events". Click Allow. Live must also be on under
System Settings > Privacy & Security > Accessibility. The status line names whichever one is missing.

## Status line
- Ready / Holding Cmd + Shift: everything is working.
- modkeys.js not found: freeze the device: the script can't be found. Follow step 3.

## Notes
- Both buttons start Off every time the device loads.
- Use a CC in momentary mode (127 on press, 0 on release) for a true hold. A mapped Note makes Live flip the button on or off with each press.
- If a button works backwards, open the Mapping Browser while Cmd-M is on and set its Min = off and Max = on.
