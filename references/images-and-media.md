# Images and media

Images are content. A reviewer reads them the same way a
visitor does: a watermarked stock preview, a screenshot
copied from another site, or a cheerful photo that has
nothing to do with the article all say the same thing about
the site's care level. This file covers the image work that
matters before applying. The per-post fix standard lives in
`low-value-content-fix-plan.md` (P9); this file is the
background behind it.

## Where images may come from

- **Your own photos and screenshots** are the safest source
  and usually the most valuable. A photo of the actual
  setup, meal, screen, or result is evidence no stock
  library can match.
- **Licensed stock** is fine when the licence covers
  commercial web use. Keep the licence record with the
  site files. Free libraries (Unsplash, Pexels, Pixabay)
  still have terms; read them once per library.
- **Watermarked previews are never usable.** A preview
  image with a stock agency watermark is unlicensed by
  definition. This is one of the most common image
  mistakes on new blogs, and it reads as copyright
  carelessness at a glance.
- **Images copied from search results, other blogs, or
  social posts** are a copyright problem, not a shortcut.
  "Found it on Google Images" is not a licence.
- **AI-generated images** follow the same honesty rule as
  AI text: they must not fake evidence. A generated
  illustration labelled by context is fine; a generated
  "before and after" photo presented as a real result is
  deception. See `ai-content.md`.

## Relevance beats decoration

Every image should earn its place: it shows the thing the
paragraph describes, proves a step, or breaks up a long
section with something on-topic. A generic smiling-person
photo on a technical article adds weight, not value.
Featured images carry extra weight because they appear on
archive cards and social shares; a featured image that
mismatches the article (wrong product, wrong place, wrong
activity) is a visible quality defect. When an image is
wrong, replace it — do not just rewrite the caption to
pretend it fits.

## Alt text that helps

Alt text describes the image for people who cannot see
it. Write what is in the picture, in plain words:

- Good: "router on a shelf with the 5 GHz light on"
- Useless: "image", "photo123", the file name repeated
- Harmful: a string of keywords stuffed for search

Five to fifteen words is a workable practice standard
(not a Google rule). Decorative images that add no
information can carry empty alt text, but a content image
with no alt at all is unfinished work. The deep audit
flags missing alt text and alt text that is very short or
very long; a human still has to read it.

## Size, format, and layout shift

- Serve images close to their display size. A 4000-pixel
  photo shown at 800 pixels wastes bandwidth on every
  visit. The audit flags images over 1 MB.
- Modern formats (WebP, AVIF) shrink files a lot; keep a
  fallback path your platform handles correctly, and
  verify the served image actually loads after enabling
  conversion — a converter that rewrites URLs to a broken
  endpoint is worse than no converter.
- Always set width and height (or an aspect ratio) so the
  page does not jump while images load. Layout shift is
  part of page experience; see `page-experience.md`.
- Name files descriptively before upload
  (`router-5ghz-light.webp`, not `IMG_2041.jpg`). File
  names are a small, honest signal of what the image is.

## Video and embeds

Embedded video is other people's content inside your
page. Embed only what you have the right to embed, keep
the surrounding text genuinely yours, and never build a
page whose only substance is someone else's video. A
reviewer judges the page, not the embed. Autoplaying
video with sound is a page-experience problem; leave
playback to the visitor.

## A short pre-apply image pass

1. Walk the newest 10 posts and read every image as a
   visitor: right picture, right place, loads fast.
2. Remove or replace watermarked, copied, or mismatched
   images. When in doubt about a licence, replace.
3. Fill missing alt text; rewrite stuffed alt text.
4. Compress anything over 1 MB; confirm width and height
   attributes exist.
5. Check the site over HTTPS for mixed-content images
   (http:// sources on https pages) — the deep audit
   flags them.
6. Verify featured images on archive and category pages,
   not only inside posts.
