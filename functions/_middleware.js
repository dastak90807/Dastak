// Injects the shared footer (assets/footer.html, or assets/footer-ur.html on /ur/ pages) into every HTML page on the server,
// and the shared header (assets/header-en.html / header-ur.html, generated from shared-header.js) on pages that
// draw it with shared-header.js and have no header yet. If anything fails, the page is served as before
// (shared-header.js still draws the header in the browser).
// Repository files that are not part of the website (notes for coding tools, build scripts, workflow files).
const INTERNAL = /^\/+(agents\.md|claude\.md|readme\.md|\.gitignore|scripts(\/|$)|\.github(\/|$))/i;

export async function onRequest(context) {
  let path = new URL(context.request.url).pathname;
  try { path = decodeURIComponent(path); } catch (e) {}
  if (INTERNAL.test(path)) {
    const page = await context.env.ASSETS.fetch(new URL("/404", context.request.url)).catch(() => null);
    return new Response(page && page.ok ? page.body : "Not found", {
      status: 404,
      headers: { "Content-Type": page && page.ok ? "text/html; charset=utf-8" : "text/plain; charset=utf-8", "X-Robots-Tag": "noindex", "X-Content-Type-Options": "nosniff" },
    });
  }
  const response = await context.next();
  const type = response.headers.get("content-type") || "";
  if (!type.includes("text/html")) return response;
  try {
    const url = new URL(context.request.url);
    // Urdu pages (/ur/...) get the Urdu footer; every other page gets the English one.
    const footerPath = url.pathname.startsWith("/ur/") || url.pathname === "/ur" ? "/assets/footer-ur.html" : "/assets/footer.html";
    const isUrdu = footerPath === "/assets/footer-ur.html";
    const isCalc = url.pathname.includes("/calculators/tools/");
    const [footerRes, headerRes] = await Promise.all([
      context.env.ASSETS.fetch(new URL(footerPath, url.origin)),
      isCalc ? null : context.env.ASSETS.fetch(new URL(isUrdu ? "/assets/header-ur.html" : "/assets/header-en.html", url.origin)).catch(() => null),
    ]);
    if (!footerRes.ok) return response;
    const footerHtml = await footerRes.text();
    let headerHtml = "";
    if (headerRes && headerRes.ok) {
      const h = (await headerRes.text()).replace(/<!--[\s\S]*?-->/g, "").trim();
      if (h.startsWith('<header class="hd">') && h.includes("{{SWITCH_HREF}}")) headerHtml = h;
    }
    // Language switch target: this page's own hreflang twin, else the same fallback shared-header.js uses.
    let rest = url.pathname.replace(/index\.html$/, "");
    if (!rest.endsWith("/")) rest += "/";
    rest = rest.replace(/^\/(en|ur)\//, "/");
    let switchHref = isUrdu ? "/en" + rest : "/ur/";
    let hasHeader = false;
    let headerDone = false;
    if (!footerHtml.includes("clean-footer")) return response;
    // Stylesheet links in the footer file are moved into <head> (unless the page already loads them),
    // so the browser finds them early instead of at the very end of the page.
    const links = [...footerHtml.matchAll(/<link\b[^>]*\brel="stylesheet"[^>]*>/g)].map((m) => m[0]);
    const footerBody = links.reduce((html, link) => html.replace(link, ""), footerHtml);
    const pathOf = (href) => { try { return new URL(href, url).pathname; } catch (e) { return href; } };
    const hrefOf = (link) => (link.match(/\bhref="([^"]+)"/) || [])[1] || "";
    const loaded = new Set();
    const out = new HTMLRewriter()
      .on('head link[rel="alternate"][hreflang]', {
        element(el) {
          const lang = el.getAttribute("hreflang");
          if (lang !== (isUrdu ? "en" : "ur")) return;
          const p = pathOf(el.getAttribute("href") || "");
          if (p.startsWith(isUrdu ? "/en/" : "/ur/")) switchHref = p;
        }
      })
      .on("header.hd", {
        element() { hasHeader = true; }
      })
      .on('script[src^="/assets/shared-header.js"]', {
        element(el) {
          if (!headerHtml || hasHeader || headerDone) return;
          headerDone = true;
          // Header CSS right before the header (same URLs shared-header.js would add), so it is styled at first paint.
          const css = ['<link rel="stylesheet" href="/assets/shared-header.css?v=15">', '<link rel="stylesheet" href="/assets/lang-switch.css?v=4">']
            .filter((link) => !loaded.has(pathOf(hrefOf(link)))).join("");
          el.before(css + headerHtml.replace("{{SWITCH_HREF}}", switchHref), { html: true });
        }
      })
      .on('head link[rel="stylesheet"]', {
        element(el) { loaded.add(pathOf(el.getAttribute("href") || "")); }
      })
      .on("head", {
        element(el) {
          el.onEndTag((end) => {
            if (url.pathname.includes("/calculators/tools/")) return; // calculators have their own footer; never touched here
            const add = links.filter((link) => !loaded.has(pathOf(hrefOf(link)))).join("");
            if (add) end.before(add, { html: true });
          });
        }
      })
      .on("footer.clean-footer", {
        element(el) { el.replace(footerBody, { html: true }); }
      })
      .transform(response);
    // The page body changes when footer.html changes, so the original ETag must not be reused.
    const headers = new Headers(out.headers);
    headers.delete("ETag");
    headers.delete("Last-Modified");
    headers.set("Cache-Control", "public, max-age=0, must-revalidate");
    return new Response(out.body, { status: out.status, statusText: out.statusText, headers });
  } catch (e) {
    return response;
  }
}
