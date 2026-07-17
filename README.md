<p align="center">
  <img src="https://img.shields.io/badge/Elden%20Ring-Deflect%20Me%20Not-gold?style=for-the-badge&logo=elden-ring" alt="Elden Ring">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python" alt="Python">
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows" alt="Windows">
</p>

<h1 align="center">Deflect Me Not Configurator</h1>

<p align="center"><strong>Lightweight desktop GUI for editing the <a href="https://github.com/ividyon/EldenRingHKS">Deflect Me Not</a> mod configuration</strong></p>

---

## About

**DFN Configurator** is a single-file desktop application that provides a visual interface for editing `c0000.hks` configuration variables of the "Deflect Me Not" mod for Elden Ring. No more manually editing a 32,000-line script file — tweak every setting through checkboxes and spinboxes, with tooltips pulled directly from the mod's comments.

<p align="center">
  <img src="https://img.shields.io/badge/Parses-78%20Config%20Vars-brightgreen?style=flat-square" alt="78 vars">
  <img src="https://img.shields.io/badge/Sections-10-blueviolet?style=flat-square" alt="10 sections">
  <img src="https://img.shields.io/badge/Size-~10MB-lightgrey?style=flat-square" alt="10MB">
</p>

---

## Features

<table>
<tr><td><b>Auto-detection</b></td><td>Finds <code>c0000.hks</code> on your Desktop or Steam folder automatically</td></tr>
<tr><td><b>Organized Sections</b></td><td>78 parameters grouped into 10 logical sections (DEFLECT, PLAYER, ENEMY, etc.)</td></tr>
<tr><td><b>Smart Controls</b></td><td>Boolean toggles become checkboxes (24), numeric values become spinboxes (54)</td></tr>
<tr><td><b>Inline Tooltips</b></td><td>Hover any variable name to see the original mod comments explaining what it does</td></tr>
<tr><td><b>Safe Saves</b></td><td>Only modified values are written back • Auto <code>.bak</code> backup before overwrite</td></tr>
<tr><td><b>Zero Dependencies</b></td><td>Uses Python 3.8+ standard library only (<code>tkinter</code>, <code>json</code>, <code>re</code>, <code>shutil</code>)</td></tr>
<tr><td><b>Portable exe</b></td><td>Pre-built single <code>.exe</code> — no Python required</td></tr>
</table>

---

## Download

### Portable Executable (Recommended)

Download `DFN-Configurator.exe` from the **[Releases page](../../releases)**.

Double-click to run. No installation, no dependencies.

### Run from Source

```bash
git clone https://github.com/prfctcondition/DFN-Configurator.git
cd DFN-Configurator
python configurator.py
```

Requires **Python 3.8+**. No additional libraries needed.

---

## Usage

1. **Launch** the app. It will auto-detect `c0000.hks` on your Desktop or in the default Steam path:
   ```
   D:\SteamLibrary\steamapps\common\ELDEN RING\Game\mod\action\script\c0000.hks
   ```

2. **Browse** manually if needed — click `Обзор` and select your file.

3. **Edit** — checkboxes for on/off toggles, spinboxes for numeric values. Hover over variable names for detailed tooltip descriptions.

4. **Save** — `Сохранить` overwrites the original file (a `.bak` backup is created automatically).  
   `Сохранить как...` exports to a different location.

---

## Sections Covered

| Section | Parameters | Examples |
|---|---|---|
| **SHORTCUTS** | 1 | Button combo mode switching |
| **DEFLECT** | 31 | Timing, damage, VFX, animation style, pushback, attack counter |
| **DEFLECT ACCUMULATE** | 9 | Stack bonuses, attack/power/defense multipliers |
| **ACTION CANCEL** | 6 | Guard/evasion/jump cancel, stamina cost |
| **MOVEMENT & ACTIONS** | 6 | Animation swaps, sprinting, speed, jump height |
| **GAMEPLAY** | 4 | String Master mechanic (Lady Butterfly style) |
| **PLAYER** | 10 | Rune gain, auto-revive, regen, equip load, arrow distance |
| **TORRENT** | 1 | Infinite air jumps |
| **ENEMY** | 6 | Alert range, vision/hearing, confusion status |
| **MOVESETS** | 4 | Custom combo tables, guard stance, cooldown multiplier |

---

## Building from Source

```bash
# Install PyInstaller
pip install pyinstaller

# Build single-file exe
pyinstaller --onefile --windowed --name "DFN-Configurator" configurator.py
```

Or simply run `build.bat`.

---

## File Safety

- **Only `DMN_*` variable values are modified** — all 32,000+ other lines (constants, functions, animations) remain untouched
- **Backup is created before every save** — `c0000.hks.bak` alongside the original file
- **Path persistence** — selected file path is saved in `config.json` alongside the executable

---

## Credits

- **Deflect Me Not** mod by [Vawser, ivi, Exelot, AshenOne, Kirnifr, Halvard](https://github.com/ividyon/EldenRingHKS)
- **Configurator** by [prfctcondition](https://github.com/prfctcondition)

---

## License

MIT
