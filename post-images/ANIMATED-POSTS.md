# Animated map posts on LinkedIn: post the MP4, not the GIF

**Problem (found Dec 3, 2026):** the Dec 1 and Dec 3 map posts went up on LinkedIn as still images. The GIF files are animated (200 frames, about 1.2 MB, loop forever). But the posting run attaches them through the image button, and the upload ends up as a still picture. Other schedulers see the same thing: their uploader turns the GIF into a PNG, or LinkedIn flattens an uploaded GIF.

**Fix:** every map GIF has an MP4 twin with the same name. The MP4 is H.264, 720x900, 20 fps, the loop played twice (about 16 to 20 s), a silent audio track, and faststart. Each file is under 1 MB. The posting queue attaches the `.mp4` as a **video**, so it autoplays in the feed and is never flattened. The `.gif` stays in the repo as the source.

**Rule for new map posts:**
1. Render the GIF.
2. Make the twin:
   `ffmpeg -stream_loop 1 -i NAME.gif -f lavfi -i anullsrc=r=44100:cl=stereo -map 0:v -map 1:a -shortest -vf "fps=20,scale=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p" -c:v libx264 -profile:v high -crf 20 -preset slow -c:a aac -b:a 64k -movflags +faststart NAME.mp4`
3. Push both files to `post-images/`, and check that the raw URL returns 200.
4. In the Dated posts entry, name the `.mp4` and attach it as a video.

**Check after posting:** the post shows a video player, not an image. If it shows a still, delete nothing and tell Amr.
