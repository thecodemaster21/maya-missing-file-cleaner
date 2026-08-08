{\rtf1\ansi\ansicpg1252\cocoartf2870
\cocoatextscaling0\cocoaplatform0{\fonttbl\f0\fswiss\fcharset0 Helvetica;}
{\colortbl;\red255\green255\blue255;}
{\*\expandedcolortbl;;}
\paperw11900\paperh16840\margl1440\margr1440\vieww19140\viewh8400\viewkind0
\pard\tx720\tx1440\tx2160\tx2880\tx3600\tx4320\tx5040\tx5760\tx6480\tx7200\tx7920\tx8640\pardirnatural\partightenfactor0

\f0\fs24 \cf0 # Maya Missing File Cleaner\
\
A standalone PySide UI tool for **Autodesk Maya** that opens heavy Maya scenes safely by suspending viewport redraws and automatically stripping broken texture file paths.\
\
![Maya Tool Preview](https://raw.githubusercontent.com/thecodemaster21/maya-missing-file-cleaner/main/preview.png)\
\
## Features\
\
- **Cross-Version Compatibility:** Supports Maya 2018 through 2026+ (Python 2.7, Python 3, PySide2, and PySide6).\
- **Viewport Optimization:** Forces Bounding Box display mode and suspends viewport refresh during scene loading to prevent crashes.\
- **Path Cleanup:** Detects non-existent file paths on `file` nodes and clears the `fileTextureName` attribute without breaking shader assignments.\
- **Detailed Report:** Displays affected nodes, connected materials, and missing file paths inside a structured list.\
\
## Installation & Usage\
\
1. Open Autodesk Maya.\
2. Open the **Script Editor** (Python tab).\
3. Paste the contents of `missing_file_cleaner.py` and click **Execute**.\
\
### Launching via Python Command\
```python\
import missing_file_cleaner\
missing_file_cleaner.show_cleaner_ui()}