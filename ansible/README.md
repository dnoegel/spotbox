# Spotbox Ansible Playbook

Ansible playbook to automate the installation of [Spotbox](https://github.com/dnoegel/spotbox) on a Raspberry Pi Zero 2 W.

The playbook uses the Ansible connection user (`ansible_user`) as the user that runs spotbox, spotifyd, and mpd.
Spotbox files are copied from the local repository (parent directory of `ansible/`) to the Pi — no git clone needed.

Python dependencies are installed in a virtual environment at `~/spotbox/venv` using `requirements.txt`.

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
| `install_spotify` | `false` | Install spotifyd and spotipy for Spotify integration |
| `spotify_device_id` | (empty) | Spotifyd device ID |
| `album_url` | `http://192.168.188.1/0_userdata.0.spotbox` | URL for RFID album mapping JSON |
| `spotifyd_version` | `v0.3.5` | Spotifyd version to install |
| `disable_hdmi` | `false` | Disable HDMI for power saving |
| `max_cpus` | (none) | Limit CPU cores (e.g. `2`) |
| `music_dir` | `/home/<ansible_user>/Music` | Directory containing MPD playlist folders |

## Dependencies

**apt packages:** `python3-pip`, `python3-venv`, `bluetooth`, `pulseaudio`, `pulseaudio-module-bluetooth`, `evtest`, `mpd`, `mpc`

**pip packages** (from `requirements.txt`, installed in `~/spotbox/venv`): `evdev`, `pyudev`, `mfrc522`, `python-mpd2`, and `spotipy` (if `install_spotify=true`)

`RPi.GPIO`, `gi` (PyGObject), and `dbus` are pre-installed on Raspberry Pi OS.

## What the playbook does

1. Installs general dependencies (python3-pip, python3-venv, bluetooth, pulseaudio, evtest)
2. Adds the ansible user to `bluetooth` and `audio` groups
3. Copies `spotbox.py`, `SpotBox/`, and `requirements.txt` from the local repo to `~/spotbox/` on the Pi
4. Creates a Python virtual environment at `~/spotbox/venv`
5. Installs Python packages from `requirements.txt` into the venv
6. Installs `spotipy` into the venv (optional, controlled by `install_spotify`)
7. Creates systemd user services for `spotbox` and `mpd`
8. Creates `~/.mpd/mpd.conf` and `~/Music/` for local playlists
9. Installs spotifyd binary to `~/bin/` (optional)
10. Creates systemd user service for `spotifyd` (optional)
11. Creates Bluetooth connect helper script (`~/bin/bt_connect.sh`)
12. Creates `~/.config/spotbox/spotbox.conf` with your settings
13. Configures sudoers for passwordless shutdown/reboot
14. Disables HDMI for power saving (optional)
15. Enables lingering so user services start at boot
16. Enables and starts the services (spotifyd only if `install_spotify=true`)

## After installation

1. Pair your Bluetooth speaker using `bluetoothctl`
2. Run `~/bin/bt_connect.sh` to connect to your speaker
3. Add playlist folders containing audio files to `~/Music/`
4. Check MPD with `systemctl --user status mpd` and `MPD_HOST=~/.mpd/socket mpc status`
5. Check spotbox logs: `journalctl -n1 -fu spotbox.service`
6. Spotbox logs to `~/spotbox.log`

RFID tag text and `playSomethingNew()` arguments are playlist folder names relative to
`~/Music/`; tags without text use their UID as the playlist name. The MPD client connects
to `~/.mpd/socket` by default; both paths can be changed in the `[MPD]` section of
`~/.config/spotbox/spotbox.conf`.

## Examples

Install everything (default, without Spotify integration):

```bash
ansible-playbook -i inventory.ini spotbox.yml --become
```

Install with Spotify integration:

```bash
ansible-playbook -i inventory.ini spotbox.yml --become \
  --extra-vars "install_spotify=true"
```

Redeploy the Spotbox files and restart the service (or start it if it is stopped):

```bash
ansible-playbook -i inventory.ini spotbox.yml --tags spotbox
```
