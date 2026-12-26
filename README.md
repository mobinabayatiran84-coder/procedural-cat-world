# procedural-cat-world
Procedural 3D world simulation built with Blender Python (bpy) — play as a cat exploring a beach, sea, jungle, and interacting with NPCs and animals.
# 🐱 WorldCat — Procedural Cat World Simulation

A work-in-progress 3D world simulation built with **Python** and the **Blender Python API (`bpy`)**. You play as a rigged cat exploring a procedurally generated coastal environment with a beach, ocean, jungle, a furnished house, people, and other animals.

![WorldCat Preview]( <img width="1920" height="1080" alt="Untitled" src="https://github.com/user-attachments/assets/0d2b78e3-64ab-47ba-b3d1-7f6e4703484b" />


)

## ✨ Features (Current Prototype)
- **Procedural Environment**
  - Noise-displaced sandy beach terrain
  - Animated sea using Blender's Ocean modifier
  - Seeded random distribution of trees and rocks (keeps house area clear)
- **Architecture & Interior**
  - Procedurally constructed house with doorway cutout, roof, bed, table, stool, and rug
- **Hero Character (Cat)**
  - Procedurally assembled cat mesh
  - Custom armature rig (`root`, `spine`, `head`, `tail1/2`, and 4 legs)
  - Automatic skinning via `ARMATURE_AUTO`
- **NPCs & Wildlife**
  - Stylized human characters
  - Animals (dog, fox, bear variants)
- **Scene Setup**
  - Procedural sky/world lighting, sun light, and tracked camera

## 🛠️ Tech Stack
- **Language:** Python
- **3D Engine / Tool:** Blender (`bpy`, `mathutils`)
- **Techniques:** Procedural mesh generation, displacement modifiers, ocean simulation, armature rigging, seeded randomization

## 🚀 How to Run
1. Open Blender (tested on Blender 5.2.1 LTS; compatible with modern 3.x/4.x+).
2. Switch to the **Scripting** workspace.
3. Open `WORLDcat.py` and click **Run Script**.
4. Switch the viewport to **Rendered** or **Material Preview** (`Z` → Rendered) to inspect the world.

## 🗺️ Roadmap
- [ ] Cat movement controller & animation states (walk, run, idle, jump)
- [ ] Gameplay loop / objectives
- [ ] Animal AI behaviors (wander, follow, avoid)
- [ ] Interactive objects & interior collisions
- [ ] Export pipeline (glTF/FBX to Godot or Unity) or standalone Blender game logic

## 📸 Screenshots
*<img width="1920" height="1080" alt="Screenshot (60)" src="https://github.com/user-attachments/assets/67950b06-297e-4d6c-a4f5-12dfc30a11a8" />
*

