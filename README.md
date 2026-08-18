# Sift Heads World — Save/Login Mock Server

An unofficial, local replacement for the save/login API that *Sift Heads World*
used to talk to at `siftheads.net`, for anyone trying to play a preserved copy
of the game (via Ruffle / Flashpoint) now that the original service is offline. Lets you
sign up, save, and load progress locally. Doesn't require any modification to the game
file itself.

This is unofficial preservation tooling, not affiliated with the original developers.
It's also mostly untested, as this was a quick fun reverse engineering project to play
one of my childhood flash games again.

## How it works

The game checks it's "really" running on siftheads.net with a purely client-side check of
its own hosting URL (parsed from `_url` in AS2), then talks to
`http://www.siftheads.net/shw/save.php` and `.../shw/load.php` for account creation,
saving, and loading progress. Those calls are plain `application/x-www-form-urlencoded`
requests (not JSON) — this project re-implements both endpoints locally, backed by sqlite.

## Setup

### 1. Get the game

Get your own copy of *Sift Heads World: Act 1* from a preservation source (Flashpoint
Archive, Newgrounds, etc.). This repo doesn't include the SWF.

### 2. Redirect siftheads.net to your own machine

> The commands below (and the `sudo ./venv/bin/...` commands further down) are
> macOS/Linux-specific. On Windows, the hosts file lives at
> `C:\Windows\System32\drivers\etc\hosts` (edit it from an elevated/Administrator
> text editor), and DNS is flushed with `ipconfig /flushdns` instead — the rest of
> the steps should translate but haven't been tested there.

Add to `/etc/hosts` (requires sudo):

```
127.0.0.1 siftheads.net
127.0.0.1 www.siftheads.net
```

Then flush DNS:

```bash
sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder
```

(Linux: the flush command depends on your distro's resolver — e.g. `sudo systemd-resolve --flush-caches` or restarting `nscd`/`systemd-resolved`.)

### 3. Run the mock server

```bash
cd mock-api
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
sudo ./venv/bin/uvicorn main:app --host 0.0.0.0 --port 80
```

`sudo` is needed because the game hardcodes port 80.

### 4. Open the game in Ruffle with a spoofed origin

Open the Ruffle desktop app, editing `Spoof SWF URL` to `https://siftheads.net` and
open the swf file. This makes the game believe it's hosted there enabling save/loads 
functionality. 

### 5. Play

Sign up with any username/password, then play. Saves/loads go through your local server.

## Limitations

- **Single save slot.** The game's main-menu "Load" button doesn't send any identifying
  info with its request — on the real site this relied on a server-side session cookie
  from a prior login, which isn't replicated here. This server just always returns the
  most recently saved game, so it effectively supports one active playthrough at a time;
  multiple accounts will collide.
- The save-state schema here was reverse-engineered from Act 1 specifically. Other games
  in the series may use different or additional fields.
- No real server-side signup validation (e.g. username uniqueness) is enforced.

## Project layout

- `main.py` — FastAPI app implementing `/shw/save.php` and `/shw/load.php`
- `models.py` — Pydantic model for the save-state schema
- `db.py` — sqlite persistence, keyed by username
