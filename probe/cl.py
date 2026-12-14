"""Temporary probe: how Craigslist service ads and their contact button look. Prints structure only."""
import asyncio, re
from playwright.async_api import async_playwright

PH = re.compile(r"\(?\b\d{3}\)?[\s.\-]?\d{3}[\s.\-]?\d{4}\b")

def mask(s):
    s = PH.sub("<PHONE>", s or "")
    return re.sub(r"[A-Za-z]{3,}", lambda m: m.group(0)[:1] + "*", s)[:300]

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(locale="en-US")
        for url in ["https://phoenix.craigslist.org/search/sks", "https://phoenix.craigslist.org/search/hss"]:
            r = await pg.goto(url, wait_until="domcontentloaded")
            await pg.wait_for_timeout(4000)
            print("URL", url, "status", r.status, "final", pg.url)
            links = await pg.eval_on_selector_all("a[href*='/d/']", "els => els.map(e => e.href)")
            links = list(dict.fromkeys(l for l in links if l.endswith('.html')))
            print("post links", len(links), links[:3] and [re.sub(r'/d/[^/]+/', '/d/X/', l) for l in links[:3]])
            cls = await pg.eval_on_selector_all("li, div.cl-search-result", "els => [...new Set(els.slice(0,40).map(e => e.tagName+'.'+e.className))].slice(0,15)")
            print("classes", cls)
            n_phone = 0
            for l in links[:8]:
                await pg.goto(l, wait_until="domcontentloaded")
                await pg.wait_for_timeout(2500)
                body = await pg.inner_text("#postingbody") if await pg.query_selector("#postingbody") else ""
                inbody = bool(PH.search(body))
                imgs = len(await pg.query_selector_all("#thumbs a, .gallery img, .swipe img"))
                btns = await pg.eval_on_selector_all("button, a.show-contact, a.reply-button, .reply-button", "els => els.map(e => (e.className||'')+'|'+(e.innerText||'').slice(0,30))")
                attrs = await pg.eval_on_selector_all("p.attrgroup span, .attrgroup span", "els => els.map(e => e.innerText).slice(0,8)")
                print("POST body_len", len(body), "phone_in_body", inbody, "imgs", imgs, "buttons", [mask(x) for x in btns][:8], "attrs", [mask(a) for a in attrs])
                print("   body sample:", mask(body[:200]).replace("\n", " "))
                # try reveal
                for sel in ["a.show-contact", "button.reply-button", ".reply-button", "button:has-text('reply')", "button:has-text('call')"]:
                    el = await pg.query_selector(sel)
                    if el:
                        try:
                            await el.click(timeout=3000)
                            await pg.wait_for_timeout(2500)
                            txt = await pg.inner_text("body")
                            got = PH.findall(txt)
                            print("   clicked", sel, "phones now on page:", len(got), "| reply area:", mask((await pg.inner_text('.reply-info, .reply-content-wrapper, .reply-tel, .reply-flap') if await pg.query_selector('.reply-info, .reply-content-wrapper, .reply-tel, .reply-flap') else ''))[:200])
                            n_phone += bool(got)
                        except Exception as e:
                            print("   click", sel, "failed", str(e)[:100])
                        break
            print("posts with a phone after clicking:", n_phone)
        await b.close()

asyncio.run(main())
