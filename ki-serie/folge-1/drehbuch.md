# „Winterhaus“ – Staffel 1, Folge 1: „Der Gast“

KI-Mini-Serie im Stil eines Kinofilms aus den 90ern (Reels, 9:16).
Länge: ca. 40 Sekunden, 4 Szenen à 10 Sekunden.

## Die Story in einem Satz

Elena kocht am Abend der Dinnerparty ihres Mannes Marco. Plötzlich steht ein Gast vor der Tür,
den sie seit zehn Jahren nicht gesehen hat. Und Marco weiß nichts davon, dass die beiden sich kennen.

## Die Figuren

**Elena (Mitte 20)**: lange, voluminöse dunkelbraune Haare, weinroter Strickpullover, schwarze Hose.
Ruhig, elegant, hat ein Geheimnis.

**Marco (Ende 20)**: dunkle zurückgekämmte Haare, schwarzer Rollkragenpullover, Sakko.
Charmant, ahnt nichts.

**Julian (Ende 20)**: blonde, leicht zerzauste Haare, Kamelmantel mit Schnee auf den Schultern.
Elenas Vergangenheit.

---

## SCHRITT 1 – Figurenbilder erstellen (Dreamina → Bild-Generator)

Erzeuge zuerst EIN gutes Bild pro Figur. Dieses Bild lädst du danach bei jeder Szene als
Referenz hoch. Nur so sehen die Figuren in jedem Clip gleich aus. Format 9:16.

**Elena:**
```
Cinematic 35mm film still, 1990s movie look, a beautiful young woman in her mid 20s with long voluminous dark brown blowout hair, warm brown eyes, natural makeup with brown lip, wearing a fitted burgundy knit sweater with a wide scoop neckline and black trousers, standing in an elegant cream-colored country house kitchen at blue hour, snowy pine trees outside the tall windows, warm tungsten light, soft film grain, shallow depth of field, photorealistic
```

**Marco:**
```
Cinematic 35mm film still, 1990s movie look, a handsome man in his late 20s with dark slicked-back hair and light stubble, wearing a black turtleneck under a charcoal blazer, standing in an elegant country house living room with a lit fireplace, warm tungsten light, soft film grain, shallow depth of field, photorealistic
```

**Julian:**
```
Cinematic 35mm film still, 1990s movie look, a man in his late 20s with tousled dark blond hair and piercing blue eyes, wearing a camel wool overcoat with snowflakes on the shoulders, standing on the porch of a country house at night, snow falling, warm light from the doorway on his face, soft film grain, photorealistic
```

---

## SCHRITT 2 – Die 4 Szenen (Dreamina → Video, Modell Seedance)

Einstellungen für jede Szene: **9:16 · 10 Sekunden · Ton an**.
Lade das Figurenbild als Referenz hoch (welche Figuren, steht bei jeder Szene).
Speichere die Clips als `szene1.mp4`, `szene2.mp4`, `szene3.mp4`, `szene4.mp4`.

> Tipp: Die Prompts sind auf Englisch, weil die Modelle Englisch am besten verstehen.
> Die Dialogzeilen sind auf Deutsch. Falls die Aussprache komisch klingt, nimm die englische
> Version, die in Klammern steht.

### Szene 1 – Die Küche (Referenz: Elena + Marco)
```
Cinematic 1990s film look, 35mm grain, warm tungsten light. An elegant cream country house kitchen at blue hour, snowy pine trees outside the tall windows. The young woman from the reference, in a burgundy knit sweater, slowly stirs tomato pasta in a large copper pot with a wooden spoon, steam rising. She closes her eyes, smells the food and smiles softly. In the background the man from the reference in a black turtleneck walks past and kisses her on the cheek. He says warmly in German: "Sie kommen gleich. Du bist die Beste." She answers with a small smile: "Ich weiß." Slow push-in camera, shallow depth of field, soft piano music, gentle kitchen sounds.
```
(Englisch: "They'll be here any minute. You're the best." – "I know.")

### Szene 2 – Es klingelt (Referenz: Elena + Marco)
```
Cinematic 1990s film look, 35mm grain. Same elegant kitchen at night, snow falling outside the windows. The doorbell rings. The woman from the reference in the burgundy sweater looks up from the stove. The man in the black turtleneck dries his hands and says cheerfully in German: "Das ist bestimmt Julian. Mein alter Freund aus München – ich hab dir von ihm erzählt." At the name, she freezes, the wooden spoon stops moving, her smile fades. Close-up on her face, eyes slightly widening. Slow dolly-in, tense quiet music, the doorbell echoing.
```
(Englisch: "That must be Julian. My old friend from Munich – I told you about him.")

### Szene 3 – Die Tür (Referenz: Julian + Marco)
```
Cinematic 1990s film look, 35mm grain. A grand wooden front door of a country house opens at night, snow falling outside, warm light spilling onto the porch. The blond man from the reference in a camel overcoat with snow on his shoulders stands there smiling. The dark-haired man in the turtleneck hugs him and laughs: "Julian! Komm rein, es ist eiskalt!" The blond man steps inside, taking off his gloves, and his eyes look past his friend into the house, searching for someone. Handheld camera, soft wind sounds, warm hallway light.
```
(Englisch: "Julian! Come in, it's freezing!")

### Szene 4 – Der Blick (Referenz: Elena + Julian)
```
Cinematic 1990s film look, 35mm grain. Elegant hallway with warm lamplight. The woman from the reference in the burgundy sweater steps out of the kitchen doorway, wiping her hands on a towel. She sees the blond man in the camel coat and stops completely still. He stares back at her, his smile disappearing. A long silent moment, close-ups alternating between their faces. He whispers in German: "Elena…?" She swallows and quietly says: "Hallo, Julian." Dramatic slow push-in, tense string music swelling, then silence.
```
(Englisch: "Elena…?" – "Hello, Julian.")

---

## SCHRITT 3 – Schnitt

Lege die 4 Clips in den Ordner `ki-serie/folge-1/clips/` (oder schick sie mir).
Dann baut das Skript die fertige Folge:

```
python3 ki-serie/schnitt.py ki-serie/folge-1/clips "Winterhaus" "Folge 1 · Der Gast"
```

Das Skript macht automatisch:
- alle Clips auf 1080×1920, sanfte Überblendungen dazwischen
- einen Titel am Anfang („WINTERHAUS“ + „Folge 1 · Der Gast“)
- eine Endkarte („Fortsetzung folgt… Teil 2“)
- einen leichten Film-Look (Körnung, warme Farben)

Ergebnis: `ki-serie/folge-1/winterhaus_folge1.mp4`

---

## Caption-Vorschlag für Instagram

```
Winterhaus – Folge 1: Der Gast ❄️
Sie kennt ihn. Er weiß es nicht. 👀
Folge 2 kommt morgen – folgen, um sie nicht zu verpassen!
#kiserie #aivideo #drama #winterhaus
```

## Ideen für die nächsten Folgen

- **Folge 2 – Das Dinner:** Alle drei sitzen am Tisch. Marco erzählt, wie er Julian kennengelernt hat. Elena und Julian tun so, als wären sie Fremde.
- **Folge 3 – Der Brief:** Julian steckt Elena heimlich einen alten Brief zu.
- **Folge 4 – Die Wahrheit:** Marco findet den Brief.
