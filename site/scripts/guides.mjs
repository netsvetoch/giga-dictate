import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname } from "node:path";
import { pages } from "./content.mjs";
import api from "./api.mjs";

const base = "/giga-dictate/";
const origin = "https://netsvetoch.github.io";
const repo = "https://github.com/netsvetoch/giga-dictate";
const revision = "e1ef228ac3a578640208364793f356f11321a17a";
const css = readFileSync("../docs/index.html", "utf8").match(/href="([^"]+\.css)"/)[1];
const escape = text => text.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
function save(path, text) {
  const file = `../docs/${path}`;
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, text + "\n");
}

const links = ["# Giga Dictate", "> Russian dictation on COSMIC with local CPU recognition. Optional server translation can send text to a provider.",
  `[OpenAPI](${origin}${base}openapi.json) · [Full text](${origin}${base}llms-full.txt)`];
const full = [links[0]];
let sitemap = readFileSync("public/sitemap.xml", "utf8");
const languages = ["en", "ru"];
const directory = ["", "ru/"];
for (const [i, lang] of languages.entries()) {
  const root = base + directory[i];
  const other = 1 - i;
  const list = [];
  for (const [slug, page] of Object.entries(pages)) {
    const path = `${directory[i]}${slug}/`;
    const url = origin + base + path;
    const title = page.title[i];
    const intro = page.intro[i];
    const md = `${url}index.md`;
    list.push(`- [${title}](${md}): ${intro}`);
    sitemap = sitemap.replace("</urlset>", `  <url><loc>${url}</loc></url>\n</urlset>`);
    const nav = Object.entries(pages).map(([id, item]) =>
      `<a href="${root}${id}/"${id === slug ? ' aria-current="page"' : ""}>${item.title[i]}</a>`).join("\n");
    const sections = page.sections.map(row => ({ heading: row[i], body: row[i + 2], code: row[4] }));
    const faq = slug === "faq";
    const schema = {
      "@context": "https://schema.org", "@type": faq ? "FAQPage" : "TechArticle",
      url, inLanguage: lang, headline: title, description: intro,
      ...(faq && { mainEntity: sections.map(({ heading, body }) => ({
        "@type": "Question", name: heading, acceptedAnswer: { "@type": "Answer", text: body },
      })) }),
    };
    const extra = {
      installation: [["GitHub Releases", `${repo}/releases/latest`]],
      api: [["OpenAPI 3.0.3", `${origin}${base}openapi.json`]],
    }[slug] ?? [];
    const sources = page.sources.map(file => [file, `${repo}/blob/${revision}/${file}`]);
    const label = `${i ? "Исходники" : "Sources"} · ${revision.slice(0, 7)} · 2026-12-28`;
    const htmlLinks = items => items.map(([name, href]) => `<a href="${href}">${escape(name)}</a>`).join(" · ");
    const mdLinks = items => items.map(([name, href]) => `[${name}](${href})`).join(" · ");
    const markdown = [
      `# Giga Dictate: ${title}`, `[${lang}](${url})`, intro, mdLinks(extra),
      ...sections.flatMap(({ heading, body, code }) => [`## ${heading}`, body, code && `\`\`\`sh\n${code}\n\`\`\``]),
      `## ${label}`, mdLinks(sources),
    ].filter(Boolean).join("\n\n");
    save(path + "index.md", markdown);
    full.push(markdown);
    save(path + "index.html", `<!doctype html>
<html lang="${lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${escape(title)} · Giga Dictate</title>
<meta name="description" content="${escape(intro)}">
<link rel="canonical" href="${url}">
${languages.map((language, j) => `<link rel="alternate" hreflang="${language}" href="${origin}${base}${directory[j]}${slug}/">`).join("\n")}
<link rel="alternate" hreflang="x-default" href="${origin}${base}${slug}/">
<link rel="alternate" type="text/markdown" href="${md}">
<link rel="icon" href="${base}assets/icon.svg">
<link rel="stylesheet" href="${css}">
<script type="application/ld+json">${JSON.stringify(schema).replaceAll("<", "\\u003c")}</script>
</head>
<body>
<header class="bar"><div class="wrap top">
<a class="brand" href="${root}"><img src="${base}assets/icon.svg" width="32" height="32" alt="">Giga Dictate</a>
<a href="${md}">Markdown</a>
<a href="${base}${directory[other]}${slug}/" lang="${languages[other]}" hreflang="${languages[other]}">${i ? "English" : "Русский"}</a>
</div></header>
<main class="wrap guide">
<nav aria-label="${i ? "Документация" : "Documentation"}">${nav}</nav>
<article>
<h1>${escape(title)}</h1>
<p>${escape(intro)}</p>
${htmlLinks(extra)}
${sections.map(({ heading, body, code }, j) => `<h2 id="s${j + 1}">${escape(heading)}</h2>
<p>${escape(body)}</p>${code ? `\n<pre><code>${escape(code)}</code></pre>` : ""}`).join("\n")}
<aside><p>${label}</p>${htmlLinks(sources)}</aside>
</article>
</main>
</body>
</html>`);
  }
  links.push(i ? "## Русский" : "## English", list.join("\n"));
}
save("sitemap.xml", sitemap.trim());
save("llms.txt", links.join("\n\n"));
save("llms-full.txt", full.join("\n\n---\n\n"));
save("openapi.json", JSON.stringify(api, null, 2));
