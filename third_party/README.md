# Third-party material in the web UI

The installer UI (`installer/web/index.html`) is a single self-contained HTML
file. Some of its assets are third-party works. The attribution below is also
kept in the HTML header comment of `index.html`.

## 3D car model

- Work: "2014 BMW 3 Series (F31)" by DisneyCars
- Source: https://sketchfab.com/3d-models/2014-bmw-3-series-f31-71746440f98d48ca9ea41ceeaa3504c7
- License: Creative Commons Attribution 4.0 International (CC BY 4.0),
  https://creativecommons.org/licenses/by/4.0/
- Changes: materials, light, badge, plate, armrest and all added parts.
- Used as the embedded 3D scene in `installer/web/index.html` (scene binary,
  texture atlas, environment/sharp/hall/cluster/climate maps and metadata).

## Fonts

The UI embeds subset WOFF2 fonts:

- Roboto, Copyright 2011 The Roboto Project Authors
  (https://github.com/googlefonts/roboto-classic), SIL Open Font License 1.1.
- Inter, Copyright 2020 The Inter Project Authors
  (https://github.com/rsms/inter), SIL Open Font License 1.1.

The full SIL Open Font License 1.1 text is in
[OFL-1.1.txt](OFL-1.1.txt). License information: https://openfontlicense.org

## Other embedded artwork

The remaining artwork and generated textures embedded in the HTML are the
project's own UI assets. No separate third-party attribution is recorded for
them in the file.

## Other license texts in this directory

- `Apache-2.0.txt`: Apache License 2.0, used by the deployment scripts under
  `bundle/` (see [../bundle/README.md](../bundle/README.md) and
  [../NOTICE.md](../NOTICE.md)).
