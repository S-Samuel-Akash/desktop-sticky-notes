import sys
import os
import json
from PyQt6.QtCore import Qt, pyqtSlot, QObject, QFile, QIODevice
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebChannel import QWebChannel

SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "desktop_notes_v2.json")

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<link href="https://fonts.googleapis.com/css2?family=Caveat:wght@500;600&display=swap" rel="stylesheet">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 100%; height: 100%;
    overflow: hidden;
    background: transparent !important;
    user-select: none;
  }

  #layer {
    position: relative;
    width: 100vw;
    height: 100vh;
    background: transparent;
  }

  /* Sticky Note Card */
  .note {
    position: absolute;
    width: 245px;
    height: 235px;
    padding: 30px 16px 28px 16px;
    border-radius: 2px 2px 6px 2px;
    box-shadow:
      0 14px 26px rgba(0,0,0,0.28),
      0 2px 5px rgba(0,0,0,0.18),
      inset 0 -18px 22px rgba(0,0,0,0.05);
    transform-origin: center center;
    cursor: grab;
    z-index: 10;
  }

  .note:active { cursor: grabbing; }

  .note::after {
    content: "";
    position: absolute;
    bottom: 6px;
    right: 6px;
    width: 65%;
    height: 18px;
    box-shadow: 0 12px 14px rgba(0,0,0,0.35);
    transform: rotate(3deg);
    z-index: -1;
    pointer-events: none;
  }

  .pin {
    position: absolute;
    top: -6px;
    left: 50%;
    transform: translateX(-50%);
    width: 16px;
    height: 16px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 30%, #6ee7b7, #16a34a 55%, #14532d);
    box-shadow: 0 4px 6px rgba(0,0,0,0.45);
    pointer-events: none;
    z-index: 3;
  }

  .top-actions {
    position: absolute;
    top: 7px;
    right: 7px;
    display: flex;
    gap: 5px;
    z-index: 4;
  }

  .icon-btn {
    width: 25px;
    height: 25px;
    border: none;
    border-radius: 50%;
    background: rgba(255,255,255,0.88);
    color: #374151;
    font-size: 14px;
    font-weight: 700;
    cursor: pointer;
    box-shadow: 0 2px 5px rgba(0,0,0,0.18);
    display: flex;
    align-items: center;
    justify-content: center;
    transition: transform 0.15s ease, background 0.15s ease, color 0.15s ease;
  }

  .icon-btn:hover { transform: scale(1.12); }
  .icon-btn.done:hover { background: #16a34a; color: #fff; }
  .icon-btn.add:hover { background: #2563eb; color: #fff; }

  textarea {
    width: 100%;
    height: 100%;
    border: none;
    outline: none;
    resize: none;
    background: transparent;
    font-family: 'Caveat', 'Segoe Print', cursive;
    font-size: 26px;
    line-height: 1.2;
    color: #1f2937;
    user-select: text;
    cursor: text;
  }

  textarea::placeholder { color: rgba(31,41,55,0.45); }

  .colors {
    position: absolute;
    bottom: 9px;
    left: 12px;
    display: flex;
    gap: 6px;
    z-index: 4;
  }

  .dot {
    width: 13px;
    height: 13px;
    border-radius: 50%;
    border: 1.5px solid rgba(0,0,0,0.18);
    cursor: pointer;
    transition: transform 0.15s ease;
  }

  .dot:hover { transform: scale(1.25); }

  /* Flying Crumpled Ball */
  .flying-ball {
    position: fixed;
    width: 34px;
    height: 34px;
    border-radius: 46% 54% 38% 62% / 44% 58% 40% 56%;
    box-shadow: inset -4px -5px 8px rgba(0,0,0,0.32), inset 3px 3px 6px rgba(255,255,255,0.45), 0 8px 14px rgba(0,0,0,0.3);
    pointer-events: none;
    z-index: 9999;
  }

  /* MacBook-style Grilled Metal Mesh Dustbin */
  #dustbin {
    position: fixed;
    right: 34px;
    bottom: 34px;
    width: 108px;
    height: 126px;
    z-index: 500;
    cursor: pointer;
    transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
  }

  #dustbin:hover {
    transform: scale(1.06);
  }

  #dustbin.bounce {
    animation: binBounce 0.35s cubic-bezier(0.28, 0.84, 0.42, 1);
  }

  @keyframes binBounce {
    0%   { transform: scale(1); }
    40%  { transform: scale(1.12, 0.9); }
    75%  { transform: scale(0.96, 1.05); }
    100% { transform: scale(1); }
  }

  .bin-body {
    position: relative;
    width: 100%;
    height: 100%;
  }

  /* Container where discarded paper balls pile up inside the mesh */
  #trashPile {
    position: absolute;
    bottom: 8px;
    left: 16px;
    right: 16px;
    top: 20px;
    overflow: hidden;
    clip-path: polygon(0% 0%, 100% 0%, 89% 100%, 11% 100%);
    z-index: 2;
  }

  .paper-ball {
    position: absolute;
    width: 24px;
    height: 22px;
    border-radius: 44% 56% 48% 52% / 56% 40% 60% 44%;
    box-shadow:
      inset -3px -4px 6px rgba(0,0,0,0.38),
      inset 3px 3px 5px rgba(255,255,255,0.5),
      0 2px 4px rgba(0,0,0,0.35);
    border: 1px solid rgba(0,0,0,0.16);
  }

  .bin-svg {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    z-index: 3;
    pointer-events: none;
    filter: drop-shadow(0 8px 14px rgba(0,0,0,0.42));
  }

  .bin-back-svg {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    z-index: 1;
    pointer-events: none;
  }

  #binCount {
    position: absolute;
    top: -6px;
    right: -4px;
    min-width: 22px;
    height: 22px;
    padding: 0 6px;
    border-radius: 999px;
    background: #dc2626;
    color: #fff;
    font-family: 'Segoe UI', sans-serif;
    font-size: 11px;
    font-weight: 700;
    display: none;
    align-items: center;
    justify-content: center;
    box-shadow: 0 2px 6px rgba(0,0,0,0.35);
    z-index: 6;
  }
</style>
</head>
<body>
  <div id="layer">
    <!-- Realistic Grilled Metal Dustbin -->
    <div id="dustbin" title="Discarded notes (Click to empty bin)">
      <div id="binCount">0</div>
      <div class="bin-body">
        <!-- Back inner metal mesh & dark interior -->
        <svg class="bin-back-svg" viewBox="0 0 110 130">
          <defs>
            <linearGradient id="rimGrad" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stop-color="#9ca3af"/>
              <stop offset="35%" stop-color="#f3f4f6"/>
              <stop offset="70%" stop-color="#6b7280"/>
              <stop offset="100%" stop-color="#374151"/>
            </linearGradient>
            <linearGradient id="interiorGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#1f2937" stop-opacity="0.72"/>
              <stop offset="100%" stop-color="#09090b" stop-opacity="0.88"/>
            </linearGradient>
          </defs>
          <polygon points="11,16 99,16 86,120 24,120" fill="url(#interiorGrad)" />
          <ellipse cx="55" cy="16" rx="44" ry="8" fill="#18181b" stroke="url(#rimGrad)" stroke-width="3.5" />
        </svg>

        <!-- Crumpled Paper Balls live inside here -->
        <div id="trashPile"></div>

        <!-- Front Grilled Metal Wireframe Mesh -->
        <svg class="bin-svg" viewBox="0 0 110 130">
          <defs>
            <linearGradient id="wireGrad" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stop-color="#d1d5db"/>
              <stop offset="45%" stop-color="#f9fafb"/>
              <stop offset="100%" stop-color="#6b7280"/>
            </linearGradient>
            <pattern id="metalGrid" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
              <path d="M 8 0 L 0 0 0 8" fill="none" stroke="rgba(229,231,235,0.52)" stroke-width="1.2"/>
            </pattern>
          </defs>
          <!-- Wire mesh overlay so you can see the paper balls inside -->
          <polygon points="11,16 99,16 86,120 24,120" fill="url(#metalGrid)" stroke="url(#wireGrad)" stroke-width="2.6"/>
          <!-- Vertical metallic ribs -->
          <line x1="28" y1="22" x2="34" y2="120" stroke="rgba(243,244,246,0.45)" stroke-width="1.4"/>
          <line x1="46" y1="24" x2="48" y2="120" stroke="rgba(243,244,246,0.45)" stroke-width="1.4"/>
          <line x1="64" y1="24" x2="62" y2="120" stroke="rgba(243,244,246,0.45)" stroke-width="1.4"/>
          <line x1="82" y1="22" x2="76" y2="120" stroke="rgba(243,244,246,0.45)" stroke-width="1.4"/>
          <!-- Metallic top rim & solid bottom base -->
          <path d="M 11 16 A 44 8 0 0 0 99 16" fill="none" stroke="url(#wireGrad)" stroke-width="4.2"/>
          <ellipse cx="55" cy="120" rx="31" ry="5" fill="#4b5563" stroke="#9ca3af" stroke-width="1.8"/>
        </svg>
      </div>
    </div>
  </div>

  <script src="qrc:///qtwebchannel/qwebchannel.js"></script>
  <script>
    const layer = document.getElementById('layer');
    const dustbin = document.getElementById('dustbin');
    const trashPile = document.getElementById('trashPile');
    const binCount = document.getElementById('binCount');

    const DEFAULT_BG = 'linear-gradient(160deg,#fff59d,#f7e463)';
    let state = { notes: [], trash: [] };
    let topZ = 20;
    let pyBridge = null;

    function playCrumpleSound() {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return;
      const ctx = new AudioCtx();
      const duration = 0.34;
      const bufferSize = Math.floor(ctx.sampleRate * duration);
      const buffer = ctx.createBuffer(1, bufferSize, ctx.sampleRate);
      const data = buffer.getChannelData(0);

      for (let i = 0; i < bufferSize; i++) {
        const t = i / bufferSize;
        const env = Math.sin(t * Math.PI) * (1 - t * 0.2);
        const burst = Math.random() > 0.88 ? (Math.random() * 2 - 1) * 1.4 : (Math.random() * 0.5 - 0.25);
        data[i] = burst * env * 0.42;
      }

      const src = ctx.createBufferSource();
      src.buffer = buffer;

      const filter = ctx.createBiquadFilter();
      filter.type = 'bandpass';
      filter.frequency.setValueAtTime(2100, ctx.currentTime);
      filter.frequency.exponentialRampToValueAtTime(750, ctx.currentTime + duration);
      filter.Q.value = 1.1;

      src.connect(filter);
      filter.connect(ctx.destination);
      src.start();
    }

    function save() {
      if (pyBridge) {
        pyBridge.saveState(JSON.stringify(state));
      }
    }

    function renderTrashPile() {
      trashPile.innerHTML = '';
      state.trash.forEach((item, idx) => {
        const ball = document.createElement('div');
        ball.className = 'paper-ball';
        ball.style.background = item.bg || DEFAULT_BG;
        // Stack balls naturally from the bottom of the dustbin upward
        const col = idx % 3;
        const row = Math.floor(idx / 3);
        const jitterX = ((idx * 17) % 10) - 5;
        const jitterY = ((idx * 13) % 6) - 3;
        ball.style.left = `${8 + col * 20 + jitterX}px`;
        ball.style.bottom = `${2 + row * 15 + jitterY}px`;
        ball.style.transform = `rotate(${(idx * 47) % 360}deg)`;
        trashPile.appendChild(ball);
      });

      if (state.trash.length > 0) {
        binCount.style.display = 'flex';
        binCount.textContent = state.trash.length;
      } else {
        binCount.style.display = 'none';
      }
    }

    function animateIntoDustbin(noteEl, noteData) {
      playCrumpleSound();
      const noteRect = noteEl.getBoundingClientRect();
      const binRect = dustbin.getBoundingClientRect();

      // Immediately remove note from active state & screen
      state.notes = state.notes.filter(n => n.id !== noteData.id);
      noteEl.remove();
      save();

      // Create flying crumpled ball at note's center
      const ball = document.createElement('div');
      ball.className = 'flying-ball';
      ball.style.background = noteData.bg || DEFAULT_BG;
      const startX = noteRect.left + noteRect.width / 2 - 17;
      const startY = noteRect.top + noteRect.height / 2 - 17;
      const targetX = binRect.left + binRect.width / 2 - 17;
      const targetY = binRect.top + 28;

      ball.style.left = `${startX}px`;
      ball.style.top = `${startY}px`;
      layer.appendChild(ball);

      // Smooth parabolic arc animation straight into the metal dustbin
      const duration = 560;
      const startTime = performance.now();

      function step(now) {
        const t = Math.min(1, (now - startTime) / duration);
        // Parabolic lift upward, then drop straight into bin mouth
        const easeX = t;
        const arcLift = Math.sin(t * Math.PI) * 140;
        const x = startX + (targetX - startX) * easeX;
        const y = startY + (targetY - startY) * (t * t) - arcLift;
        const rot = t * 520;
        const scale = 1.6 - 0.85 * t;

        ball.style.left = `${x}px`;
        ball.style.top = `${y}px`;
        ball.style.transform = `rotate(${rot}deg) scale(${scale})`;

        if (t < 1) {
          requestAnimationFrame(step);
        } else {
          ball.remove();
          state.trash.push({ id: noteData.id, bg: noteData.bg || DEFAULT_BG });
          save();
          renderTrashPile();
          dustbin.classList.remove('bounce');
          void dustbin.offsetWidth;
          dustbin.classList.add('bounce');
        }
      }
      requestAnimationFrame(step);
    }

    function createNoteElement(noteData, focus = false) {
      const el = document.createElement('div');
      el.className = 'note';
      el.style.left = `${noteData.x}px`;
      el.style.top = `${noteData.y}px`;
      el.style.background = noteData.bg || DEFAULT_BG;
      el.style.zIndex = ++topZ;

      el.innerHTML = `
        <div class="pin"></div>
        <div class="top-actions">
          <button class="icon-btn add" title="New sticky note">+</button>
          <button class="icon-btn done" title="Crumple & throw in dustbin">✓</button>
        </div>
        <textarea placeholder="Write something..."></textarea>
        <div class="colors">
          <div class="dot" data-bg="linear-gradient(160deg,#fff59d,#f7e463)" style="background:#f7e463"></div>
          <div class="dot" data-bg="linear-gradient(160deg,#ffcc80,#ffb74d)" style="background:#ffb74d"></div>
          <div class="dot" data-bg="linear-gradient(160deg,#f8bbd0,#f48fb1)" style="background:#f48fb1"></div>
          <div class="dot" data-bg="linear-gradient(160deg,#b3e5fc,#81d4fa)" style="background:#81d4fa"></div>
          <div class="dot" data-bg="linear-gradient(160deg,#c8e6c9,#a5d6a7)" style="background:#a5d6a7"></div>
        </div>
      `;

      const textarea = el.querySelector('textarea');
      textarea.value = noteData.text || '';
      textarea.addEventListener('input', () => {
        noteData.text = textarea.value;
        save();
      });
      textarea.addEventListener('mousedown', () => {
        el.style.zIndex = ++topZ;
      });

      el.querySelector('.add').addEventListener('click', (e) => {
        e.stopPropagation();
        spawnNewNote(noteData.x + 40, noteData.y + 30);
      });

      el.querySelector('.done').addEventListener('click', (e) => {
        e.stopPropagation();
        animateIntoDustbin(el, noteData);
      });

      el.querySelectorAll('.dot').forEach(dot => {
        dot.addEventListener('click', (e) => {
          e.stopPropagation();
          noteData.bg = dot.dataset.bg;
          el.style.background = noteData.bg;
          save();
        });
      });

      // Drag note anywhere on the desktop
      let dragging = false, offX = 0, offY = 0;
      el.addEventListener('mousedown', (e) => {
        if (e.target === textarea || e.target.closest('.top-actions') || e.target.classList.contains('dot')) return;
        dragging = true;
        el.style.zIndex = ++topZ;
        offX = e.clientX - el.offsetLeft;
        offY = e.clientY - el.offsetTop;
      });

      window.addEventListener('mousemove', (e) => {
        if (!dragging) return;
        noteData.x = Math.max(0, Math.min(window.innerWidth - 250, e.clientX - offX));
        noteData.y = Math.max(0, Math.min(window.innerHeight - 240, e.clientY - offY));
        el.style.left = `${noteData.x}px`;
        el.style.top = `${noteData.y}px`;
      });

      window.addEventListener('mouseup', () => {
        if (dragging) {
          dragging = false;
          save();
        }
      });

      layer.appendChild(el);
      if (focus) setTimeout(() => textarea.focus(), 20);
    }

    function spawnNewNote(x = 220, y = 160) {
      const noteData = {
        id: Date.now().toString(36) + Math.random().toString(36).slice(2, 6),
        x: Math.min(x, window.innerWidth - 280),
        y: Math.min(y, window.innerHeight - 280),
        text: '',
        bg: DEFAULT_BG
      };
      state.notes.push(noteData);
      save();
      createNoteElement(noteData, true);
    }

    // Click the dustbin to empty it (and if there are no notes left, double-clicking spawns a new note)
    dustbin.addEventListener('click', () => {
      if (state.trash.length > 0) {
        state.trash = [];
        save();
        renderTrashPile();
      } else {
        spawnNewNote(240, 180);
      }
    });

    // Connect to Python bridge
    new QWebChannel(qt.webChannelTransport, (channel) => {
      pyBridge = channel.objects.bridge;
      pyBridge.loadState((raw) => {
        if (raw) {
          try {
            const parsed = JSON.parse(raw);
            state.notes = parsed.notes || [];
            state.trash = parsed.trash || [];
          } catch (e) {}
        }
        renderTrashPile();
        if (state.notes.length === 0) {
          spawnNewNote(240, 160);
        } else {
          state.notes.forEach(n => createNoteElement(n, false));
        }
      });
    });
  </script>
</body>
</html>
"""


class Bridge(QObject):
    @pyqtSlot(str)
    def saveState(self, raw):
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            f.write(raw)

    @pyqtSlot(result=str)
    def loadState(self):
        if os.path.exists(SAVE_FILE):
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                return f.read()
        return ""


class DesktopStickyOverlay(QMainWindow):
    def __init__(self):
        super().__init__()
        # Transparent, frameless, stays behind active apps (sits on your wallpaper)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowStaysOnBottomHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        # Cover full screen so notes can be dragged anywhere and fly straight into the corner dustbin
        screen = QApplication.primaryScreen().availableGeometry()
        self.setGeometry(screen)

        self.view = QWebEngineView(self)
        self.view.page().setBackgroundColor(QColor(0, 0, 0, 0))
        self.view.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.view.setStyleSheet("background: transparent;")

        self.channel = QWebChannel()
        self.bridge = Bridge()
        self.channel.registerObject("bridge", self.bridge)
        self.view.page().setWebChannel(self.channel)

        qfile = QFile(":/qtwebchannel/qwebchannel.js")
        qwebchannel_js = ""
        if qfile.open(QIODevice.OpenModeFlag.ReadOnly):
            qwebchannel_js = bytes(qfile.readAll()).decode("utf-8")
            qfile.close()

        patched_html = HTML.replace(
            '<script src="qrc:///qtwebchannel/qwebchannel.js"></script>',
            f"<script>{qwebchannel_js}</script>",
        )
        self.view.setHtml(patched_html)
        self.setCentralWidget(self.view)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = DesktopStickyOverlay()
    win.show()
    sys.exit(app.exec())