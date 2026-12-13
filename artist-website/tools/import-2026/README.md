# Import of the artist's "MY WEB- 2026" folder

How Draft 6's 2026 content was produced, kept for reference.

- `build.py` resizes the works and exhibition photos (1400 px and 1600 px on the long side, JPEG, no camera data),
  reads the artist's statements, biography and essay, and writes `data/2026/site.js` and `data/2026/works.js`.
- `works_meta.py` lists each work's title, medium, size and year, read from the caption printed on its photo.
- `cat.py` copies the exhibition catalogues, re-saving the large ones at lower resolution.

The paths at the top of each script point at the folder copy used at the time. After the import, edit the two
data files directly: the site only reads those.
