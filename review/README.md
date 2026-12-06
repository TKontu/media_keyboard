# 3D review page
three.js viewer for the integrated case. Served by the moodboard review server (port 8765)
through the symlink /work/moodboard/hardware/review/mkb -> this folder: http://<host>:8765/mkb/

Rebuild: python3 assembly.py (≈35 s; prints the overlap check, writes assembly.glb(.gz) and ../cad/case_part*.stl); gzip -9kf index.html
