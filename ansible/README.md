# Spotbox Ansible Playbook

Ansible playbook to automate the installation of [Spotbox](https://github.com/dnoegel/spotbox) on a Raspberry Pi Zero 2 W.

The playbook uses the Ansible connection user (`ansible_user`) as the user that runs spotbox and spotifyd.
Spotbox files are copied from the local repository (parent directory of `ansible/`) to the Pi — no git clone needed.

## Usage

```bash
ansible-playbook -i inventory.ini spotbox.yml --become \
  --extra-vars "spotify_client_id=xxx spotify_client_secret=yyy bluetooth_mac=AA:BB:CC:DD:EE:FF"
```

Or using the example inventory:

```bash
cp inventory.example.ini inventory.ini
# Edit inventory.ini with your values
ansible-playbook -i inventory.ini spotbox.yml --become
```

## Required Variables

| Variable | Description |
|:---------|:------------|
| `spotify_client_id` | Spotify app client ID from https://developer.spotify.com/dashboard |
| `spotify_client_secret` | Spotify app client secret |
| `bluetooth_mac` | MAC address of your Bluetooth speaker |

## Optional Variables

| Variable | Default | Description |
|:---------|:--------|:------------|
| `spotify_device_id` | (empty) | Spotifyd device ID |
| `album_url` | `http://192.168.188.1/0_userdata.0.spotbox` | URL for RFID album mapping JSON |
| `spotifyd_version` | `v0.3.5` | Spotifyd version to install |
| `disable_hdmi` | `false` | Disable HDMI for power saving |
| `max_cpus` | (none) | Limit CPU cores (e.g. `2`) |

## What the playbook does

1. Installs general dependencies (git, vim, curl, evtest, python3-pip, bluetooth, pulseaudio)
2. Adds the ansible user to `bluetooth` and `audio` groups
3. Installs Python dependencies (spotipy, evdev, xdg-base-dirs, pygobject, pyudev, mfrc522)
4. Copies `spotbox.py` and the `SpotBox/` module from the local repo to `~/spotbox/` on the Pi
5. Creates systemd user services for `spotbox` and `spotifyd`
6. Downloads and installs spotifyd binary to `~/bin/`
7. Creates Bluetooth connect helper script (`~/bin/bt_connect.sh`)
8. Creates `~/.config/spotbox/spotbox.conf` with your settings
9. Configures sudoers for passwordless shutdown/reboot
10. Disables HDMI for power saving (optional)
11. Enables lingering so user services start at boot
12. Enables and starts both services

## After installation

1. Pair your Bluetooth speaker using `bluetoothctl`
2. Run `~/bin/bt_connect.sh` to connect to your speaker
3. Check spotbox logs: `journalctl -n1 -fu spotbox.service`
4. Spotbox logs to `~/spotbox.log`
