# Thumbnails

Make the thumbnail after the script is final. It can also be made alone, without a video.

1. **Choose the moment first.** Find a decisive visible moment, its consequence, or a revealing detail in the video. Note the time and what it proves.
2. **Write five short headlines**, each from a different angle: a result, a mystery, a contrast, an exact number, an action. They add to the video title and do not repeat it. Numbers and units match `facts.md`.
3. **Make three different ideas**, with different objects or shots. The same picture in new colors is one idea, not three. One of them may have no text.
4. **Build it as a Remotion still**, so that the text stays editable. Use a clean frame, photo or illustration without text in it. A generated picture must not contain text either.
5. **Check it small.** Look at it at 168 pixels wide, next to the full size:

```bash
npx remotion still build Thumbnail thumb_a.png
ffmpeg -v error -y -i thumb_a.png -vf scale=168:-1 thumb_a_small.png
```

- One subject, large, with a clear outline. Two or three elements at most.
- Up to about four words, readable at the small size.
- The lower right corner stays free: the video length is shown there.
- For vertical video, compose the picture again at 1080x1920. Do not crop the wide one.
- The picture and the words promise only what the video shows. No invented prices, results or reactions.

To test headlines, keep the picture and change only the words. To test pictures, keep the words.
