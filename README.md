# percussiverepair.net

Source for [percussiverepair.net](https://percussiverepair.net): a small [Hugo](https://gohugo.io) blog with a custom theme (no npm, no third-party theme), deployed by Cloudflare Pages on every push to `main`.

```
content/
  posts/          blog posts (one .md per post, or a folder with index.md + images)
  reactions/      reaction images; the gallery page is generated from whatever is in here
  about.md, talks.md
layouts/          templates (baseof, home, page, section, term, reactions/page)
assets/css/       main.css + syntax-highlight themes, bundled and fingerprinted by Hugo
assets/js/        reactions gallery script (filter, preview, copy link)
static/           copied as-is: icons, _headers, _redirects
hugo.toml         site config, nav menu, social links
```

## Writing a post

```sh
hugo new content posts/2026-09-24-my-new-post.md
hugo server -D        # preview at http://localhost:1313, including drafts
```

Set `draft: false` (or delete the line) when it's ready, then commit and push. To include images, make the post a folder instead (`content/posts/2026-09-24-my-post/index.md`) and put the images beside `index.md`. Reference them with `![alt text](image.png)`.

## Adding reactions

Put the file in `content/reactions/` and push. Hugo picks it up, makes a thumbnail and adds it to the gallery. No workflow or index regeneration is needed.

- **From the browser:** on GitHub, open `content/reactions/`, then **Add file → Upload files**, then commit to `main`.
- **From the CLI:** `cp ~/Downloads/thing.gif content/reactions/ && git add content/reactions && git commit -m "add reaction" && git push`

Tips:
- The filename becomes the label and search text: `this_is_fine.gif` shows as "this is fine". Use underscores or hyphens, not spaces.
- Supported formats: gif, jpg, png, webp, mp4, webm.
- **Cloudflare Pages rejects any file over 25 MiB.** The build fails with a clear message if you add one. Large GIFs are much smaller as MP4, e.g. `ffmpeg -i big.gif -movflags +faststart -pix_fmt yuv420p -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" big.mp4`.
- The published URL is `https://percussiverepair.net/reactions/<filename>`.

## Cloudflare Pages settings

Set these under **Workers & Pages → (this project) → Settings → Build**:

| Setting | Value |
|---|---|
| Framework preset | Hugo |
| Build command | `hugo --gc --minify` |
| Build output directory | `public` |
| Environment variable | `HUGO_VERSION` = `0.166.0` (Production **and** Preview) |

Other branches get a preview deployment, so you can check changes before merging.

`static/_redirects` keeps the old WordPress and Noteworthy-theme URLs working. `static/_headers` sets security headers and long-lived caching for the fingerprinted CSS and JS.
