# 🗡️ BARDORA — A 2.5D Adventure Game

<div align="center">
  <img src="acaecee7-7359-4355-af42-931cd5691f72.png" alt="Bardora Main Screen" width="100%" style="border-radius: 15px; margin-bottom: 20px;">
</div>

<div align="center">

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pygame](https://img.shields.io/badge/Pygame-2.x-00D162?style=for-the-badge&logo=python&logoColor=white)
![Genre](https://img.shields.io/badge/Genre-2.5D%20Adventure-FF6B6B?style=for-the-badge)
[![Free Palestine](https://img.shields.io/badge/Free-Palestine-CE1126?labelColor=000000&color=007A3D&style=for-the-badge)](#support-palestine)

</div>

---

## 🌍 About

**Bardora** is a 2.5D adventure game built entirely in **Python** using **Pygame**. The game uses **Y-Sort rendering** to create a sense of depth — characters walking behind trees or buildings are occluded naturally, just like classic adventure RPGs.

The game features a **5-Chapter Storyline** centered around the mysterious "Shadow Crystal".

### ✨ Features

| Feature | Description |
|---------|-------------|
| 📜 **Story & Quests** | Full quest system with named NPCs, cinematic dialog, and objectives |
| ⚔️ **Combat System** | Real-time combat with player attacks, enemies (Skeletons, Slimes), and loot |
| 🏠 **House Interiors** | Enterable houses with furniture and indoor NPCs |
| 🎮 **Y-Sort Rendering** | Objects drawn based on vertical position for 2.5D depth effect |
| 🌦️ **Day/Night** | Dynamic day-night cycle with dawn, day, dusk, and night phases |
| 🧑‍🤝‍🧑 **Named NPCs** | Unique characters (Elder, Blacksmith, Healer) with roles and dialog |
| 🌿 **Environment** | Particle effects (leaves, rain), water animation, and interactive world |
| ❤️ **HUD & UI** | Health/Energy/XP bars, Minimap, Quest Log (J), Inventory (TAB) |
| 🎨 **Procedural Art** | All sprites generated at runtime (no external assets needed!) |

---

## 🚀 Getting Started

### Prerequisites

```bash
pip install pygame
```

### Run the Game

```bash
cd src
python main.py
```

### Controls

| Key | Action |
|-----|--------|
| `W A S D` / `Arrow Keys` | Move |
| `SPACE` | Attack |
| `SHIFT` | Sprint |
| `E` | **Interact / Talk / Enter House** |
| `J` | **Toggle Quest Log** |
| `TAB` | Toggle Inventory |
| `ESC` / `P` | Pause / Exit House |

---

## 📁 Project Structure

```
Python/
└── src/
    ├── main.py          # Entry point & game loop (State Machine)
    ├── settings.py      # Config, maps, constants
    ├── level.py         # Level manager, camera, object spawning
    ├── player.py        # Player controller & combat
    ├── npc.py           # NPC classes, AI, and House Doors
    ├── enemy.py         # Enemy AI and states
    ├── quest_system.py  # Storyline, quests, and dialog engine
    ├── ui.py            # HUD, Quest Log, Minimap
    ├── tile.py          # World tiles (walls, floors, water)
    ├── items.py         # Pickups (potions, coins)
    ├── effects.py       # Weather, Day/Night, particles
    └── support.py       # Utilities
```

---

## 📊 Lines of Code

<div align="center">

```text
╭──────────────────────────────────────────╮
│                                          │
│   ✨  Total Lines of Code: 3634         │
│   🗂️  Files Analyzed: All Python files  │
│   🐍  Language: Python                  │
│                                          │
╰──────────────────────────────────────────╯
```

</div>

---

## 🛠️ Architecture

```mermaid
graph TD
    A[main.py] --> B[Level Manager]
    B --> C[YSortCameraGroup]
    B --> D[Player]
    B --> E[NPC / Quest System]
    B --> F[Enemy System]
    B --> H[UI / HUD]
    C --> I[Layered Rendering]
    E --> J[Story & Dialog]
    E --> K[House Interiors]
    F --> L[AI Behaviors]
    H --> M[Quest Log]
    H --> N[Minimap]
```

---

<div align="center">
  <h3>✨ MADE BY LAADNANI ✨</h3>
  <a href="https://github.com/Laadnanimoustapha">
    <img src="https://img.shields.io/badge/MADE%20BY-LAADNANI-8A2BE2?style=for-the-badge&logo=github&logoColor=white" alt="Made By Laadnani">
  </a>
</div>
