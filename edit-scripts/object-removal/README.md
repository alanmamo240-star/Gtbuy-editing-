# Objekte aus dem Hintergrund entfernen (statische Kamera)
1. dump.py: Frames + RVM-Alpha
2. Clean Plate = Median der Hintergrund-Pixel über alle Frames, Löcher mit LaMa (Carve/LaMa-ONNX) gefüllt, Wand/Boden der Entfernungs-Region nachgebaut
3. composite.py: Region pro Frame durch die (belichtungs-angepasste) Clean Plate ersetzen, Person wieder darüberlegen
