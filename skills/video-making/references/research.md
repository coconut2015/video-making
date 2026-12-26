# Research and rights

If it cannot be traced to a source, it does not go on screen.

## Facts file

Keep `facts.md` in the video project, one entry per item:

```markdown
## F01 <what it is>
- On screen: <the exact text shown>
- Source text: "<exact words from the source>"
- Source: <title, section or page>
- Link: <address>
- Published: <date>. Checked: <date on which you opened it>
- Level: primary
- Used in: <scene and layout>
```

For a calculated value, record the inputs and the calculation, and write "about" on screen. List unconfirmed claims at the end of the file under "Not verified, do not use".

## Source levels

| Level | Examples | On screen |
|---|---|---|
| Primary | Standards, papers, official documentation and data, original announcements, laws | Yes |
| Reliable secondary | Established news, textbooks, reviews citing a primary source | Yes; replace with the primary source when possible |
| Calculated | Worked out from primary data | Yes, marked as approximate |
| Lead only | Blogs, forums, encyclopedias, AI answers | No; use it to find a better source |

- Open the original page. A search summary is not a source.
- Use the newest published version, and record its date.
- Data points in one chart share the source, unit and definition.
- Quotes are exact. They may be shortened at the ends, never reworded or joined from separate places.
- Example data must say "example data" on screen.
- When sources disagree, use the primary one and note the difference.
- The script and the screen must show the same number.

## Screenshots

- Prefer a real screenshot over a redrawn page. Record the address and date.
- Match the time: if the narration describes an earlier version, capture that version (a tagged commit, or a web archive).
- Capture at 2x scale so that zooming in stays sharp.
- Remove cookie banners. Blur other people's photos, private data and account details.

## Photos, video and logos

- Usable by default: your own material, public domain, CC0, CC BY, CC BY-SA. Not usable: NC, ND, news agency photos, and clips from other people's videos.
- CC BY and CC BY-SA need a visible credit. CC BY-SA can also place conditions on the adapted work, so prefer another image when that matters.
- A photo license does not cover the people or trademarks in the photo.
- Use a logo only to name the product being discussed. Do not recolor or distort it, or suggest endorsement.
- Check the license of music, fonts and generated material too, and record it in `facts.md`.

Find a free photo on Wikimedia Commons:

```bash
python scripts/commons_photo.py search "Orion Nebula" --n 6
python scripts/commons_photo.py get "File:Example.jpg" public/photos/example.jpg --width 2000
```

`get` refuses licenses that are not free, and writes the author, license and credit line to `<file>.json`. Look at the photo and its page before using it.
