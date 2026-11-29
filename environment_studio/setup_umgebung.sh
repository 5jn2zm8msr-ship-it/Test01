#!/bin/sh
# Richtet eine frische Cloud-Sitzung fuer die Pipeline ein (Ubuntu 24.04, Python 3.13). Dauer ca. 5 min.
set -e
apt-get update -q
apt-get install -y -q libegl1 libgl1-mesa-dri libglx-mesa0 libvulkan1 mesa-vulkan-drivers xvfb prusa-slicer zip
python3 -m venv /tmp/venv
/tmp/venv/bin/pip install -q bpy==5.3.0 numpy scipy pillow trimesh manifold3d networkx scikit-image shapely rtree matplotlib fast-simplification
echo "fertig. Python: /tmp/venv/bin/python, Blender-Skripte: xvfb-run -a /tmp/venv/bin/python <skript>"
# Hinweis: Bambu Studio / OrcaSlicer sind hier nicht installierbar (GitHub-Downloads gesperrt).
