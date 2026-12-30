"""Run against the generated homepage, without writing to any PDF or sending inquiries."""
from pathlib import Path
from playwright.sync_api import sync_playwright

url = (Path(__file__).resolve().parents[2] / "index.html").as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width": 390, "height": 844}, reduced_motion="reduce", is_mobile=True, has_touch=True)
    page.set_default_timeout(5000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.route("https://**/*", lambda route: route.abort())
    page.goto(url + "#products")
    page.evaluate("document.fonts.ready")
    assert page.locator(".inlineTable .clubCard:visible").count() == 8
    assert not page.locator(".productList").is_visible()
    for button in page.locator(".guideGroups button").all():
        button.tap()
        group = button.get_attribute("data-category")
        page.wait_for_selector(f'.guideGroups [data-category="{group}"][aria-current]')
        panel = page.locator(f'.inlineGuide[data-group="{group}"]').first
        gap = panel.bounding_box()["y"] - page.locator(".guideGroups").evaluate("el=>el.getBoundingClientRect().bottom")
        assert abs(gap) <= 1, (group, gap)
    page.locator(".filterrow [data-open=compare]").tap()
    page.locator('#compare [data-detail="life-50"]').tap()
    assert not page.locator("dialog[open]").count()
    assert 110 < page.locator("#guide-life-50").bounding_box()["y"] < 150
    assert page.evaluate("""() => {
      let count=0;
      for(const p of items){
        const panel=at('guide-'+p.id);
        const card=$('.clubCard',panel);
        const select=$('select',card);
        const link=$('.inlineActions a',card);
        if(!link||link.href!=='https://www.pacificlinks.co.kr/membership/product#'+p.id)throw Error(p.id+' original');
        if($('.guideNotes, details',panel))throw Error(p.id+' extra notes');
        if(Boolean(select)!==(p.options.length>1))throw Error(p.id+' plan picker');
        for(const [i,option] of p.options.entries()){
          if(select){
            select.selectedIndex=i;
            select.dispatchEvent(new Event('change'));
          }
          if($('.clubPrice strong',panel).textContent!==money(option[1]))throw Error(p.id+' price');
          if($$('.specRow',card).length!==p.conditions[i].lines.length)throw Error(p.id+' terms');
          $('.inlineContact',card).click();
          if(interest.value!==p.id||pick.selectedIndex!==i||!msg.value.includes(option[0]))throw Error(p.id+' inquiry');
          at('inquiry').close();
          count++;
        }
      }
      return count;
    }""") == 25
    page.set_viewport_size({"width": 768, "height": 900})
    page.locator("#p-life-50 [data-detail]").click()
    assert page.evaluate("reader.open && currentId==='life-50' && currentOption===2")
    assert not errors, errors
    browser.close()
    print("Mobile tables, sticky groups, comparison, 25 plan inquiries and desktop reader OK")
