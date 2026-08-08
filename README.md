# Maya Missing File Cleaner (v2.1)

An intuitive, production-ready PySide tool for **Autodesk Maya** that eliminates missing file texture paths upon scene opening—preventing viewport crashes and long scene load times.

---

## 📸 Preview & UI Overview

<p align="center">
  <img src="https://raw.githubusercontent.com/thecodemaster21/maya-missing-file-cleaner/main/assets/preview.png" alt="Missing File Cleaner Interface Overview" width="850">
</p>

---

## ✨ Features

- **Viewport Optimization:** Automatically sets display mode to Bounding Box and suspends viewport refresh during scene load to handle corrupt or heavy scenes safely.
- **Automated Missing Path Stripping:** Scans all `file` nodes upon opening, identifies missing/invalid texture paths on disk, and clears the path attribute without breaking downstream material connections.
- **Structured Report Window:** Displays a detailed `QTreeWidget` breakdown of affected file nodes, connected shader materials, and removed file paths.
- **Cross-Version Support:** Fully compatible with PySide2 (Maya 2018–2024 / Python 2.7 & 3) and PySide6 (Maya 2025+).

---

## 🚀 Quick Start

### Option 1: Direct Execution via Script Editor
1. Open Autodesk Maya.
2. Open the **Script Editor** (`Windows > General Editors > Script Editor`).
3. Switch to a **Python** tab.
4. Copy and paste the entire code from [`missing_file_cleaner.py`](missing_file_cleaner.py).
5. Click **Execute** (or press `Ctrl + Enter`).

### Option 2: Run as a Module
Save `missing_file_cleaner.py` in your Maya scripts directory (`Documents/maya/scripts/`), then run:

```python
import missing_file_cleaner
missing_file_cleaner.show_cleaner_ui()