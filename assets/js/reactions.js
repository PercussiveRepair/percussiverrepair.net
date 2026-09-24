// Reactions gallery: live filter, preview dialog, copy-link.
// Without JS every card is still a plain link to the original file.

const gallery = document.getElementById("gallery");
const filter = document.getElementById("reaction-filter");
const empty = document.getElementById("gallery-empty");
const dialog = document.getElementById("viewer");
const title = document.getElementById("viewer-title");
const media = document.getElementById("viewer-media");
const copyBtn = document.getElementById("viewer-copy");
const openLink = document.getElementById("viewer-open");
const closeBtn = document.getElementById("viewer-close");

const cards = Array.from(gallery.querySelectorAll(".reaction"));

// Filter by filename, and keep the query in the URL (?q=) so it can be shared.
filter.hidden = false;
function applyFilter() {
  const words = filter.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
  let shown = 0;
  for (const card of cards) {
    const match = words.every((w) => card.dataset.name.includes(w));
    card.parentElement.hidden = !match;
    if (match) shown++;
  }
  empty.hidden = shown > 0;
  const url = new URL(location.href);
  if (filter.value) url.searchParams.set("q", filter.value);
  else url.searchParams.delete("q");
  history.replaceState(null, "", url);
}
filter.value = new URLSearchParams(location.search).get("q") || "";
filter.addEventListener("input", applyFilter);
if (filter.value) applyFilter();

// Preview dialog.
function openViewer(card) {
  const src = card.href;
  title.textContent = card.title;
  media.replaceChildren();
  const el = document.createElement(card.dataset.type === "video" ? "video" : "img");
  el.src = src;
  if (el.tagName === "VIDEO") Object.assign(el, { controls: true, autoplay: true, loop: true, muted: true, playsInline: true });
  else el.alt = card.title;
  media.append(el);
  openLink.href = src;
  copyBtn.textContent = "Copy link";
  dialog.showModal();
}

gallery.addEventListener("click", (e) => {
  const card = e.target.closest(".reaction");
  if (!card || e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
  e.preventDefault();
  openViewer(card);
});

copyBtn.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(openLink.href);
    copyBtn.textContent = "Copied!";
  } catch {
    copyBtn.textContent = "Copy failed. Use Open original";
  }
});

closeBtn.addEventListener("click", () => dialog.close());
// Click on the backdrop closes the dialog.
dialog.addEventListener("click", (e) => {
  if (e.target === dialog) dialog.close();
});
// Stop large GIFs/videos from continuing to download or play once closed.
dialog.addEventListener("close", () => media.replaceChildren());
