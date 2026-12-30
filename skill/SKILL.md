# Produce a low cost explainer feed with mixed video formats

## Mix formats by cost

- Vary the feed on purpose instead of repeating one card shape. Classic posts, didactic carousels, faceless narrated video, vector whiteboard, 3D talking head and rare realistic point of view video each carry a different cost and a different kind of attention.

- Open every video and carousel with the hook in the first seconds or first slide, then the case, the rule and what changes. A format change without a hook is decoration.

- Keep expensive generated video short and rare, and let cheap narrated formats sustain volume at a longer duration the user sets. Negotiate that mix in numbers, such as posts per week and seconds per format, before building a routine around it.

- Rotate what opens the feed between days while keeping the order stable within a day, so the user does not reread the same top posts and scrolling does not reshuffle under them. Alternate carousel cover styles and colors for the same reason.

- Treat recorded feed chrome rules as exact. When the header may show only on the first post, test scrolling down, scrolling back up and dragging a carousel sideways, since each gesture can bring it back through a different path.

- Give each post one fixed format once the user splits technologies, instead of a viewer toggle between them. A toggle invites comparison the user already settled and doubles the states to verify.

## Put narration before motion

- Write the script in short, simple, direct sentences, with numbers, abbreviations and legal terms written as they are spoken. A short script can still be badly written, and confused wording plus truncated pronunciation is a script defect, not a length defect.

- Use a natural recorded or generated voice the user has approved, never device text to speech reading over a drawing. Motion graphics means a real narrated video without a face, in the faceless channel style, with illustrations and graphics changing to hold attention.

- Check the audio itself for pronunciation and clarity before the post enters the feed. When a voice model keeps truncating words, replace that voice or reuse an approved narration instead of publishing and waiting for the user to hear it.

- Pace every scene by the narration beat it illustrates. A scene stays while its sentence is spoken, the image changes at each beat and shows what is being said, and captions light up in the rhythm of the voice. Slides advancing faster than reading, over a generic background, fail even when the words are right.

- Reuse strategic cuts of a longer approved episode as the narration for short posts when one exists. The cut already carries the explanation and the approved voice, so generating a fresh narration per post pays twice for a worse result.

## Produce cheaply without generating twice

- Apply a nothing generated twice rule to script, voice and image. The post script comes from the episode script or the study notes that already explain the item, the narration is a cut of existing audio, and the illustration comes from an asset bank.

- Keep a tagged bank of raw material, with every generated image, illustration, poster, frame and audio cut deposited and labeled by concept, and record each use. The bank is what makes each later batch cheaper than the one before.

- Assemble with a fixed template whose style rotates, changing only text, audio and illustration per post. Write a small manifest and run one command for the batch, with automatic checks on duration, format quota and missing assets before publishing.

- Refuse a cheap cut outside the agreed duration band at publish time instead of letting the routine drift. Record the quotas in the routine instructions the production actually reads, not only in a schedule description beside it.

- Build daily posts from the notes or source material that already structure the content, using the schedule only to say which items are due that day. Deduplicate against posts already in the feed so a rerun never doubles an item.

- Match the presenter to the voice every time, and keep named presenters consistent in name, look, background and persona across posts. A male voice under a female presenter, or a renamed avatar still carrying the old label, reads as a defect.

## Make presenters that do not look fake

- Reject a still portrait with an animated mouth as a point of view format. It reads as a talking drawing, however cheap it is, and the honest cheap options are a faceless video, a vector presenter built for animation or a presenter frame with moving illustrations and no fake lip sync.

- Build a vector presenter once in layers, body, head, eyes, mouth shapes and arms, and animate it with the browser rendering engine. Easing curves, random blinks, soft breathing and head tilt on punctuation are what keep it from looking robotic, at zero generation cost per video.

- Anchor the mouth to the real audio, using word timings, the volume envelope of the narration and the phonetics of the language, with visemes overlapping as in speech. A mouth that closes fully between phonemes, trembles from per frame random morphs or keeps moving through real pauses breaks the sync the user is watching for.

- Keep mouth movement subtle and smooth for every presenter, and check it per character. One presenter can need a smaller amplitude than another while keeping the same timing.

- Frame the presenter inside a related scene, anchored in the picture with a related background that changes per beat, not floating over generic slides. Keep the whole head in frame with headroom, the face clear of text cards, and the card at the base instead of over the head.

- Inspect hair, beard and other layered pieces in a screenshot before announcing the presenter. Displaced hair or a beard detached from the jaw is visible at a glance and is not fixed by the animation being correct.

- Light a 3D talking head with explicit balanced lights and test the result on each device class. An environment map alone can blow the model out to white on one phone while looking fine in a desktop probe, and a user supplied lighting preset can still produce that blowout in the embedded view.

- Preserve transparency and geometry when lightening a 3D model for faster loading. Converting transparent hair textures to a format without alpha turns them into solid shards, and rewriting weights or normals carelessly stretches the mesh over the face.

- Preload and cache the model, keep files light and mount the presenter before the post reaches the screen. Autoplay must start with lip sync already running, not only after the user pauses and presses play, and the gaze stays on the camera when the user asks for it.

## Verify on the surfaces the user actually uses

- Treat the phone app embedded view, the phone browser, the desktop browser and the desktop app as different surfaces. Video that flows on a desktop can stutter in the embedded phone view, and a 3D model can load on the phone while never appearing on desktop.

- Build autoplay for the embedded phone view first. Only the visible video plays, files stay light, the next video preloads before it enters the screen, playback pauses off screen, and a stall shows a loading state and resumes instead of freezing silently.

- Respect the platform rule that autoplay starts muted, and make sound a global preference. The first tap on any video turns sound on for the following ones, the choice persists, and the muted state says how to enable sound.

- Read the decisive line of a console log the user sends and separate it from noise. A content security policy block on a `blob:` address is a cause, while permissions policy warnings and sandbox notices usually are not.

- Remove `blob:` from every stage when that policy blocks it, model and embedded textures alike. Fixing the model load while the loader still extracts embedded textures to `blob:` addresses leaves the same block repeating per texture, and intercepting a fetch that passes through a shell tunnel before your code may never see the request. Decode the bytes from memory without a fetch or an image source.

- Never declare a feed defect fixed from an internal audit, probe or build alone. Those render in software, cannot hear narration and do not reproduce the embedded phone view, so say what was checked, name the exact post or gesture for the user to test, and treat their screenshot or log as proof over the internal result.

- Verify an installable or shareable link claim before promising it. When the platform cannot make the space installable as its own app, say so directly and offer the best real alternative instead of leaving the link pending.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- [TalkingHead by met4citizen](https://github.com/met4citizen/talkinghead) for the 3D talking head engine, its avatar presets and lip sync approach. Carry the presenter and voice pairing into the build, and verify model loading, lighting and texture handling on each device surface instead of trusting the repository samples.

## Alternatives for better results

- Prototype one post in a new format and get the user verdict on narration, framing and mouth movement before producing a batch or wiring it into a routine. A rejected presenter style multiplied across a feed costs more than the prototype.

- Offer the cost negotiation explicitly when the user asks to cheapen generated video. Frame rate and camera movement are rarely the cost driver, while duration, weekly quota and reuse of voice and images are.

- Audit the asset bank by concept before a production batch, and generate only the missing concepts. A bank nobody checks before generating quietly stops saving anything.
