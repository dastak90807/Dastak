// Injects the shared footer (assets/footer.html, or assets/footer-ur.html on /ur/ pages) into every HTML page on the server.
// If anything fails, the page's own footer is served unchanged.
export async function onRequest(context) {
  const response = await context.next();
  const type = response.headers.get("content-type") || "";
  if (!type.includes("text/html")) return response;
  try {
    const url = new URL(context.request.url);
    // Urdu pages (/ur/...) get the Urdu footer; every other page gets the English one.
    const footerPath = url.pathname.startsWith("/ur/") || url.pathname === "/ur" ? "/assets/footer-ur.html" : "/assets/footer.html";
    const footerRes = await context.env.ASSETS.fetch(new URL(footerPath, url.origin));
    if (!footerRes.ok) return response;
    const footerHtml = await footerRes.text();
    if (!footerHtml.includes("clean-footer")) return response;
    // Stylesheet links in the footer file are moved into <head> (unless the page already loads them),
    // so the browser finds them early instead of at the very end of the page.
    const links = [...footerHtml.matchAll(/<link\b[^>]*\brel="stylesheet"[^>]*>/g)].map((m) => m[0]);
    const footerBody = links.reduce((html, link) => html.replace(link, ""), footerHtml);
    const pathOf = (href) => { try { return new URL(href, url).pathname; } catch (e) { return href; } };
    const hrefOf = (link) => (link.match(/\bhref="([^"]+)"/) || [])[1] || "";
    const loaded = new Set();
    const out = new HTMLRewriter()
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
