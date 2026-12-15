## Additional manifests

Start with the [built-in pairing defaults](../../README.md#pair-your-tv). If the TV explicitly rejects the default certificate as blacklisted, this fork retries once with an unsigned manifest.

Use `-m` to select [manifest-comp.json](manifest-comp.json) explicitly on webOS 26 or later. This unsigned option provides [limited access](https://github.com/home-assistant/core/issues/172703). A successful power read does not guarantee access to software information or settings writes.

From the repository root, replace the example IP address with your TV's address.

```bash
bscpylgtvcommand -m "docs/manifests/manifest-comp.json" 192.168.1.18 get_power_state
```
