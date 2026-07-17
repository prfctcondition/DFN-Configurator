<p align="center">
  <img src="https://img.shields.io/badge/Elden%20Ring-Deflect%20Me%20Not-gold?style=for-the-badge" alt="Elden Ring">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python" alt="Python">
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows" alt="Windows">
</p>

<h1 align="center">Deflect Me Not Configurator</h1>

<p align="center"><strong>Desktop GUI for editing the <a href="https://github.com/ividyon/EldenRingHKS">Deflect Me Not</a> mod configuration (Elden Ring)</strong></p>

<p align="center">
  <img src="https://img.shields.io/badge/Variables-78-brightgreen?style=flat-square" alt="78 vars">
  <img src="https://img.shields.io/badge/Sections-10-blueviolet?style=flat-square" alt="10 sections">
  <img src="https://img.shields.io/badge/Theme-Elden%20Ring%20Dark-gold?style=flat-square" alt="theme">
  <img src="https://img.shields.io/badge/Size-~10MB-lightgrey?style=flat-square" alt="10MB">
</p>

---

## About

**DFN Configurator** provides a visual interface for editing `c0000.hks` — the configuration file of the "Deflect Me Not" mod. No more scrolling through 32,000 lines of script — every setting is presented with checkboxes, dropdowns, and spinboxes, complete with tooltips pulled directly from the mod's comments.

Styled with a dark Elden Ring theme: deep brown background, gold accents, parchment-colored text.

---

## Features

| | |
|---|---|
| **Auto-detection** | Finds `c0000.hks` on your Desktop or Steam folder |
| **Organized Sections** | 78 parameters grouped into 10 sections |
| **Smart Controls** | 11 checkboxes, 23 dropdowns (mode selectors), 44 spinboxes |
| **Mode Labels from Comments** | Dropdowns display mode descriptions parsed from the script |
| **Inline Tooltips** | Hover any variable or dropdown to see the full mod comment |
| **Safe Saves** | Only changed values are written back · Auto `.bak` backup |
| **Zero Dependencies** | Python 3.8+ stdlib only (`tkinter`, `json`, `re`, `shutil`) |
| **Portable** | Single `.exe` — no Python required |

---

## Download

### Portable Executable

Download `DFN-Configurator.exe` from the **[Releases page](../../releases)**.

Double-click to run. No installation needed.

### Run from Source

```bash
git clone https://github.com/prfctcondition/DFN-Configurator.git
cd DFN-Configurator
python configurator.py
```

Requires **Python 3.8+**. No additional libraries.

---

## Usage

1. **Launch** — auto-detects `c0000.hks` on your Desktop or at the default Steam path:
   ```
   D:\SteamLibrary\steamapps\common\ELDEN RING\Game\mod\action\script\c0000.hks
   ```

2. **Browse** manually — click `Обзор` if needed.

3. **Edit** — checkboxes, dropdowns with readable mode labels, and spinboxes. Hover for tooltips.

4. **Save** — `Сохранить` writes back (`.bak` auto-created), `Сохранить как...` exports to any folder.

---

## Sections

| Section | Vars | Examples |
|---|---|---|
| **SHORTCUTS** | 1 | Button combo switching |
| **DEFLECT** | 31 | Timing, damage, VFX, animation style, pushback, attack counter |
| **DEFLECT ACCUMULATE** | 9 | Stack bonuses, multipliers |
| **ACTION CANCEL** | 6 | Guard/evasion/jump cancel, stamina |
| **MOVEMENT & ACTIONS** | 6 | Animation swaps, sprinting, speed, jump |
| **GAMEPLAY** | 4 | String Master (Lady Butterfly) |
| **PLAYER** | 10 | Runes, auto-revive, regen, equip load |
| **TORRENT** | 1 | Infinite air jumps |
| **ENEMY** | 6 | Alert range, vision, confusion status |
| **MOVESETS** | 4 | Custom combos, guard stance, cooldown |

---

## Building from Source

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "DFN-Configurator" configurator.py
```

Or run `build.bat`.

---

## File Safety

- Only `DMN_*` variable values are modified — all 32,000+ other lines remain untouched
- Backup created before every save: `c0000.hks.bak`
- Selected file path persisted in `config.json`

---

## Credits

- **Deflect Me Not** mod by [Vawser, ivi, Exelot, AshenOne, Kirnifr, Halvard](https://github.com/ividyon/EldenRingHKS)
- **Configurator** by [prfctcondition](https://github.com/prfctcondition)

---

## License

MIT
