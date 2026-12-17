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
static/           copied as-is: icons, _headers, _redirects, _routes.json, lost-isles/ (campaign book)
functions/        Cloudflare Pages Functions (password for sealed Lost Isles pages)
build.sh          Cloudflare Pages build command (pins the Hugo version)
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

## The Lost Isles campaign book

`static/lost-isles/` is a ready-built static site (the D&D campaign book), published at `/lost-isles/`. Hugo copies it as-is. To update it from a new build, run `python3 tools/import_lost_isles.py path/to/lost-isles-book.zip`. It replaces the book (keeping the password page), adds the chapter menu to the top bar, and seals the locked adventures.

Adventures the players have not reached yet are sealed with a password, checked on the server by a Cloudflare Pages Function:

- `functions/lost-isles/_middleware.js` holds the list of sealed folders (`LOCKED`) and shows the password page.
- `static/lost-isles/sealed/index.html` is the password page, styled as an old sea chart ("Here be dragons", "Terra Incognita"). The function shows it in place of any sealed page. Edit it like any static page; keep the `<!--LOGIN-ERROR-->` mark, where the "wrong password" line goes.
- `static/_routes.json` sends only those folders (and `/lost-isles/sealed/`) to the function, so the rest of the site never runs it. Keep both lists the same.
- The password is for fun, not security, and is printed on the password page: **pacifish** (`PASSWORD` in the middleware; a Cloudflare variable `LOST_ISLES_PASSWORD` overrides it). Case and spaces do not matter. Changing it signs everyone out.
- After the party finishes an adventure, remove its folder name from both lists to open it.
- On the contents page, sealed adventures have their chapter list removed (spoilers) and a "sealed" mark; the chapter menu marks them too. The import script does this from `LOCKED`, so after changing `LOCKED`, run `python3 tools/import_lost_isles.py` (no zip) to update the marks.

Local test: run `bash build.sh`, then `npx wrangler pages dev public`.

## Cloudflare Pages settings

Set these under **Workers & Pages → (this project) → Settings → Build**:

| Setting | Value |
|---|---|
| Framework preset | None |
| Build command | `bash build.sh` |
| Build output directory | `public` |

`build.sh` downloads a pinned, checksum-verified Hugo (currently 0.166.0) rather than using the build image's default, which is too old (0.118). To upgrade Hugo, edit the version and sha256 at the top of `build.sh`. No `HUGO_VERSION` variable is needed.

Other branches get a preview deployment, so you can check changes before merging.

`static/_redirects` keeps the old WordPress and Noteworthy-theme URLs working. `static/_headers` sets security headers and long-lived caching for the fingerprinted CSS and JS.
