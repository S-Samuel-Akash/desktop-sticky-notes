# Desktop Sticky Notes

A frameless, transparent Windows desktop sticky notes app built with PyQt6 and WebEngine. Includes a paper-crumple discard animation, synthesized rustle sound, and a grilled metal dustbin that stacks discarded paper balls.

## Overview
**Desktop Sticky Notes** is a lightweight, frameless desktop overlay utility for Windows built with **Python**, **PyQt6**, and **PyQt6-WebEngine**. It embeds interactive sticky notes directly onto your desktop workspace with zero window chrome or taskbar clutter. When a task is completed, discarding a note triggers a tactile paper-crumple animation paired with synthesized rustle audio as the crumpled note drops into and stacks inside a corner metal mesh dustbin.

---

## Key Features
- **Frameless Desktop Overlay:** Borderless, always-accessible sticky note canvas rendered directly over your desktop wallpaper without distracting title bars or menus.
- **Interactive Rich Rendering:** Powered by `PyQt6-WebEngine` for smooth, modern UI rendering and responsive text editing.
- **Physics-Style Discard Animation:** Marking a note as complete crumples the note and sends it into the corner metal mesh dustbin where discarded notes visually accumulate.
- **Synthesized Audio Feedback:** Built-in paper-rustle sound effect enhances the discard interaction without requiring external media packs.
- **Silent Background Execution:** Runs via `.pyw` (Python windowed mode), keeping your desktop clean with no persistent terminal or console window.
- **Minimal Footprint:** Easy to run directly from source with only two external Python dependencies.

---

## Architecture & Tech Stack
| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Core Language** | Python 3.10+ | Application logic and process management |
| **Desktop Framework** | `PyQt6` | Native Windows windowing, frameless overlay, and event loop |
| **Rendering Engine** | `PyQt6-WebEngine` | HTML/CSS/JS-backed note UI, animations, and dustbin view |
| **Target Platform** | Windows 10 / 11 (64-bit) | Native desktop overlay integration |

---

## Repository Structure
text
desktop-sticky-notes/
├── .gitignore          # Excludes local caches, virtual environments, and temp files
├── README.md           # Project documentation, preview, and usage guide
├── screenshot.png      # Application desktop preview image
└── sticky_notes.pyw    # Main application entry point (windowless Python script)


## How to Download the Files

You can download the **Desktop Sticky Notes** project files directly from this repository using any of the three methods below.

### Method 1: Download the Entire Repository as a ZIP (Easiest — No Git Required)
1. Scroll to the top of the repository page (`https://github.com/S-Samuel-Akash/desktop-sticky-notes`).
2. Click the green **`<> Code`** button located above the file list on the right.
3. From the dropdown menu, click **`Download ZIP`**.
4. Open **File Explorer** (`Win + E`) and go to your **Downloads** folder.
5. Right-click **`desktop-sticky-notes-main.zip`** and select **`Extract All...`**
6. Choose a permanent folder on your computer (for example, `C:\Users\<YourUsername>\desktop-sticky-notes`) and click **`Extract`**.
7. Open the extracted folder and verify that you can see **`sticky_notes.pyw`**, **`README.md`**, and **`screenshot.png`**.

---

### Method 2: Download Only the App File (`sticky_notes.pyw`)
1. In the file list at the top of this repository, click directly on **`sticky_notes.pyw`**.
2. In the top-right corner of the code viewer, click the **Download raw file** icon (the downward arrow **`↓`** next to **`Raw`**).
3. Choose a folder on your PC and click **`Save`**.
4. Confirm the file is saved as **`sticky_notes.pyw`** (and not `sticky_notes.pyw.txt`).

---

### Method 3: Clone the Repository Using Git (Recommended for Developers)
1. Open **PowerShell** (`Win + X` → **Terminal**).
2. Run the following commands to clone the repository and move into the project folder:
   ```powershell
   git clone [https://github.com/S-Samuel-Akash/desktop-sticky-notes.git](https://github.com/S-Samuel-Akash/desktop-sticky-notes.git)
   cd desktop-sticky-notes


## Preview
![Desktop Sticky Notes Screenshot](screenshot.png)

## Demo Video
[demo .mp4-edited.webm](https://github.com/user-attachments/assets/e0c1a1ef-91c2-4f7b-b4f8-7c21cd374f25)


Author
S. Samuel Akash

GitHub: @S-Samuel-Akash
