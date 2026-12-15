## First use on Windows

### On the TV
- Find the TV's IPv4 address under **General → Network**.
- For mobile power control, enable **TV On With Mobile** under **General → Devices → External Devices**. Menu names vary by model.

### Install Windows binaries
[Download the upstream lite or full build](https://github.com/chros73/bscpylgtv/releases), extract the archive and open Command Prompt in the extracted folder. For this fork's pairing defaults, see [install from source](../../README.md#install-from-source).

Turn on the TV and connect it to the same network as your PC. Replace `192.168.1.18` with its address and approve the request on the TV if prompted.

```bat
bscpylgtvcommand 192.168.1.18 get_power_state
```

The command prints the power state. You can also try the Info button on an external input. Built-in apps may ignore it.

```bat
bscpylgtvcommand 192.168.1.18 button INFO
```

The CLI saves the TV's IP address and pairing key in `.aiopylgtv.sqlite` in the current directory. Keep the file private. Use the same directory for later commands or specify the key file with `-p`.

### Notes about Windows binaries
- Portable builds run without Python and support Windows batch files. Install Python and the library to run Python scripts.
- Keep lite and full builds in separate folders if you only need the full build for calibration. Both can share a key file by passing `-p "D:\config\.aiopylgtv.sqlite"` on each call.
- Batch files can also call [madvr-js-remote](https://github.com/chros73/madvr-js-remote) or [HTWebRemote](https://github.com/nicko88/HTWebRemote).

