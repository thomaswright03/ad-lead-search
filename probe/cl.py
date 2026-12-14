"""Temporary probe: how Craigslist service ads and their contact button look. Prints structure only."""
import asyncio, re
from playwright.async_api import async_playwright

PH = re.compile(r"\(?\b\d{3}\)?[\s.\-]?\d{3}[\s.\-]?\d{4}\b")

def mask(s):
    s = PH.sub("<PHONE>", s or "")
    return re.sub(r"[A-Za-z]{3,}", lambda m: m.group(0)[:1] + "*", s)[:300]

def shape(u):
    return re.sub(r"[a-z0-9-]{12,}", "X", u)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(locale="en-US")
        reqs = []
        pg.on("request", lambda r: reqs.append(r.url) if r.resource_type in ("xhr", "fetch") else None)
        await pg.goto("https://phoenix.craigslist.org/search/sks", wait_until="networkidle")
        await pg.wait_for_timeout(3000)
        print("XHR", [shape(u)[:160] for u in reqs][:12])
        n = await pg.eval_on_selector_all("div.cl-search-result", "els => els.length")
        hrefs = await pg.eval_on_selector_all("div.cl-search-result a", "els => els.map(e => e.getAttribute('href'))")
        print("results", n, "hrefs", [shape(h or '') for h in hrefs[:6]])
        links = [h for h in hrefs if h and h.endswith(".html")]
        links = list(dict.fromkeys(links))
        n_phone = n_body = 0
        for l in links[:10]:
            reqs.clear()
            await pg.goto(l, wait_until="domcontentloaded")
            await pg.wait_for_timeout(2000)
            body = await pg.inner_text("#postingbody") if await pg.query_selector("#postingbody") else ""
            n_body += bool(PH.search(body))
            imgs = len(await pg.query_selector_all("#thumbs a, .gallery img, .swipe img, .slide img"))
            btns = await pg.eval_on_selector_all("button", "els => els.map(e => (e.className||'')+'|'+(e.innerText||'').trim().slice(0,25))")
            print("POST", shape(l)[:90], "body_len", len(body), "phone_in_body", bool(PH.search(body)), "imgs", imgs, "buttons", [mask(x) for x in btns][:6])
            el = await pg.query_selector("button.reply-button, button:has-text('reply'), .reply-button")
            if el:
                try:
                    await el.click(timeout=4000)
                    await pg.wait_for_timeout(3000)
                    opts = await pg.eval_on_selector_all("button, a", "els => els.filter(e => /call|text|phone|show/i.test(e.innerText||'')).map(e => (e.className||'')+'|'+(e.innerText||'').trim().slice(0,30))")
                    print("   after reply: options", [mask(o) for o in opts][:8], "xhr", [shape(u)[:120] for u in reqs if 'craigslist' in u][:5])
                    for o in await pg.query_selector_all("button:has-text('call'), a:has-text('call'), button:has-text('show'), a:has-text('show')"):
                        try:
                            await o.click(timeout=2000)
                            await pg.wait_for_timeout(2000)
                            break
                        except Exception:
                            pass
                    txt = await pg.inner_text("body")
                    got = bool(PH.search(txt.replace(body, "")))
                    n_phone += got or bool(PH.search(body))
                    print("   phone shown after clicks:", got)
                except Exception as e:
                    print("   click failed", str(e)[:120])
        print(f"SUMMARY posts {len(links[:10])}, phone in text {n_body}, phone after clicks/any {n_phone}")
        await b.close()

asyncio.run(main())
