# SIDEKICK BY AMUE

**Keyboard mapper, voice toolkit and desktop utilities for Windows 10/11 and Ubuntu Linux — a native Python/PySide6 desktop app.**

Version **3.5.2** — Voice FX now has a built-in sample, so you can hear each of the 25 voices before and after the effect without a microphone. Two voices are fixed, and the Windows installer has a colourful new look. Everything from earlier releases is included. Background tools are off by default until you turn them on from their tool pages.

[**Download the latest installer**](https://github.com/amuejunankar/AmueKeyFlow/releases/latest) ·
[Website](https://amuejunankar.github.io/AmueKeyFlow/) ·
[All releases](https://github.com/amuejunankar/AmueKeyFlow/releases)

On Windows, Sidekick intercepts physical keys with a low-level keyboard hook, lets
you build mappings entirely through the GUI, and replays the result with `SendInput`.
On Ubuntu/Linux the app starts with its dashboard, profiles, themes, settings and
the cross-platform tools; key interception, global shortcuts and the Windows-only
tools stay off (see [Ubuntu / Linux notes](#ubuntu--linux-notes)).

There are **no hardcoded mappings**. Every mapping is created, edited, enabled,
disabled and deleted by you. Profiles, activity logging, startup integration and
import/export are all built in.

![Sidekick](assets/app-icon.png)

## Screens

Eleven themes, each with its own colours and corners:

![The Dashboard in all eleven themes](assets/themes.png)

**Alt+Space** opens the App Launcher in any app:

![App Launcher with pinned apps, recent items and things to try](assets/launcher.png)

The two main themes, **Daylight** (light) and **Night** (dark), side by side. The pictures
show sample data.

| | Daylight | Night |
|---|---|---|
| **Dashboard** | ![Dashboard in Daylight](assets/dashboard.png) | ![Dashboard in Night](assets/dashboard-dark.png) |
| **Key Mapper** | ![Key Mapper in Daylight](assets/mapper.png) | ![Key Mapper in Night](assets/mapper-dark.png) |
| **Mapping editor** | ![Mapping editor in Daylight](assets/mapping-editor.png) | ![Mapping editor in Night](assets/mapping-editor-dark.png) |
| **Tools** | ![Tools in Daylight](assets/tools.png) | ![Tools in Night](assets/tools-dark.png) |
| **Voice FX** | ![Voice FX in Daylight](assets/voice-fx.png) | ![Voice FX in Night](assets/voice-fx-dark.png) |
| **Settings** | ![Settings in Daylight](assets/settings.png) | ![Settings in Night](assets/settings-dark.png) |

---

## Highlights

- **Mapping editor** — record a physical combination or pick keys manually, then map to a key,
  a shortcut, a Windows action, typed text, or a multi-step macro.
- **Voice FX** — twenty-five live voices for people, fun and places. They measure how high you speak, then move pitch
  and throat size to a real target, with a try-out, monitoring, a virtual-cable guide and WAV recording.
- **Key Tester** — a live 104-key diagram that lights up every held key with its virtual-key
  and scan code, plus a list of detected media, browser, OEM, IME and vendor keys that are
  outside a standard layout.
- **Real Windows engine** — `WH_KEYBOARD_LL` capture, `SendInput` playback, injected-event
  tagging to prevent recursion, physical-modifier parking so `ALT + SHIFT + B → PAGE UP`
  sends exactly `PAGE UP`, and clean key-state release.
- **Profiles** — independent mapping sets, instant switching, duplicate/export/import,
  and per-app rules that auto-activate a profile when its app comes to the foreground.
- **Per-app overrides** — keep your profile everywhere and give one app a handful of its
  own keys. Inside that app the override wins for the chords it defines; everything else,
  and every other app, behaves normally.
- **Safety first** — emergency disable hotkey (`CTRL + ALT + SHIFT + F12`), pause, full
  engine stop, hook watchdog with automatic recovery, key-state cleanup, and automatic
  database backups.
- **App Store** — its own page in the side menu with about ninety well-known apps, such as Steam, Epic Games,
  Brave, GitHub Desktop and the Arke file manager. Search, pick a category and press Install; several apps wait in
  line. Most come through winget. [Smooth](https://github.com/fursonek/smooth), a free taskbar and Start menu by
  another maker, is downloaded from its GitHub release and checked against its checksum. Windows only. Logos are from
  [Simple Icons](https://simpleicons.org) (CC0) and belong to their owners.
- **Forty-two desktop tools** — in seven groups (Everyday, Automate, Media and documents, Files and storage, This computer, Network, Keyboard, mouse and tests) on one searchable Tools page. Pin up to four of them to the Dashboard.
- **Routines** — one click, a shortcut, a time or an app that opens starts up to twenty steps: open apps and websites,
  put windows in place, set the volume, start a timer or Focus Mode, and more.
- **Speech on your computer** — Live Captions write down the sound of videos and calls, and Voice Typing writes what you
  say into any text field. **Set up** downloads [whisper.cpp](https://github.com/ggml-org/whisper.cpp) and a speech model
  once (about 65 MB, both MIT licence) and checks each file. No sound leaves the computer. Windows only.
- **Drop Shelf** — drag files, pictures or text to the edge of the screen, change to another app or folder, and drag
  them out again.
- **Undo** — Ctrl+Z, or the button in the message, takes back the last change, reset or delete in Sidekick.
- **YouTube Downloader** — paste a link and save the video (up to 4K) as MP4, or only its
  sound as MP3, M4A, Opus or WAV. Subtitles, whole playlists (pick the videos you want)
  and cutting out one part work too. **Set up** downloads its helpers once (yt-dlp, Deno and ffmpeg, about 107 MB) and
  checks each file. Only save videos that are yours or that you are allowed to download.
- **Image Compressor** — drop images or folders (PNG, JPEG, WebP, BMP, TIFF, HEIC, HEIF and
  many more), choose *Keep quality* or *Smaller file*, an output format and an optional new
  size. **Check the saving first** shows the result without writing a file, and a saved
  picture is never bigger than the original. Needs no extra tools.
- **Video Compressor** — drop videos or folders and get MP4 (H.264) files, with *Keep
  quality* (every frame exact, often a bigger file) or *Smaller file* (quality slider) and
  an optional smaller size. It needs **ffmpeg**: press **Get ffmpeg**, or use your own
  from `PATH` or `SIDEKICK_FFMPEG`.
- **Works without opening the app** — background tools are **off by default** on a fresh
  install. Turn one on from the Dashboard or its tool page to use it while Sidekick runs in the tray:
  **Alt+Space** opens the App Launcher in any app. It shows your favourites, the last
  opened apps and tools you can start, finds Start Menu and Store apps, does maths like
  `12*8` or `20% of 50`, starts a timer with `timer 5` and searches the web. A click
  outside closes it, and on the App Launcher page you can change its look, hide apps and
  give any tool, action or app its own shortcut. **Print Screen** opens a small popup to
  pick **Region** or **Full screen** and copies the screenshot to the clipboard with a
  short confirmation. The Screenshot & Record page has a separate switch to let Sidekick
  own Print Screen instead of the Windows Snipping Tool. A quick **mouse shake** or **Ctrl+Alt+M** spotlights the
  pointer; the shake has Low, Medium and High sensitivity and only counts moves inside one
  second. Clipboard Manager also records only after you turn it on. **Right-click** a
  folder or file in Explorer for *Clean empty folders with Sidekick* and *Find duplicate
  files with Sidekick*, which opens the tool on that path (and a second launch hands the
  request to the running instance).
- **Native Windows window** — a real title bar with working minimise, maximise and close,
  remembered window size, and a caption bar that follows the active theme.
- **A Material You look** — every page and tool uses the same coloured cards, pill buttons,
  small switches and outlined icons, with a navigation rail beside the workspace. Text is set
  in Sidekick Sans, made from Google Sans Flex, with Material Symbols for icons.
  **Eleven themes** with live previews (Night, Daylight, Midnight, Nord, Sand, Carbon,
  Ocean, Forest, Plum, Mint, Blush), each with its own colours and corners, plus
  follow-Windows, six accent colours to mix in and a *Reduce motion* switch.
- **Navigation built for speed** — a sidebar that collapses to an icon rail, a
  **Ctrl+K quick jump** across pages, tools, mappings and actions, and `Alt+1…9` page
  shortcuts, so nothing is more than two keystrokes away.
- **Built-in updates** — the app reads the latest public GitHub release once at startup
  when Settings → Updates → *Check for updates automatically* is on. A newer version
  appears as a card on the Dashboard with **Download update**, **Release notes** and
  **Later**. The installer downloads to your Downloads folder with a progress bar you can
  cancel; **Run installer** starts Setup, which closes the app for a moment and keeps all
  your profiles, mappings and settings. **Settings → Updates** also has **Check now**, a
  switch for the automatic check, a **Get beta versions** switch (off by default) for
  testers, and links to the website and every release; the tray
  menu and Ctrl+K have **Check for updates** too. The only hosts contacted are
  `api.github.com` / `github.com` (release JSON and installer) and Cloudflare for the
  Network Speed Test (only when you press Start test). The YouTube Downloader contacts
  YouTube for the links you paste, and GitHub and PyPI when you press Set up.
- **Caffeine** — one switch keeps the display and the computer awake while it is on, so
  long recordings, calls and downloads never get interrupted by the screensaver or sleep.
  It lives on the Dashboard (*Keep screen awake*), on the Power Plans page and in the tray
  menu, and the choice survives a restart.
- **System tray** — the icon stays while the app runs and the tray menu exposes
  enable/disable, pause/resume, profile switching, Caffeine, settings and exit.
- **Per-user startup** — `HKCU\…\Run` entry, no administrator rights, no duplicates,
  optional "start minimized to tray".
- **Offline by design** — no account, no telemetry and SQLite storage. The update check and
  the tools you start yourself (Network Speed Test, DNS Benchmark, App Store, speech set-up, web search, the YouTube Downloader, getting ffmpeg) use the
  internet. So do four things you can switch on, all off at first: weather (Open-Meteo), lyrics
  (LRCLIB), GitHub activity and calendar links. Nothing else does.

---

## Requirements

| | |
|---|---|
| OS | Windows 10 or Windows 11 (64-bit); Ubuntu 24.04 or newer (64-bit) for the released `.deb` |
| Optional | `ffmpeg` for the Video Compressor: the app can download it, or uses the one on `PATH` or `SIDEKICK_FFMPEG` |
| End users | nothing — the EXE is self-contained; on Ubuntu the `.deb` lists its libraries |

---

## Quick start

### On Windows

Download [Sidekick-3.5.2-Setup.exe](https://github.com/amuejunankar/AmueKeyFlow/releases/download/v3.5.2/Sidekick-3.5.2-Setup.exe) and run it. It needs no
administrator rights. The installer is not code-signed yet, so Windows may say “unknown
publisher”: choose **More info → Run anyway**.

### On Ubuntu / Linux

Use [Sidekick-3.5.2-Ubuntu-amd64.deb](https://github.com/amuejunankar/AmueKeyFlow/releases/download/v3.5.2/Sidekick-3.5.2-Ubuntu-amd64.deb)
(Ubuntu 24.04 or newer, about 95 MB) or the portable
[Sidekick-3.5.2-Linux-x86_64.tar.gz](https://github.com/amuejunankar/AmueKeyFlow/releases/download/v3.5.2/Sidekick-3.5.2-Linux-x86_64.tar.gz)
(about 123 MB) from the
[releases page](https://github.com/amuejunankar/AmueKeyFlow/releases).

The `.deb` installs to `/opt/sidekick`, adds the `sidekick` command, a desktop
entry and the app icon, and lists its system libraries as dependencies
(`sudo apt install ./Sidekick-3.5.2-Ubuntu-amd64.deb`).

The app starts minimized only if you configured it to; otherwise the dashboard opens.
**Settings → General** decides whether minimising and closing the window keep Sidekick in
the tray; **Exit** in the tray menu always quits.

> The keyboard hook is per-session and does **not** require administrator rights for
> normal desktop applications. Elevated windows are covered in
> [Limitations](#windows-limitations).

---

## Create your first mapping

1. **Key Mapper → New mapping** (or `Ctrl+N`)
2. **When I press** — click **Capture trigger** and press a combination (e.g. `ALT + SHIFT + B`),
   or click **Set manually** for modifier checkboxes and a searchable key list (letters, digits,
   `F1`–`F24`, navigation, numpad, media and system keys).
3. **Then perform** — choose one of the output types below, or click **Record output** in that
   section and press the key or shortcut you want to send (no manual picking needed):
   - **Key** — a single key (`PAGE UP`, `F13`, `MEDIA PLAY/PAUSE`, …)
   - **Shortcut** — optional modifiers + any key (`CTRL + C`, `WIN + D`, `PAGE UP` with no
     modifiers, …); every key is assignable through this tab
   - **Windows Action** — Volume Up/Down, Mute, Play/Pause, Next/Previous track,
     Lock Workstation, Task View, Show Desktop
   - **Text** — literal text typed when the mapping fires (newlines supported)
   - **Macro** — ordered steps: key press, shortcut, type text, wait (ms); add, edit,
     reorder and delete steps
4. **Options** — name, description, trigger behaviour, delay, enabled toggle.
5. **Create mapping.** Conflicts with another mapping using the same input are detected
   and confirmed before saving — nothing is silently overwritten.

### Trigger behaviours

| Behaviour | Semantics |
|---|---|
| On key press | Fires once per physical press; auto-repeat follows the repeat setting |
| On key release | Fires when the trigger key is released (modifiers are still held) |
| While key is held | Fires on press and repeats until released (repeats at the repeat-throttle interval) |
| Toggle (latch) | Press latches the output keys down; press again releases them. Available for **Key** and **Shortcut** outputs |

Modifier-only triggers are not supported: Windows delivers modifiers as state, not as
completable chords. Recording requires at least one non-modifier key.

### Output behaviour details

- Shortcut and key outputs are injected with `SendInput`; media/volume actions use the
  documented media virtual keys and `LockWorkStation()`.
- Before injecting a combination, physically held modifiers are released, the output is
  sent, then the modifiers are re-pressed. This prevents `PAGE UP` from becoming
  `ALT + SHIFT + PAGE UP`, and keeps your keyboard state consistent.
- Text output uses `KEYEVENTF_UNICODE`, so it is independent of the active keyboard layout.
- Macro steps run sequentially on a worker thread; the hook never blocks.

---

## Key Tester

| Daylight | Night |
|---|---|
| ![Key Tester in Daylight](assets/key-tester.png) | ![Key Tester in Night](assets/key-tester-dark.png) |

The **Key Tester** page draws a full 104-key diagram and lights up each key while it is
held. **Last key** shows its virtual-key code, scan code and extended flag;
**What it does** shows which mapping in the active profile the pressed chord triggers, with its
name, output and trigger mode, so a mapping can be verified without leaving the page.

- **What it does** resolves chords exactly like the engine (including left/right
  modifier variants) and tells you when the engine is off, paused, disabled or
  emergency-stopped, so an unfired mapping is never mistaken for a broken one.
- Keys are only observed — they still reach the foreground application while you test.
- The tester uses its own non-intercepting hook, so it keeps working when mappings are
  paused, disabled or emergency-stopped.
- Keys that are not on a standard keyboard (media, browser, OEM, IME and vendor keys,
  `F13`–`F24`) are listed under **Special keys** with their virtual-key and scan codes. The
  name Windows reports is shown when there is one, otherwise the raw codes are.
- It reports what the Windows low-level keyboard hook receives. Keys delivered by a
  vendor driver or a non-keyboard device stack never reach that hook, so no tester built
  on the hook can see them.

---

## Voice FX

Live microphone processing on its own page, with twenty-five voices in three groups:

- **People** — Clear, Woman, Girl, Child, Boy, Man, Deep man, Old man, Old woman.
- **Fun** — Chipmunk, Helium, Giant, Monster, Robot, Alien, Ghost, Whisper, Auto-Tune.
- **Places and devices** — Phone call, Walkie-talkie, Megaphone, Old radio, Big hall, Cave, Underwater.

Press **Before** and **After** to hear a built-in sample of a man or a woman in the chosen voice, without a microphone.
Press **Try it** to hear a few words of your own, **Start** to send the voice to the selected output, and
**Record** for a WAV copy. Pitch, brightness, effect strength and volume can be fine-tuned, and **Quiet room** turns
fans and keyboard noise down between words.

**How it works.** Sidekick measures the pitch of your voice and learns how high you usually speak. A people voice has a
real target, such as 205 Hz for Woman and 112 Hz for Man, so a low and a high speaker both land there. Pitch and throat
size (the formants) are moved apart from each other, which keeps the words clear. It runs on the processor, needs no
internet and is **not AI voice cloning**: it is still your way of speaking, and it does not copy a certain person.

The built-in samples come from the [CMU ARCTIC](http://www.festvox.org/cmu_arctic/) speech databases, free for any use;
the notice is in `app/resources/voices`.

**Other apps (Discord, Zoom, games) need a virtual microphone.** Windows gives applications
the audio of a *device*; a normal program cannot insert itself as one. Install
[VB-Cable](https://vb-audio.com/Cable/) (free, needs a reboot), choose **CABLE Input** as
the output in Sidekick, then choose **CABLE Output** as the microphone in the other
app. Sidekick detects the cable, never installs drivers itself (the installer needs
no administrator rights), and works without it: you can still monitor in headphones and
record WAV files.

- **Nothing is captured until you press Start**, and the choice is remembered. Monitoring
  is off by default and warns about feedback when it would play through speakers.
- **Latency** is about 40 ms from the effect plus the device buffers. The status line shows the live figure.
- **Recording** writes 48 kHz 16-bit mono WAVs to `%APPDATA%\AmueKeyFlow\recordings\`.
  While it runs the page shows a pulsing REC badge with elapsed time, file name and size,
  and the WAV header is updated continuously, so the file is playable before you stop.
- **Levels** are real dBFS (-60…0 dB) with a peak-hold marker and a numeric readout, and
  the fill turns amber above -9 dB and red above -3 dB — a healthy microphone sits in green.
- **Robust device opening** — if a device rejects the first channel layout or never
  delivers a single audio block, the engine retries other layouts and only reports
  "Listening" once real audio is flowing, so a dead stream is never shown as working.
- **Privacy-blocked microphone**, an exclusive-mode device or an unplugged microphone is
  reported in plain language instead of failing silently, and the stream stops cleanly
  when the app exits.

---

## Desktop tools

The **Tools** page groups forty-two utilities behind one sidebar entry, with a search
box and one filter per group. Background tools stay off until you turn them on. Only the
YouTube Downloader and the Video Compressor need helper programs, and Sidekick gets those
when you press the button.

**Everyday**

| Tool | What it does |
|---|---|
| App Launcher | A spotlight-style launcher with its own look. Its global switch (off by default) opens it with Alt+Space in any app: favourites, recent apps, tools, forms such as `12*8`, `timer 10` and web search. The Apps section hides the Start Menu items you never need, and the Shortcuts section gives any tool, action or app its own keys. The Look section changes the grid or list, size, place, colours and opacity. A click outside closes it. |
| Clipboard Manager | Off by default; turn on **Remember what I copy**. Keeps the last 30 texts (saved on this computer) and the last 12 images (until you close Sidekick), with search. Copied passwords are saved too, so turn it off before you copy one. Pin clips to keep them, delete single ones, open links and save pictures. Copies the text in a picture, or makes a QR code of a clip. |
| Screenshot & Record | Takes a region, the front window or the full screen; the region view can also copy one pixel's colour. Mark up the picture, pin it above other windows or save it. Record a region or the full screen as MP4 or GIF, with a countdown, quality, frames a second, your voice, computer sound and the pointer. The last captures appear as a small gallery. The global Print Screen shortcut is off by default, and so is **Take over Print Screen**. **Copy text from the screen** reads the words in a region on this computer. |
| Drop Shelf | A thin bar at the edge of the screen (off by default). Drag files, a picture or text to it, go to another app or folder and drag them out again, one by one or with **Drag all**. Files are copied, never moved. |
| Floating Pill | A small bar above other windows with the song that plays, a timer, volume and a bell. It can also show volume changes, apps that start to use the camera or microphone, new screenshots, finished downloads and Windows notifications (the last two are off by default). A login code in a notification is copied with one click. Its home panel has pages for today, music with lyrics, files at hand, alerts and controls. |
| Planner | To-dos, a month calendar and events typed in plain words, such as `Dentist tomorrow 15:30`. Reads `.ics` calendars from a link or file, and can show the weather and a GitHub user's public activity. Reminds you ten minutes before an event. |
| Floating Timer | A countdown with presets from 1 to 45 minutes or your own length, plus a small window that stays above other windows. Click it to pause. Also a stopwatch with laps, a work-and-breaks timer and an alarm sound. |
| Focus Mode | Closes the apps you choose for 15 minutes to 2 hours, and closes them again if they reopen. You can add any `.exe`, or use it as a timer only. Stop it at any time. It asks apps to close first, can add five minutes, and shows your focus time for today and the last 7 days. |
| Live Captions | Shows speech from videos and calls as text above other windows, and can turn other languages into English. Press **Set up** once (about 65 MB); after that it works without internet. Windows only. |

**Automate**

| Tool | What it does |
|---|---|
| Routines | Runs up to twenty steps with one click: open or close apps, open a website or file, put windows in place, set volume, brightness or theme, start a timer or Focus Mode, or switch a background tool. Starts with a click, a shortcut, at a time on the days you choose, when Sidekick starts or when an app opens. |
| Text Shortcuts | Type a short word such as `;mail` in any app and it becomes a whole text, with the date, the copied text or the cursor filled in. Off by default. Windows only. |
| Window Layouts | Saves where your windows are and puts them back with one click or a shortcut. Can open missing apps. Windows only. |
| Window Switcher | Live pictures of your open windows with search. Off by default; its switch takes the place of Alt+Tab while Sidekick runs. Windows only. |
| Macro Keyboard | A floating pad of your own buttons. A button can type text, press a shortcut or press a single key, or do several of these in order. It can also wait or open something between steps, and save your keys to a file. |
| Auto Clicker | Repeats left, right or middle clicks, single or double, with an optional click limit. It starts after a three-second countdown, stops with Esc (or any key), and never clicks Sidekick itself. It can vary the time, click a fixed spot, and start or stop with F6 while its page is open. |

**Media and documents**

| Tool | What it does |
|---|---|
| YouTube Downloader | Saves a video as MP4 in the quality you choose, or only its sound. Subtitles, whole playlists (up to 500 videos, and you tick the ones you want) and one part of a video work too. Downloads wait in a list with progress, **Cancel** and **Try again**. Press **Set up** once to get its helpers, and **Update downloader** if YouTube changes something. Only save videos that are yours or that you are allowed to download. |
| Word & PDF Converter | Turns Word files into PDF and PDF files into Word, many at once, on your computer. **Word to PDF**: join files into one PDF, choose pages, add a password, a smaller file, bookmarks from headings. It uses Microsoft Word or LibreOffice when installed (also for `.doc`, `.rtf` and `.odt`); otherwise Sidekick converts `.docx` itself. **PDF to Word**: *Easy to edit* rebuilds text, lists, ruled tables, links and pictures; *Same look* stores pages as pictures. Choose pages, type a password, remove repeated headers and footers. Scanned pages stay pictures, as there is no text recognition. Originals are never replaced. |
| PDF Tools | Joins PDFs and pictures, splits a PDF, removes or turns pages, makes a PDF smaller, and adds or removes a password. You always get a new file. |
| Image Compressor | Makes many images smaller at once: *Keep quality* or *Smaller file*, save as Automatic, JPEG, WebP or PNG, optional resize, and **Check the saving first**. A result is never bigger than the original: when a setting would grow the file, Sidekick keeps the best smaller copy or the original. New files get `_compressed` in their name unless **Replace the originals** is on. Opens HEIC and HEIF too, and is in the Explorer right-click menu. You can keep the photo details and choose another output folder. |
| Video Compressor | Makes videos smaller and saves them as MP4 (H.264), with a quality slider and an optional smaller size. *Keep quality* keeps every frame exact, so that file often gets bigger. Can remove the sound, keep only a part and save to another folder. Needs ffmpeg: press **Get ffmpeg** once. |
| Soundboard | Plays your own MP3, WAV, OGG, FLAC, M4A or AIFF files from a board of buttons or the keys 1 to 9, with a volume slider. Drop files in, rename them, and stop the sound with one click. |

**Files and storage**

| Tool | What it does |
|---|---|
| Storage Analyzer | Shows what fills a drive or folder: a map of blocks sized by file, a folder tree with shares, the largest files and the file types. Delete moves files to the **Recycle Bin** after you confirm; Windows folders are protected. |
| Duplicate Files | Finds files with exactly the same content. You choose which copy to keep; the ticked copies move to the **Recycle Bin**, and one copy always stays. Also in the Explorer right-click menu. Can look only at pictures, videos, music, documents or archives. |
| Empty Folders | Lists folders with nothing inside and deletes the ticked ones after you confirm. A folder that got a file since the scan is left alone. Also in the Explorer right-click menu. Can also find empty files; those go to the Recycle Bin. |
| Bulk Rename | New names for many files at once: find and replace, a pattern with numbers such as `Holiday {n}`, and big or small letters. You see every new name first, and can undo it. |
| Folder Sorter | Moves files into sub-folders by their ending, such as pictures or documents. Press **Sort now**, or switch on **Keep it sorted** (off by default). Nothing is deleted, and you can undo it. |

**This computer**

| Tool | What it does |
|---|---|
| Quick Controls | Volume for the computer and for each app, screen brightness, Wi-Fi, Bluetooth, hotspot, night light, dark mode, microphone, second screen and virtual desktops. Battery saver and VPN open Windows Settings. Windows only. |
| Performance | Live CPU, memory, network (download and upload) and GPU graphs for the last minute. On Linux, CPU, memory and network come from `/proc`; the GPU graph is Windows-only. Also shows the busiest apps, with a way to close one, and free storage. |
| System Info | Windows, hardware, memory, network and battery details on one page, with **Copy all**. The copy includes your user name, computer name and addresses. Also shows storage, uptime and the maker of the computer, and saves it all as a file. |
| Startup Apps | Lists the apps that start with the computer and the memory they use, and switches them on or off. Apps for every user need Windows Settings. |
| Power Plans | Switches the Windows power plan, and has the switch that keeps the computer awake. Also sets screen and sleep times, and can sleep, shut down, restart or lock later. |
| Screen Time | How long each app was in front of you, per day. Off by default; kept for 60 days on this computer. |

**Network**

| Tool | What it does |
|---|---|
| Network Speed Test | Measures download and upload speed against Cloudflare's servers in about ten seconds. Uses up to 33 MB of data. Shows ping and jitter, and keeps your earlier results. |
| Wi-Fi | Shows signal strength and connection details, and makes a QR code that lets a phone join. The code is made on this computer. It fills in saved networks, saves the QR picture and lists networks near you. |
| DNS Switcher | Switches an adapter to automatic, Cloudflare, Google, Quad9, OpenDNS, AdGuard, Control D or CleanBrowsing. **DNS Benchmark** times each one several times, next to the DNS you use now, and can choose the fastest. You can type your own servers and clear remembered addresses. |
| Bandwidth Limiter | Limits how fast **one app can upload**. Windows can only limit what a program sends, so **downloads are not limited**. A limit stays until you remove it or restart Windows. Choose the app from those that are running. |

**Keyboard, mouse and tests**

| Tool | What it does |
|---|---|
| Voice Typing | Speak, and the words are written into the text field you are in. Uses the same **Set up** as Live Captions and works without internet. Windows only. |
| Find My Mouse | Off by default. Shake the mouse or press Ctrl+Alt+M in any app to dim the screen and light up the pointer. Shake sensitivity (Low, Medium, High), style, duration and dimming are adjustable. Size and ring colour too. |
| Virtual Numpad | A floating number pad with Numbers, Phone and Small layouts. It types into the app you are using. An Arrows layout and three key sizes are included. |
| Controller Tester | Shows the buttons, triggers and sticks of an Xbox-compatible controller, checks for stick drift and tests vibration. A full check shows what you have not tried yet. |
| Keyboard Latency | Times a key press from the moment it reaches Sidekick until the picture is drawn, with average, fastest and slowest. The delay in the keyboard, cable and screen is not included. Also shows the typical time and how much it varies, and copies the results. |
| Dead Pixel Test | Fills the screen with ten solid colours, one after the other, to spot bad pixels. Colours can change by themselves, and a small flashing square can wake up a stuck pixel. |

Text Expander, Volume Controller and Window Manager were removed in 1.9.2. Version 1.9.1
and older still have them on the releases page.

DNS and QoS changes need administrator rights, so the app asks Windows for approval (UAC)
once when you apply them; cancelling changes nothing. Wi-Fi password readout uses the
saved Windows profile. GPU counters are read from Windows performance counters
(English Windows); the page says so when your graphics card reports none.

### Global shortcuts

These are off by default on a fresh install. Turn each one on from its tool page; after that
they work in every app while Sidekick runs (including from the tray):

| Shortcut | Action |
|---|---|
| Alt+Space (falls back to Ctrl+Space) | App Launcher (App Launcher page switch): search apps and files, do maths (`2+2*5`, `sqrt(16)`, `20% of 50`), start a timer (`timer 5`, `timer 30s`), open tools, open a website or search the web. A click outside closes it. Each tool, action and app can also get its own shortcut on the App Launcher page |
| Print Screen (falls back to Ctrl+Shift+S) | Screenshot popup (Screenshot & Record page switch): **Region** or **Full screen**; the capture goes to the clipboard with a short notice. If **Take over Print Screen** is also on, the app sets the Windows Print Screen key (`HKCU\Control Panel\Keyboard\PrintScreenKeyForSnippingEnabled = 0`) to Sidekick; when Screenshot & Record is off, it hands the key back to Windows. If Print Screen still opens the Snipping Tool, sign out of Windows once |
| Ctrl+Alt+M or a quick mouse shake | Find My Mouse (Find My Mouse page switch): spotlight the pointer for a moment |

The installer (and each frozen launch) writes per-user Explorer entries under
`HKCU\Software\Classes` for folders, folder backgrounds and files:

* Clean empty folders with Sidekick
* Find duplicate files with Sidekick
* Find duplicate files here (for a file; scans its folder)
* Compress images in this folder with Sidekick
* Compress this image with Sidekick (for an image)

Each entry runs `Sidekick.exe --tool <empty|duplicates|imagecompress> --path "<path>"`. If Sidekick
is already running, the second process sends the request over a local socket
(`AmueKeyFlow-control`) and exits, so the tool opens in the existing window with
that path (the folder tools start scanning right away). The uninstaller removes these entries.

---

## Profiles

- Create, rename, duplicate, delete, activate, export and import profiles.
- Every profile owns its mappings and their enabled state.
- Switching profiles reloads the engine immediately — no restart.
- You cannot delete the active profile or the last remaining profile.
- Import merges profiles by name and skips mappings whose input already exists in that
  profile (or replaces everything if you explicitly choose that and confirm).

### Per-app profile rules

Assign applications to a profile so it activates automatically when one of them comes to
the foreground (for example a *Browsing* profile for `chrome.exe`).

1. **Profiles → App rules** on a profile (the small window button next to its **More**
   menu).
2. The app you were using just before switching to Sidekick is **preselected** — click
   **Add app**. You can also pick another running app from the list or type an `.exe` name.
3. Repeat for any other apps; remove a rule with its trash button.

Details:

- A rule stores only the executable name (`chrome.exe`); nothing is read from the app.
- One executable belongs to exactly one profile — adding it elsewhere is rejected with the
  owning profile named.
- Apps without a rule leave the current profile alone; Sidekick never switches back to
  a “default” on its own.
- Switching is skipped while a dialog (editor, recorder, settings) is open, so it can never
  interrupt what you are doing.
- Turn the whole behaviour off with **Switch profiles automatically for app rules** on the Profiles page.
- Rules are included in profile/all exports and restored on import when the executable is
  not already claimed.

### Per-app overrides

A profile switch gives an app a whole different mapping set. An **app override** is
lighter: it keeps the active profile and layers a few extra mappings on top while one app
is in front.

1. **Key Mapper → scope list** (first box above the mappings) → **Add app override…**, then pick the app that
   is already running or type its `.exe` name.
2. The page now shows that app's mappings; add them exactly like a profile mapping.
3. Switch back to `Profile · <name>` at any time. Every override is in the same list.

How it behaves:

- Where an override maps a key the profile also maps, the override wins **in that app**
  (for example `CTRL+S → CTRL+SHIFT+S` in Figma only). Keys the override does not mention
  keep working normally.
- Outside the app the override does nothing; the profile always applies.
- Overrides layer on whichever profile is active, so they keep working when an app rule
  switches profiles.
- Duplicate keys inside one override are flagged like profile duplicates; an override
  repeating a profile key is intended and never flagged.
- **Use this app override** turns the whole override off without deleting it; the
  trash button removes it together with its mappings.
- The live override is shown in the sidebar while it is active.
- Overrides travel with **Export all** (version 2 files) and imports; version 1 files still
  import and simply have none.

---

## Startup and tray

- **Start with Windows** writes `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`
  (value name `AmueKeyFlow` for upgrade compatibility) with `"…\Sidekick.exe" --autostart`.
  It is off by default, verified after writing,
  and updated in place instead of creating duplicates.
- **Start minimized to tray** applies to both manual launches and the autostart entry.
- Tray icon colour reflects state: green (active), amber (paused/disabled), red
  (emergency stop), grey (engine stopped). The tooltip shows the current profile.
- Tray menu: Open, Enable mappings, Disable mappings, Pause mappings, Resume mappings,
  Current profile (radio list), Keep screen awake (Caffeine), Settings, Exit.
- Exit stops the hook, releases every injected key, saves state, backs up the database
  and quits.

---

### Caffeine — keep the screen awake

The Dashboard has a **Keep screen awake** switch under **Running in the background**, the
Power Plans page has the same switch, and so does the tray menu (a check mark shows the
current state). All of them drive the same Windows power request (`SetThreadExecutionState` with `ES_SYSTEM_REQUIRED |
ES_DISPLAY_REQUIRED | ES_CONTINUOUS`), so the display and the system stay awake while it
is on and normal power management returns the moment it is switched off.

- The setting is stored in the database and restored on the next launch.
- Turning it on is verified before the switch and the tray item report ON; a failure is
  shown in plain language instead of leaving a lie in the UI.
- The request is released on exit, so the app can never keep a machine awake after it has
  been closed.
- It is a per-thread Windows request: nothing is installed, no service runs and no
  administrator rights are needed.

## Safety

| Mechanism | Behaviour |
|---|---|
| Emergency disable | `CTRL + ALT + SHIFT + F12` (configurable on/off) immediately stops interception, releases held outputs and restores a normal keyboard. It works even when mappings are disabled or paused. |
| Pause all | Keys pass through untouched, engine stays installed. |
| Restore normal keyboard | Stops the hook entirely. |
| Recursion protection | Every injected event carries `dwExtraInfo = "KFLW"`; the hook ignores them, so output can never re-trigger a mapping. |
| Repeat control | Block (default), allow, or throttle auto-repeat with a minimum interval. |
| Conflict detection | Duplicate inputs are highlighted in the mapper, warned about in the editor and confirmed before saving. |
| Hook watchdog | If the hook thread dies, it is reinstalled automatically (up to three attempts) and the UI is notified. |
| Cleanup | Engine stop, emergency stop and app exit release every simulated key and physical modifier state. |
| Backups | The database is backed up before migrations, before a destructive import, and on exit (last 20 kept). |
| Errors | Rotating log in `%APPDATA%\AmueKeyFlow\logs\keyflow.log`; injection failures surface as activity errors and notifications. An unhandled exception or a hard fault writes a crash report beside the log instead of vanishing with the window. |
| Support | **Settings → Diagnostics → Copy diagnostics** copies the version, engine state and the last 40 log lines to the clipboard. Nothing is sent anywhere. |

Windows secure sequences (`Ctrl+Alt+Del`, secure desktop) cannot be intercepted by
user-mode hooks and are never attempted. UAC/elevated windows are discussed under
limitations.

---

## Settings reference (all functional)

The page only shows the options most people change:

**General** — start with Windows, start minimized to tray, minimize to tray, close to tray, log
mapping activity, **Simple mode** (hides the harder tools until you search for them), one tip a day and the welcome.
**Keep screen awake** is on the Dashboard, the Power Plans page and in the
tray menu rather than in Settings.

**Appearance** — eleven themes with clickable live previews (Night, Daylight, Midnight,
Nord, Sand, Carbon, Ocean, Forest, Plum, Mint, Blush) or follow-Windows, six accent colours
(blue, violet, teal, pink, amber, red) and *Reduce motion*, applied immediately and saved.

**Keyboard** — keyboard engine on/off, emergency stop hotkey.

**Shortcuts** — every global shortcut in one list, each with its own button to change it.

**Health check** — looks for common problems, such as a shortcut that another app uses, and offers a **Fix** button.

**Backup** — a full backup with profiles and the settings of every tool, import of a backup or configuration, open the
data folder. Passwords you copied and speech files are not part of it.

A search field at the top finds any setting. Ctrl+Z takes back the last change.

Engine tuning (repeat policy, recording timeout, mapping delay, conflict warnings) and
diagnostics (log level, debug mode) keep safe defaults and are intentionally not exposed
in the UI.

---

## Import / export

Exports are versioned JSON:

```json
{
  "app": "Sidekick",
  "schema": "amue-keyflow-config",
  "version": 1,
  "exported_at": "2026-01-01T12:00:00+00:00",
  "profiles": [
    {
      "name": "Default",
      "description": "",
      "mappings": [
        {
          "name": "Copy",
          "description": "",
          "input": {"mods": ["ctrl"], "key": "b"},
          "output": {"mods": ["ctrl"], "key": "c"},
          "type": "shortcut",
          "trigger": "press",
          "delay": 0,
          "enabled": true
        }
      ]
    }
  ]
}
```

Version 2 files add an optional top-level `app_overrides` list, whose mapping objects are
identical to the ones above:

```json
"app_overrides": [
  {
    "name": "Figma",
    "executable": "figma.exe",
    "enabled": true,
    "mappings": [
      {
        "name": "Save copy",
        "input": {"mods": ["ctrl"], "key": "s"},
        "output": {"mods": ["ctrl", "shift"], "key": "s"},
        "type": "shortcut",
        "trigger": "press",
        "delay": 0,
        "enabled": true
      }
    ]
  }
]
```

Version 1 files still import; they simply contain no overrides.

Validation rejects: non-JSON files, files over 2 MB, unknown schema or newer versions,
unknown keys/types/actions/trigger values, oversized profiles, duplicate profile names,
duplicate inputs inside a profile, duplicate or invalid app overrides, and invalid delays.
Imported data is treated purely as data — nothing is evaluated. Merge is the default; replace requires an additional
confirmation and creates a backup first.

Configuration migration is versioned with `PRAGMA user_version`; newer builds can add
migrations without losing data.

---

## Data locations

| Path | Content |
|---|---|
| `%APPDATA%\AmueKeyFlow\keyflow.db` | SQLite database (profiles, mappings, settings, activity) |
| `%APPDATA%\AmueKeyFlow\backups\` | Automatic database backups |
| `%APPDATA%\AmueKeyFlow\logs\keyflow.log` | Rotating log (5 × 1.5 MB) |
| `%APPDATA%\AmueKeyFlow\logs\crash-*.log` | Traceback from an unhandled exception, written when the app dies (last 10 kept) |
| `%APPDATA%\AmueKeyFlow\logs\faults.log` | `faulthandler` output for hard faults (segfault, abort) |
| `%APPDATA%\AmueKeyFlow\exports\` | Default export location |
| `%APPDATA%\AmueKeyFlow\recordings\` | Voice FX WAV recordings |
| `~/.amue-keyflow/` | The same data folder on Ubuntu/Linux (`~/.config/autostart/amue-keyflow.desktop` holds the start-up entry) |

`AMUE_KEYFLOW_DATA_DIR` overrides the data directory (useful for testing).

---

## Windows limitations

- **Elevated windows** — a non-elevated hook does not see input destined for
  administrator windows (UIPI), and `SendInput` from a medium-integrity process is blocked
  from injecting into elevated processes. Run Sidekick as administrator if you need
  coverage there; the app reports injection failures instead of failing silently.
- **Secure sequences** — `Ctrl+Alt+Del`, the secure desktop, UAC prompts and some
  anti-cheat/protected applications cannot be intercepted or injected by user-mode
  software. Sidekick never attempts to bypass Windows security.
- **Keys Windows does not deliver** — some vendor keys, laptop `Fn` combinations and
  media keys handled by firmware never reach the hook. `F13`–`F24` only work if your
  keyboard or OS actually emits them.
- **Games with kernel anti-cheat** may block or flag user-mode hooks. Use a profile with
  mappings disabled (or exit) for those titles.
- **Remote Desktop / virtual machines** forward keys differently; behaviour can vary.
- **Multiple keyboard layouts** — triggers are virtual-key based, so a mapping for a
  letter follows the active layout; text output is layout-independent.
- **Toggle mode** holds the output keys down until pressed again; it is intentionally
  limited to Key/Shortcut outputs.
- **Modifier-only triggers** are not supported (Windows treats them as state).
- **Hardware remapping** (keyboard firmware, KVM, vendor drivers) happens below Windows
  and cannot be seen or changed by this app.

---

## Ubuntu / Linux notes

Sidekick builds and starts on Ubuntu 24.04 and newer (X11 and Wayland desktops with
Qt 6 support). Linux packages are built from the same source as 3.5.2. What works and what does not:

**Expected to work on Ubuntu**

- Dashboard, Key Mapper (saving mappings), Profiles, Activity, Settings, themes and the
  Voice FX page.
- Tools that use Qt, files or the network: Floating Timer, Find My Mouse spotlight (the
  shake and the button on the page), Soundboard (`paplay`, `pw-play` or `aplay`),
  Performance (CPU, memory and network from `/proc`; no GPU graph), Empty Folders,
  Duplicate Files, Image Compressor, Video Compressor (when `ffmpeg` is installed),
  Screenshot & Record (the page buttons), Dead Pixel Test, Virtual Numpad, Macro Keyboard, App
  Launcher, Clipboard Manager, System Info, Network Speed Test, Storage Analyzer, Word & PDF
  Converter, PDF Tools, Bulk Rename, Folder Sorter, Routines (the steps that do not need Windows), Startup Apps, Planner
  and the Floating Pill (without music, volume and Windows notifications).
- Start with Linux: writes `~/.config/autostart/amue-keyflow.desktop` (XDG autostart).
- Data lives in `~/.amue-keyflow/` (`AMUE_KEYFLOW_DATA_DIR` overrides it).

**Windows-only for now**

- Keyboard interception (`WH_KEYBOARD_LL`) and injection (`SendInput`), so mappings and
  the key tester do not run on Linux; the engine reports that it is stopped.
- Global shortcuts (Alt+Space App Launcher, Print Screen popup, Ctrl+Alt+M), the Explorer
  right-click menu, and the Snipping Tool switch on the Screenshot page.
- App Store, Text Shortcuts, Window Layouts, Voice Typing, Live Captions, Quick Controls, Window Switcher, Screen Time, DNS Switcher, Bandwidth Limiter, Wi-Fi, Power Plans, Caffeine, per-app profile rules,
  the Focus Mode app blocking and the Controller Tester need Windows commands or registry
  values; their pages show a message instead of changing anything.

The 3.5.2 packages were built on Ubuntu 24.04, where all tests passed and the packaged app opened
every page and tool on a virtual display. It was not used on a full Ubuntu desktop with a tray, so
please report problems on the releases page.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| Status is "Engine stopped" | Settings → Keyboard engine on, or Settings → Resume engine. Check the log for hook errors. |
| Mapping exists but nothing happens | Confirm the mapping and profile are enabled, mappings are globally enabled and not paused; check Activity for errors. |
| Output blocked in one app | That window is probably elevated; run Sidekick as administrator. |
| A key no longer works normally | Tray → Disable mappings, or press `CTRL+ALT+SHIFT+F12`; Settings → Restore normal keyboard stops the hook completely. |
| Startup entry missing | Settings → General → Start with Windows; the registry value is `HKCU\…\Run\AmueKeyFlow`. |
| High CPU | The engine is event-driven; idle CPU is near zero. A stuck auto-repeat mapping can be paused via the tray. |

Logs: `%APPDATA%\AmueKeyFlow\logs\keyflow.log`. If the app closed by itself, attach the newest `logs\crash-*.log` (or Settings → Copy diagnostics) to a bug report.

---

## License

Proprietary — © 2026 Amue, all rights reserved. See `LICENSE`.

- You may download and use the official, unmodified installer on your own computer.
- You may **not** copy, modify, redistribute, repackage or ship the app, its source or
  any part of it without written permission from Amue.
- Bundled Sidekick Sans and Sidekick Display fonts: made from Google Sans Flex, with a few
  arrows from Inter. Both are under the SIL Open Font License 1.1.
- Bundled Sidekick Icons font: a subset of Material Symbols, Apache License 2.0.
