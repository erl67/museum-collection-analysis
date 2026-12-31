// Run before the large register. The same public bibliography supplies links,
// a readable preview and metadata, including on a slow or interrupted load.
(() => {
  "use strict";
  const index = document.getElementById("study-index");
  const {home, department} = index.dataset;
  const rows = new Map(Array.from(index.querySelectorAll("p"), row =>
    [new URL(row.firstElementChild.href).searchParams.get("study"), row]));
  const head = document.head;
  const description = head.querySelector('meta[name="description"]');
  const landing = {title: document.title, description: description.content};
  const canonical = document.createElement("link");
  canonical.rel = "canonical";
  const schema = document.createElement("script");
  schema.type = "application/ld+json";
  function graph(name, value) {
    const tag = head.querySelector('meta[property="og:' + name + '"]') || document.createElement("meta");
    tag.setAttribute("property", "og:" + name);
    tag.content = value;
    if (!tag.isConnected) head.append(tag);
  }
  function update(id) {
    const row = rows.get(id);
    const page = {"@context":"https://schema.org", "@type":"CollectionPage",
      name:landing.title, description:landing.description, url:home};
    if (row) {
      const [link, year, names, summary, source] = row.children;
      const work = {"@type":"CreativeWork", name:link.textContent, creditText:names.textContent,
        datePublished:year.textContent, url:source.href};
      if (row.dataset.doi) work.identifier = "doi:" + row.dataset.doi;
      page["@type"] = "WebPage";
      page.about = work;
      page.isPartOf = {"@type":"CollectionPage", name:landing.title, url:home};
      page.url = home + link.getAttribute("href");
      page.name = work.name + " (" + work.datePublished + ") | Carnegie " + department + " review · " + id;
      const text = "Carnegie " + department + " review (" + work.datePublished + "). " +
        summary.textContent.replace(/\s+/g, " ").trim();
      page.description = text.length <= 195 ? text : text.slice(0,192).replace(/\s+\S*$/, "") + "…";
    }
    document.title = page.name;
    description.content = page.description;
    graph("title", page.name);
    graph("description", page.description);
    graph("url", page.url);
    graph("type", "website");
    canonical.href = page.url;
    schema.textContent = JSON.stringify(page).replace(/</g, "\\u003c");
  }
  const query = location.hash.startsWith("#study=") ? location.hash.slice(1) : location.search;
  const selected = new URLSearchParams(query).get("study");
  update(selected);
  head.append(canonical, schema);
  const preview = rows.get(selected)?.cloneNode(true);
  if (preview) index.before(preview);

  document.addEventListener("DOMContentLoaded", () => {
    if (!document.body.classList.contains("active")) return;
    preview?.remove();
    document.querySelector("main").append(index);
    const dialog = document.getElementById("info");
    const details = document.getElementById("details");
    function sync() {
      update(dialog.open && details.querySelector("h2[data-study-id]")?.dataset.studyId);
    }
    const observer = new MutationObserver(sync);
    observer.observe(dialog, {attributes:true, attributeFilter:["open"]});
    observer.observe(details, {childList:true});
    window.addEventListener("pageshow", sync);
    sync();
  });
})();
