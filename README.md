# 📺 bscpylgtv

Control an LG webOS TV from the command line or Python. Switch inputs, inspect picture settings, automate presets or calibrate supported displays. This fork of [bscpylgtv](https://github.com/chros73/bscpylgtv) builds on [aiopylgtv](https://github.com/bendavid/aiopylgtv) and keeps its pairing database format.

**[Install](#install-from-source)** · **[Pair your TV](#pair-your-tv)** · [Commands](#examples) · [Python](#python-examples) · [Calibration](#calibration) · [Development](#development)

**Replace `192.168.1.18` with your TV’s IP address** in all CLI and Python examples.

<a name="requirements"></a><a name="install-from-source"></a>

## 🚀 Install from source

Use **Python 3.8 or later**. To get this fork’s pairing and command changes, run one of these commands from the repository root.

| Edition | Install |
| --- | --- |
| Lite · TV controls and settings | `pip install --upgrade .` |
| Full · adds calibration with NumPy | `pip install --upgrade ".[with_calibration]"` |

<a name="install-from-package"></a><a name="windows-binaries"></a>

<details>
<summary><strong>Upstream packages and portable Windows builds</strong></summary>

For the upstream release on PyPI, choose the lite or full package.

```bash
# Lite
pip install bscpylgtv

# Full, with calibration
pip install "bscpylgtv[with_calibration]"
```

For Windows, download the [upstream portable binaries](https://github.com/chros73/bscpylgtv/releases) and follow the [first-use guide](docs/guides/first_use.md).

</details>

<a name="pair-your-tv"></a>

## 🔗 Pair your TV

Turn on the TV and connect it to the same network as your computer. Use the IP address shown in the TV’s network settings.

```bash
bscpylgtvcommand 192.168.1.18 get_power_state
```

Approve the request on the TV if prompted. It may appear as **Test Remote App**. The command prints the power state, such as `Active`.

The CLI uses the built-in manifest and saves the key in `.aiopylgtv.sqlite` in the current directory. Keep this file private. After upgrading, run the same command from that directory to reuse your key.

<a name="optional-pairing-settings"></a>

<details>
<summary><strong>PIN pairing, one-time tests and separate key files</strong></summary>

**PIN pairing** — Enter the PIN shown on the TV when the terminal asks for it.

```bash
bscpylgtvcommand -t PIN 192.168.1.18 get_power_state
```

**One-time test** — Start without a saved key. The CLI discards the test key on exit and leaves your key file untouched. The TV may still recognize the client and skip the prompt.

```bash
bscpylgtvcommand -p :memory: 192.168.1.18 get_power_state
```

**Separate key file** — Give `-p` an unused filename and reuse that path on later calls. An absolute path works from any directory. You can combine `-p` with `-t PIN`.

```bash
bscpylgtvcommand -p "./tv-pairing.sqlite" 192.168.1.18 get_power_state
```

</details>

<a name="examples"></a>

## 🎛️ Commands

Run `bscpylgtvcommand --list-commands` to see the commands and arguments available in your installation without connecting to the TV. Calibration commands appear when NumPy is installed.

[Settings by model](docs/) · [Remote buttons](bscpylgtv/buttons.py) · [API reference](docs/api/) · [Python scripts](docs/scripts/)

### Picture and sound

Settings and permissions vary by model, firmware, input and active preset. Read the current values before changing them and check the result afterwards.

<details>
<summary><strong>Read picture and sound settings</strong></summary>

```bash
# Backlight and contrast for the current picture preset
bscpylgtvcommand 192.168.1.18 get_picture_settings "[\"backlight\", \"contrast\"]" true

# Sound output and sound mode
bscpylgtvcommand 192.168.1.18 get_system_settings sound "[\"soundOutput\", \"soundMode\"]" true
```

</details>

<a name="command-compatibility-in-this-fork"></a>

<details>
<summary><strong>Use the original settings commands in this fork</strong></summary>

The fork preserves the original argument order, JSON values and any explicit `current_app` flag.

| Original command | Equivalent call |
| --- | --- |
| `set_current_picture_settings <settings> [category] [current_app]` | `set_settings <category> <settings> [current_app]`, with `picture` as the default category |
| `set_other_settings <settings>` | `set_settings other <settings>` |
| `set_option_settings <settings>` | `set_settings option <settings>` |

This example reads the active picture mode, sets peak brightness to High and reads the value back.

```bash
bscpylgtvcommand 192.168.1.18 get_picture_settings "[\"pictureMode\", \"peakBrightness\"]"
bscpylgtvcommand 192.168.1.18 set_current_picture_settings "{\"peakBrightness\": \"high\"}"
bscpylgtvcommand 192.168.1.18 get_picture_settings "[\"peakBrightness\"]"
```

</details>

<details>
<summary><strong>Change picture modes, backlight, motion and HDR settings</strong></summary>

Choose the commands you need. These examples change the active preset.

```bash
# Select SDR ISF Expert Dark using the system API on webOS 9 (2024) or later
bscpylgtvcommand 192.168.1.18 set_system_picture_mode expert2
# Select the same preset with the current-picture command
bscpylgtvcommand 192.168.1.18 set_current_picture_mode expert2

# Set backlight and contrast using either settings command
bscpylgtvcommand 192.168.1.18 set_system_settings picture "{\"backlight\": 0, \"contrast\": 85}"
bscpylgtvcommand 192.168.1.18 set_settings picture "{\"backlight\": 0, \"contrast\": 85}"

# HDR10 dynamic tone mapping, color gamut and noise reduction
bscpylgtvcommand 192.168.1.18 set_settings picture "{\"hdrDynamicToneMapping\": \"on\"}"
bscpylgtvcommand 192.168.1.18 set_settings picture "{\"colorGamut\": \"auto\"}"
bscpylgtvcommand 192.168.1.18 set_settings picture "{\"mpegNoiseReduction\": \"off\"}"

# TruMotion options include off, cinemaClear, natural, smooth, user and clear
bscpylgtvcommand 192.168.1.18 set_settings picture "{\"truMotionMode\": \"smooth\"}" true
# AI Picture Pro
bscpylgtvcommand 192.168.1.18 set_settings aiPicture "{\"ai_Picture\": \"on\"}"
# HDMI signal override for EOTF. Options include auto, sdrGamma, hdrGamma, st2084 and hlg
bscpylgtvcommand 192.168.1.18 set_settings other "{\"eotf\": \"hlg\"}"
```

</details>

### Apps, inputs and power

<details>
<summary><strong>List apps, send remote buttons, switch HDMI inputs and take a screenshot</strong></summary>

```bash
# List all apps, including hidden apps
bscpylgtvcommand 192.168.1.18 get_apps_all true
# Press Info and switch to HDMI 2
bscpylgtvcommand 192.168.1.18 button INFO
bscpylgtvcommand 192.168.1.18 set_input HDMI_2

# Choose the PC or Home Theatre label for HDMI 2
bscpylgtvcommand 192.168.1.18 set_device_info HDMI_2 pc PC
bscpylgtvcommand 192.168.1.18 set_device_info HDMI_2 hometheater "Home Theatre"

# Start or close the screensaver
bscpylgtvcommand 192.168.1.18 launch_app com.webos.app.screensaver
bscpylgtvcommand 192.168.1.18 close_app com.webos.app.screensaver
# Open the current picture mode settings
bscpylgtvcommand 192.168.1.18 launch_app_with_params com.palm.app.settings "{\"target\": \"PictureMode\"}"
# Take a screenshot
bscpylgtvcommand 192.168.1.18 take_screenshot
```

</details>

<details>
<summary><strong>Turn the screen off or on, restart the TV or enter standby</strong></summary>

Some older versions require the webOS version as an argument, for example `turn_screen_off 4` or `reboot_soft 4`. Recent firmware may reject soft restarts.

```bash
# Turn only the screen off or on
bscpylgtvcommand 192.168.1.18 turn_screen_off
bscpylgtvcommand 192.168.1.18 turn_screen_on

# Restart the TV or try a soft restart on older firmware
bscpylgtvcommand 192.168.1.18 reboot
bscpylgtvcommand 192.168.1.18 reboot_soft
# Put the TV in standby
bscpylgtvcommand 192.168.1.18 power_off
```

</details>

<details>
<summary><strong>Advanced menus, model settings and older firmware</strong></summary>

Service menu changes can affect the entire TV. Check that each command applies to your model before using it.

```bash
# Installation menu including Hotel Mode, USB cloning, Set ID and IP control
bscpylgtvcommand 192.168.1.18 launch_app com.webos.app.installation
# Hidden menus normally opened with three Mute or seven Green presses
bscpylgtvcommand 192.168.1.18 launch_app_with_params com.webos.app.tvhotkey "{\"activateType\": \"mute-hidden-action\"}"
bscpylgtvcommand 192.168.1.18 launch_app_with_params com.webos.app.tvhotkey "{\"activateType\": \"freesync-info\"}"
# Read model configuration
bscpylgtvcommand 192.168.1.18 get_configs "[\"tv.model.*\"]" true
```

On supported 2020 and newer models, the In-Start and Ez-Adjust examples use the service menu code `0413`. The algorithm names are `tpc` and `gsr`. White balance presets are `cool`, `medium` and `warm`.

```bash
# In-Start and Ez-Adjust
bscpylgtvcommand 192.168.1.18 launch_app_with_params com.webos.app.factorywin "{\"id\":\"executeFactory\", \"irKey\":\"inStart\"}"
bscpylgtvcommand 192.168.1.18 launch_app_with_params com.webos.app.factorywin "{\"id\":\"executeFactory\", \"irKey\":\"ezAdjust\"}"
# Show the full service menu on supported newer models
bscpylgtvcommand 192.168.1.18 set_settings other "{\"svcMenuFlag\": false}"
# Change the TPC setting or service menu white balance
bscpylgtvcommand 192.168.1.18 enable_tpc_or_gsr tpc false
bscpylgtvcommand 192.168.1.18 set_sm_white_balance warm 192 169 111
```

The software updater examples stopped working on newer firmware in late 2021. The C9 OLED Motion Pro and EU power-on time changes also depend on older firmware.

```bash
# Legacy software updater and manual update mode
bscpylgtvcommand 192.168.1.18 launch_app com.webos.app.softwareupdate
bscpylgtvcommand 192.168.1.18 launch_app_with_params com.webos.app.softwareupdate "{\"mode\": \"user\", \"flagUpdate\": true}"
# OLED Motion Pro on the C9
bscpylgtvcommand 192.168.1.18 set_configs "{\"tv.model.motionProMode\": \"OLED Motion Pro\"}"
# Total power-on time on EU models
bscpylgtvcommand 192.168.1.18 set_configs "{\"tv.conti.supportUsedTime\": true}"
```

</details>

<a name="optional-command-line-switches"></a>

### Batches and command-line options

<details>
<summary><strong>Run several commands over one connection</strong></summary>

Separate commands with a comma surrounded by spaces (` , `). This batch selects a preset, waits three seconds and changes two values.

```bash
bscpylgtvcommand 192.168.1.18 set_current_picture_mode expert2 , sleep 3 , set_settings picture "{\"backlight\": 34, \"contrast\": 85}"
```

The CLI checks command names and argument counts before connecting. A TV error stops the batch. Earlier commands may already have taken effect. A timed-out write is never repeated automatically.

</details>

<details>
<summary><strong>Connection attempts, timeouts, volume steps and logging</strong></summary>

Each request waits up to 30 seconds by default. Use `--timeout_request 60` for longer operations or `--timeout_request 0` to wait indefinitely. The CLI makes up to nine connection attempts by default, with a two-second timeout per attempt and 200 ms between attempts.

```bash
# Connection timeout in seconds, attempt count and interval in milliseconds
bscpylgtvcommand --timeout_connect 2 192.168.1.18 button INFO
bscpylgtvcommand --connect_retry_attempts 9 192.168.1.18 button INFO
bscpylgtvcommand --connect_retry_interval_ms 200 192.168.1.18 button INFO

# Delay between volume steps in milliseconds
bscpylgtvcommand --volume_step_delay_ms 200 192.168.1.18 volume_down
# Log levels include DEBUG, INFO, WARNING, ERROR and CRITICAL
bscpylgtvcommand --log "DEBUG" -p "D:\config\.aiopylgtv.sqlite" 192.168.1.18 button INFO
# Show the installed version
bscpylgtvcommand -v
```

</details>

<details>
<summary><strong>Pairing options, saved keys and connection details</strong></summary>

Use `-p` to choose a key file or `-m` to load a [custom manifest](docs/manifests/). The supported pairing types are `PROMPT` (default), `PIN`, `COMBINED` and `LGSWITCH-PIN`.

```bash
# Choose a key file, custom manifest or pairing type
bscpylgtvcommand -p "D:\config\.aiopylgtv.sqlite" 192.168.1.18 button INFO
bscpylgtvcommand -m "D:\config\manifest.json" 192.168.1.18 button INFO
bscpylgtvcommand -t "PIN" 192.168.1.18 button INFO

# Request hello information, including the device UUID
bscpylgtvcommand -o 192.168.1.18 get_hello_info true
# Use an unencrypted connection on a trusted network
bscpylgtvcommand -w 192.168.1.18 button INFO
```

**Keep pairing keys private.** The `-l` option prints stored keys. A key supplied with `-k` can appear in shell history. Prefer a key file for routine use.

```bash
# List keys in the default or specified database
bscpylgtvcommand -l
bscpylgtvcommand -l -p "D:\config\.aiopylgtv.sqlite"
# Supply a key explicitly
bscpylgtvcommand -k "YOUR_CLIENT_KEY" 192.168.1.18 button INFO
```

</details>

<a name="python-examples"></a><a name="basic-scripting-example"></a>

## 🐍 Python examples

Create a `WebOsClient` with `await WebOsClient.create(...)`. Set `states=[]` for simple requests or subscribe to updates when you need live state. See [docs/scripts](docs/scripts/) for more examples.

<details>
<summary><strong>Connect and list installed apps</strong></summary>

```python
import asyncio
import logging
from bscpylgtv import WebOsClient

logging.basicConfig(level=logging.WARNING, format="%(message)s")
logging.getLogger("bscpylgtv").setLevel(logging.DEBUG)
logger = logging.getLogger("bscpylgtv")

async def runloop():
    client = await WebOsClient.create('192.168.1.18', ping_interval=None, states=[])
    await client.connect()
    apps = await client.get_apps_all()
    for app in apps:
        logger.info(app)

    await client.disconnect()

asyncio.run(runloop())
```

</details>

<a name="subscribed-state-updates-example"></a>

<details>
<summary><strong>Subscribe to state changes and monitor volume for 30 seconds</strong></summary>

This example raises the volume by one step. With the default states, the client can still connect if the TV denies access to software information. Explicit `get_software_info()` calls and explicit `software_info` state requests report the denial.

```python
import asyncio
import logging
from bscpylgtv import WebOsClient

logging.basicConfig(level=logging.WARNING, format="%(message)s")
logging.getLogger("bscpylgtv").setLevel(logging.DEBUG)
logger = logging.getLogger("bscpylgtv")

async def on_state_change(client):
    logger.info("State changed:")
    logger.info(client.apps)
    logger.info(client.inputs)
    logger.info(client.power_state)
    logger.info(client.current_appId)
    logger.info(client.channels)
    logger.info(client.current_channel)
    logger.info(client.channel_info)
    logger.info(client.muted)
    logger.info(client.volume)
    logger.info(client.sound_output)
    logger.info(client.picture_settings)
    logger.info(client.system_info)
    logger.info(client.software_info)
    logger.info(client.hello_info)

async def runloop():
    client = await WebOsClient.create('192.168.1.18', get_hello_info=True)
    await client.register_state_update_callback(on_state_change)
    await client.connect()

    ret = await client.volume_up()
    logger.info(ret)
    await asyncio.sleep(30)

    await client.disconnect()

asyncio.run(runloop())
```

</details>

<a name="using-external-storage-class-via-scripting"></a>

<details>
<summary><strong>Use a custom pairing key store</strong></summary>

To replace `StorageSqliteDict`, implement the [StorageProto methods](bscpylgtv/storage_proto.py). The example imports your own `StorageMy` class from `storage_my.py`.

```python
import asyncio
import logging
from bscpylgtv import WebOsClient
from storage_my import StorageMy

logging.basicConfig(level=logging.WARNING, format="%(message)s")
logging.getLogger("bscpylgtv").setLevel(logging.DEBUG)
logger = logging.getLogger("bscpylgtv")

async def runloop():
    storage = await StorageMy.create("file_path")
    client = await WebOsClient.create('192.168.1.18', ping_interval=None, states=[], storage=storage)
    await client.connect()
    info = await client.get_software_info()
    logger.info(info)

    await client.disconnect()

asyncio.run(runloop())
```

</details>

<a name="calibration"></a><a name="calibration-functionality-in-full-version"></a>

## 🎨 Calibration

> [!WARNING]
> Incorrect calibration data can leave a TV unusable and require a mainboard replacement. Most testing covered 2018 Alpha 7 and Alpha 9 models and 2019, 2021 and 2022 Alpha 9 models. Verify the model, signal and active preset before writing.

Install the **full edition** with NumPy. On supported LG Alpha 7 and Alpha 9 TVs you can read and upload lookup tables (LUTs), restore factory calibration data and generate Dolby Vision configuration files. Supported models from 2019 onward also offer custom tone mapping and an internal test pattern generator.

<a name="calibration-guides"></a>

[Calibration guides](docs/guides/) · [SDR profiling](docs/guides/profiling_sdr/) · [HDR10 calibration](docs/guides/calibrating_hdr10/) · [Dolby Vision black levels](docs/guides/mitigating_dovi_raised_black/) · [Picture presets](docs/guides/setting_presets/)

### Before you write

- **Match the signal.** SDR, HDR10/HLG and Dolby Vision store separate presets. Play content in the target format before selecting its preset.
- **Check the model.** 3D LUT uploads and Dolby Vision configuration require software information (`-s`) or verified calibration parameters (`-c`).
- **Use calibration mode for writes.** Start with `start_calibration` and finish with `end_calibration`. During HDR10 calibration the TV bypasses tone mapping.

<details>
<summary><strong>Picture modes, signal processing and LUT formats</strong></summary>

This [image processing diagram](https://displaycalibrations.com/images/LG_OLED_Video_Signal_Chain_Diagram_Picture.png) shows a simplified pipeline. Processing may vary by model and firmware.

| Signal | Known `picture_mode` values |
| --- | --- |
| SDR | `cinema`, `expert1`, `expert2`, `game`, `technicolorExpert`, `filmMaker` |
| HDR10 / HLG | `hdr_cinema`, `hdr_game`, `hdr_technicolorExpert`, `hdr_filmMaker` |
| Dolby Vision | `dolby_cinema_bright`, `dolby_cinema_dark`, `dolby_game` |

For SDR and HDR10, signal flags select one of two 3D LUTs. Most SDR content uses BT.709 and most HDR10 content uses BT.2020. Dolby Vision appears to use only the BT.709 LUT.

- IRIDAS `.cube` files support 1D and 3D LUTs. ArgyllCMS `.cal` files support 1D LUTs.
- Alpha 7 models generally use 17-point 3D LUTs and Alpha 9 models use 33-point tables.
- Uploading a 1D LUT overrides service menu white balance and can disable gamma, color space and white balance in the user menu. Models from 2019 onward allow two-point white balance adjustments.
- Use `set_1d_en_*` for gamma processing and `set_3by3_gamut_data_*` for color matrices only with a unity or custom 3D LUT.

</details>

<a name="calibration-commands"></a>

<details>
<summary><strong>Calibration commands and model-specific limits</strong></summary>

Availability varies by firmware. Commands marked `(?)` may have no effect on some models. `set_tonemap_params` applies to HDR10/HLG and `set_dolby_vision_config_data` applies to Dolby Vision. Direct Dolby Vision configuration is discouraged on 2020 and newer models.

```text
start_calibration, end_calibration,
set_oled_light, set_contrast, set_brightness, set_color
upload_1d_lut, upload_1d_lut_from_file, set_1d_lut_en (?),
upload_3d_lut_bt709, upload_3d_lut_bt709_from_file, upload_3d_lut_bt2020, upload_3d_lut_bt2020_from_file,
set_1d_en_2_2, set_1d_en_0_45,
set_3by3_gamut_data_bt709, set_3by3_gamut_data_bt2020, set_3by3_gamut_data_hdr (2019 models only),
set_3by3_gamut_data_from_file, set_3by3_gamut_en (?),
set_tonemap_params (for HDR10 picture modes),
set_dolby_vision_config_data
```

Combined commands for bypass and factory reset

```text
set_bypass_modes_sdr, set_bypass_modes_hdr10, set_bypass_modes_dovi,
reset_factory_data_sdr, reset_factory_data_hdr10, reset_factory_data_dovi
```

</details>

<details>
<summary><strong>Load software information or specify calibration parameters</strong></summary>

Use `-s` at the end of a command to request `software_info`, or provide a JSON list of states. Other available states include `system_info`, `power`, `current_app`, `muted`, `volume`, `apps`, `inputs`, `sound_output` and `picture_settings`.

```bash
bscpylgtvcommand 192.168.1.18 upload_3d_lut_bt2020_from_file "test3d-2.cube" -s
bscpylgtvcommand -s "[\"software_info\"]" 192.168.1.18 upload_3d_lut_bt2020_from_file "test3d-2.cube"
```

Only use `-c` for an unsupported chip if you have verified the correct settings. The accepted `lut3d` values are `17pt` and `33pt`. The `dovi` formats are `2018` and `2019`.

```bash
bscpylgtvcommand -c "{\"lut3d\": \"33pt\", \"dovi\": \"2019\"}" 192.168.1.18 upload_3d_lut_bt2020_from_file "test3d-2.cube"
```

</details>

### Calibration sessions and resets

<a name="calibration-examples"></a>

<details>
<summary><strong>Calibrate the SDR expert1 preset from the CLI</strong></summary>

This example switches to HDMI 2, adjusts ISF Expert Bright Room and uploads separate BT.709 and BT.2020 LUTs. Replace the sample filenames with your own files.

```bash
# Switch to HDMI2 input
bscpylgtvcommand 192.168.1.18 set_input HDMI_2
# Start calibration mode
bscpylgtvcommand 192.168.1.18 start_calibration expert1
# Set OLED light to 39, contrast to 85, brightness and color to 50
bscpylgtvcommand 192.168.1.18 set_oled_light 39
bscpylgtvcommand 192.168.1.18 set_contrast
bscpylgtvcommand 192.168.1.18 set_brightness
bscpylgtvcommand 192.168.1.18 set_color
# Set SDR bypass mode (also known as DDC reset) including uploading unity 1DLUT
bscpylgtvcommand 192.168.1.18 set_bypass_modes_sdr true -s
# Upload custom 1DLUT from file
bscpylgtvcommand 192.168.1.18 upload_1d_lut_from_file "test.cal"
# Upload custom 3DLUT from file into BT.709 slot
bscpylgtvcommand 192.168.1.18 upload_3d_lut_bt709_from_file "test3d-1.cube" -s
# Upload custom 3DLUT from file into BT.2020 slot
bscpylgtvcommand 192.168.1.18 upload_3d_lut_bt2020_from_file "test3d-2.cube" -s
# End calibration mode
bscpylgtvcommand 192.168.1.18 end_calibration
```

</details>

<details>
<summary><strong>Run the same SDR calibration in Python</strong></summary>

```python
import asyncio
import logging
from bscpylgtv import WebOsClient

logging.basicConfig(level=logging.WARNING, format="%(message)s")
logging.getLogger("bscpylgtv").setLevel(logging.DEBUG)

async def runloop():
    client = await WebOsClient.create('192.168.1.18', states=["software_info"])
    await client.connect()

    await client.set_input("HDMI_2")
    await client.start_calibration(picture_mode="expert1")
    await client.set_oled_light(value=39)
    await client.set_contrast()
    await client.set_brightness()
    await client.set_color()
    await client.set_bypass_modes_sdr(unity_1d_lut=True)
    await client.upload_1d_lut_from_file(filename="test.cal")
    await client.upload_3d_lut_bt709_from_file(filename="test3d-1.cube")
    await client.upload_3d_lut_bt2020_from_file(filename="test3d-2.cube")
    await client.end_calibration()

    await client.disconnect()

asyncio.run(runloop())
```

</details>

<a name="uploading-bypass-values-also-known-as-ddc-reset"></a>

<details>
<summary><strong>Upload bypass values (DDC reset)</strong></summary>

Use the combined `set_bypass_modes_*` commands or set the following values individually. Supplying no LUT data uploads a unity LUT.

```text
upload_1d_lut,
upload_3d_lut_bt709, upload_3d_lut_bt2020,
set_1d_en_2_2, set_1d_en_0_45, set_1d_lut_en (?),
set_3by3_gamut_data_bt709, set_3by3_gamut_data_bt2020, set_3by3_gamut_data_hdr (2019 models only),
set_3by3_gamut_en (?),
```

```bash
# Start calibration mode
bscpylgtvcommand 192.168.1.18 start_calibration hdr_game
# Upload unity 1DLUT (no extra parameter is required)
bscpylgtvcommand 192.168.1.18 upload_1d_lut
# End calibration mode
bscpylgtvcommand 192.168.1.18 end_calibration
```

</details>

<a name="resetting-factory-calibration-data-uploaded-via-calibration-api"></a>

<details>
<summary><strong>Restore factory calibration data for a preset</strong></summary>

Use `reset_factory_data_*` to reset a group of values. To reset individual entries, pass an empty list (`"[]"`) in place of the data. Include the picture mode where the command requires it.

```text
upload_1d_lut,
upload_3d_lut_bt709, upload_3d_lut_bt2020,
set_1d_en_2_2, set_1d_en_0_45, set_1d_lut_en (?),
set_3by3_gamut_data_bt709, set_3by3_gamut_data_bt2020, set_3by3_gamut_data_hdr (2019 models only),
set_3by3_gamut_en (?),
set_tonemap_params (for HDR10 picture modes),
set_dolby_vision_config_data (avoid on 2020 and newer models)
```

```bash
# Start calibration mode
bscpylgtvcommand 192.168.1.18 start_calibration hdr_game
# Restore factory 1DLUT after custom 1DLUT was uploaded
bscpylgtvcommand 192.168.1.18 upload_1d_lut "[]"
# Restore factory tonemapping parameters after custom ones were uploaded
bscpylgtvcommand 192.168.1.18 set_tonemap_params hdr_game "[]"
# End calibration mode
bscpylgtvcommand 192.168.1.18 end_calibration
```

</details>

### Read, back up and convert calibration data

Reads use the active preset and can run inside or outside calibration mode. Support varies by preset and firmware. A returned LUT may include adjustments from the user or service menus. Check the result before relying on it as a backup.

<a name="get-calibration-commands"></a>

<details>
<summary><strong>Read LUTs, gamma settings and 3×3 color matrices</strong></summary>

With NumPy installed, `get_3d_lut` can read a 17-point or 33-point table without `-s` when the TV permits it. Add `-s` if you also need software information. Reading the table alone does not supply the model metadata required for `get_calibration_info` or a 3D LUT upload.

```text
get_1d_en_2_2, get_1d_en_0_45,
get_3by3_gamut_data, get_3by3_gamut_data_hdr,
get_1d_lut, get_3d_lut
```

```bash
# Read the 3×3 color matrix
bscpylgtvcommand 192.168.1.18 get_3by3_gamut_data
# Back up a 3D LUT and request software information
bscpylgtvcommand 192.168.1.18 get_3d_lut "hdr_cinema.3dlut" -s
```

</details>

<a name="backup-and-restore-1d3d-luts-and-3x3-color-matrices"></a>

<details>
<summary><strong>Back up and restore a matrix and 1D/3D LUTs</strong></summary>

**Back up the active preset.** Confirm all three reads succeed and check the files before restoring.

```bash
# Backup 3x3 color matrix
bscpylgtvcommand 192.168.1.18 get_3by3_gamut_data "hdr_cinema_3x3.matrix"
# Backup 1D LUT
bscpylgtvcommand 192.168.1.18 get_1d_lut "hdr_cinema.1dlut"
# Backup 3D LUT
bscpylgtvcommand 192.168.1.18 get_3d_lut "hdr_cinema.3dlut"
```

**Restore HDR Cinema.** Use the correct color space and files for the target preset.

```bash
# Start calibration mode
bscpylgtvcommand 192.168.1.18 start_calibration hdr_cinema
# Restore 3x3 color matrix
bscpylgtvcommand 192.168.1.18 set_3by3_gamut_data_from_file "bt2020" "hdr_cinema_3x3.matrix"
# Restore 1D LUT
bscpylgtvcommand 192.168.1.18 upload_1d_lut_from_file "hdr_cinema.1dlut"
# Restore 3D LUT
bscpylgtvcommand 192.168.1.18 upload_3d_lut_bt2020_from_file "hdr_cinema.3dlut" -s
# End calibration mode
bscpylgtvcommand 192.168.1.18 end_calibration
```

</details>

<a name="converting-1d-lut-files-to-argyllcms-cal-files-and-vica-versa"></a>

<details>
<summary><strong>Convert between 1D LUT and ArgyllCMS CAL files</strong></summary>

Conversion loses some precision because of rounding and differences between LUT sample points and CAL input values. Keep the originals.

```bash
# Convert 1DLUT file to ArgyllCMS cal file
bscpylgtvcommand 192.168.1.18 convert_1dlut_to_cal "dovi_cinema.1dlut" "dovi_cinema.cal"
# Convert ArgyllCMS cal file to 1DLUT file
bscpylgtvcommand 192.168.1.18 convert_cal_to_1dlut "dovi_cinema.cal" "dovi_cinema.1dlut"
```

</details>

### HDR10, Dolby Vision and test patterns

<a name="uploading-custom-tonemapping-parameters-for-hdr10-presets"></a>

<details>
<summary><strong>Set HDR10 tone mapping on supported 2019 and newer models</strong></summary>

Pass `picture_mode` and peak `luminance` first, then each pair in order. Choose one of the two `set_tonemap_params` calls below.

| Point | Mastering peak | Roll-off |
| --- | --- | --- |
| 1 | `mastering_peak_1` | `rolloff_point_1` |
| 2 | `mastering_peak_2` | `rolloff_point_2` |
| 3 | `mastering_peak_3` | `rolloff_point_3` |

```bash
# Start calibration mode
bscpylgtvcommand 192.168.1.18 start_calibration hdr_cinema
# Upload custom tone mapping parameters for HDR10 Cinema preset
bscpylgtvcommand 192.168.1.18 set_tonemap_params hdr_cinema 760 1000 75 4000 60 10000 50
# Or upload custom tone mapping parameters to disable internal tone mapping entirely
bscpylgtvcommand 192.168.1.18 set_tonemap_params hdr_cinema 760 1000 100 4000 100 10000 100
# End calibration mode
bscpylgtvcommand 192.168.1.18 end_calibration
```

</details>

<a name="writing-dolby-vision-config-file-for-usb-upload"></a>

<details>
<summary><strong>Write a Dolby Vision configuration file for USB import</strong></summary>

Copy `DolbyVision_UserDisplayConfiguration.txt` to the root of a USB drive, connect it to the TV and play Dolby Vision content, for example in a built-in app. Look for the configuration update prompt.

A calibration API upload such as a custom 1D LUT can disable the USB prompt for that preset. Import the USB configuration first. If the preset already has uploaded data, resetting it through the TV menu or calibration API clears that data. Keep a backup and reapply your custom values after importing.

- **Picture modes** — `dolby_cinema_bright` (1, Cinema Home), `dolby_cinema_dark` (2, Cinema) and `dolby_game` (4, Game).
- **Primary coordinates** — `xr`, `yr`, `xg`, `yg`, `xb`, `yb`, in that order. The default `black_level` is `0.0001`.
- **File format** — 2018 models use a different format from 2019 and later models.

```bash
# Write a configuration for Dolby Vision Cinema
bscpylgtvcommand 192.168.1.18 write_dolby_vision_config_file "[{\"picture_mode\": \"dolby_cinema_dark\", \"white_level\": 750, \"primaries\": [0.6796, 0.3187, 0.2595, 0.6849, 0.1448, 0.0494]}]" -s
# Use one set of measurements for all three presets
bscpylgtvcommand 192.168.1.18 write_dolby_vision_config_file "[{\"white_level\": 750, \"primaries\": [0.6796, 0.3187, 0.2595, 0.6849, 0.1448, 0.0494]}]" true "D:\temp" -s
# Specify separate measurements for each preset
bscpylgtvcommand 192.168.1.18 write_dolby_vision_config_file "[{\"picture_mode\": \"dolby_cinema_bright\", \"white_level\": 710, \"primaries\": [0.6796, 0.3187, 0.2595, 0.6849, 0.1448, 0.0494]}, {\"picture_mode\": \"dolby_cinema_dark\", \"white_level\": 750, \"primaries\": [0.6796, 0.3187, 0.2595, 0.6849, 0.1448, 0.0494]}, {\"picture_mode\": \"dolby_game\", \"white_level\": 680, \"primaries\": [0.6796, 0.3187, 0.2595, 0.6849, 0.1448, 0.0494]}]" -s
```

</details>

<a name="using-the-internal-test-pattern-generator-itpg"></a>

<details>
<summary><strong>Display patches and gradients with the internal test pattern generator (iTPG)</strong></summary>

On supported models from 2019 onward, the generator can run inside or outside calibration mode. Results vary by firmware and picture mode. See the [CSV measurement script](docs/scripts/lg-itpg-manual-measure-from-csv.py).

| Signal | 10-bit range |
| --- | --- |
| HDR10 on 2019 models | Full, 0–1023 |
| HDR10 on 2020 and newer models | Limited, 64–940 |
| Dolby Vision on supported models | Full, 0–1023 |

**Solid patches and overlays**

```bash
# Set full screen black window in the background
bscpylgtvcommand 192.168.1.18 set_itpg_patch_window 0 0 0 0 3840 2160 0 0
# Set 5% window green patch on top of the background
bscpylgtvcommand 192.168.1.18 set_itpg_patch_window 0 1023 0 1
# Display the 2 set patches
bscpylgtvcommand 192.168.1.18 toggle_itpg true 2
# Disable the 2 set patches
bscpylgtvcommand 192.168.1.18 toggle_itpg false 0

# Or using "overlay" 5% window green patch on top of the content
bscpylgtvcommand 192.168.1.18 set_itpg_patch_window 0 1023 0 0
# Display the set patch
bscpylgtvcommand 192.168.1.18 toggle_itpg true 1
# Disable the set patch
bscpylgtvcommand 192.168.1.18 toggle_itpg false 0
```

**Vertical and horizontal gradients**

```bash
# Set black to white gradation window for vertical type
bscpylgtvcommand 192.168.1.18 set_itpg_gradation_window 0 3 0 0 0 1 1 1
# Display vertical gradation bars
bscpylgtvcommand 192.168.1.18 toggle_itpg true 1 1
# Set black to white gradation window for horizontal type
bscpylgtvcommand 192.168.1.18 set_itpg_gradation_window 0 1 0 0 0 1 1 1
# Display horizontal gradation bars
bscpylgtvcommand 192.168.1.18 toggle_itpg true 1 2
# Display 2 colored vertical gradation bars at the same time
bscpylgtvcommand 192.168.1.18 set_itpg_gradation_window 0 3 610 520 230 1 1 1
bscpylgtvcommand 192.168.1.18 set_itpg_gradation_window 1 3 610 50 23 1 1 1
bscpylgtvcommand 192.168.1.18 toggle_itpg true 2 1
# Disable gradation window
bscpylgtvcommand 192.168.1.18 toggle_itpg false 0
```

</details>

<a name="development"></a><a name="development-of-bscpylgtv"></a><a name="adding-available-settings-for-newer-models"></a>

## 🛠️ Development

Target `develop` when opening a pull request. The [firmware utilities](docs/utils/) help you collect settings, inputs, configuration keys and buttons for newer models.

<a name="adding-new-chip-type"></a><a name="updating-api-documentation"></a>

<details>
<summary><strong>Identify a new chipset and update the API reference</strong></summary>

The `model_name` returned by `get_software_info` contains the chip identifier used by `calibration_support_info` for 3D LUT and Dolby Vision support.

```bash
bscpylgtvcommand 192.168.1.18 get_software_info true
```

Regenerate the [API reference](docs/api/) from the repository root with pdoc.

```bash
pip install pdoc
pdoc -o docs/api bscpylgtv
```

</details>

<a name="unit-testing"></a>

<details>
<summary><strong>Run the test suite or a single test group</strong></summary>

Install the test dependencies in your Python environment.

```bash
pip install numpy pytest pytest-asyncio pytest-mock pytest-cov
```

Choose the scope you need.

```bash
# Full suite with HTML coverage
pytest tests --cov --cov-report=html
# Lite client tests
pytest tests/test_webos_client_lite.py
# One group of calibration tests
pytest tests/test_webos_client_calibration.py -k test_set_ui_data_methods
```

</details>

<a name="forum"></a><a name="acknowledgement"></a>

## 💬 Community and credits

[Doom9 forum](https://forum.doom9.org/showthread.php?t=175007) · [Upstream project](https://github.com/chros73/bscpylgtv) · [Changelog](CHANGELOG.md) · [MIT license](LICENSE.txt)

- [TheRealLink](https://github.com/TheRealLink/pylgtv) for the original implementation.
- [bendavid](https://github.com/bendavid/aiopylgtv) for improvements to the client and calibration support.
- [Maassoft](https://github.com/Maassoft/ColorControl) for ideas from ColorControl.
- Hifi4Vision for sharing calibration expertise.

