#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""구·군 정적 페이지 생성 — guide/gu/ · guide/gu/{slug}/
index.html 의 DATA(+data-clinic.js)를 읽어 그 구·군에 실제 수록된 항목만 싣는다.
sitemap.xml 에 URL 을 덧붙인다.
"""
import re, sys
from collections import Counter, OrderedDict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_guide as G

GU = ['제물포구', '영종구', '미추홀구', '연수구', '남동구', '부평구', '계양구', '서해구',
      '검단구', '강화군', '옹진군']
SLUG = {'제물포구': 'jemulpo', '영종구': 'yeongjong', '미추홀구': 'michuhol', '연수구': 'yeonsu',
        '남동구': 'namdong', '부평구': 'bupyeong', '계양구': 'gyeyang', '서해구': 'seohae',
        '검단구': 'geomdan', '강화군': 'ganghwa', '옹진군': 'ongjin'}


def gu_of(p):
    return p.get('gu') or ''


def main():
    repo = Path(__file__).resolve().parent.parent
    site = G.Site(repo)
    places = site.places
    by = OrderedDict((g, {'clinic': [], 'pharm': [], 'mart': [], 'sports': [], 'park': [],
                          'kids': [], 'events': []}) for g in GU)
    for p in places:
        g = gu_of(p)
        if g not in by:
            continue
        gg = p.get('g') or ''
        if gg == 'clinic':
            by[g]['clinic'].append(p)
        elif gg == 'pharm':
            by[g]['pharm'].append(p)
        elif gg.startswith('mart_'):
            by[g]['mart'].append(p)
        elif gg.startswith('fit_'):
            by[g]['sports'].append(p)
        elif gg.startswith('park_'):
            by[g]['park'].append(p)
    for k in site.kids:
        reg = (k.get('region') or '') + ' ' + (k.get('addr') or '')
        for g in GU:
            if g in reg:
                by[g]['kids'].append(k)
                break
    for e in site.events:
        addr = (e.get('address') or '') + ' ' + (e.get('region') or '')
        for g in GU:
            if g in addr:
                by[g]['events'].append(e)
                break

    paths = []
    # ── 구·군 목록
    tot = Counter()
    for g, b in by.items():
        tot['places'] += len(b['clinic']) + len(b['pharm']) + len(b['mart']) + len(b['sports']) + len(b['park'])
    h1 = f"{site.label} 구·군별 생활정보"
    lead = (f"인천 {len(GU)}개 구·군의 병의원·약국·마트·편의점·운동시설·놀이터·키즈카페·아이 나들이를 "
            f"구·군별로 나눠 정리했습니다. 수록 장소 {G.fmt(tot['places'])}곳.")
    body = ['<h2>구·군 목록</h2>', '<p class="note">구·군 이름을 누르면 그 지역 전체 목록으로 갑니다.</p>']
    for g, b in by.items():
        bits = []
        if b['clinic'] or b['pharm']:
            bits.append(f"병의원·약국 {G.fmt(len(b['clinic']) + len(b['pharm']))}")
        if b['mart']:
            bits.append(f"마트·편의 {G.fmt(len(b['mart']))}")
        if b['sports']:
            bits.append(f"운동·체육 {G.fmt(len(b['sports']))}")
        if b['park']:
            bits.append(f"놀이터·키즈 {G.fmt(len(b['park']))}")
        if b['kids']:
            bits.append(f"나들이 {G.fmt(len(b['kids']))}")
        body.append(f'<a class="card" href="{SLUG[g]}/"><b>{G.esc(g)}</b><span>{G.esc(" · ".join(bits))}</span></a>')
    ld = [G.breadcrumb_ld(site, [(f"{site.label} 생활정보", site.base), ("생활정보 가이드", site.base + "guide/"),
                                  ("구·군별 보기", site.base + "guide/gu/")]),
          {"@context": "https://schema.org", "@type": "CollectionPage", "name": h1,
           "url": site.base + "guide/gu/",
           "hasPart": [{"@type": "WebPage", "name": g, "url": site.base + f"guide/gu/{SLUG[g]}/"} for g in GU]}]
    nav = [("📋 가이드 전체", "../"), ("🏘️ 동·읍·면별", "../dong/")]
    html = G.render_page(site, "guide/gu/", f"{site.label} 구·군별 생활정보 — 병의원·약국·마트·나들이 | {site.label} 생활정보",
                         "인천 11개 구·군의 병의원·약국·마트·편의점·운동·놀이터·키즈카페·아이 나들이를 구·군별로 정리했습니다.",
                         h1, lead, "\n".join(body), ld, nav_items=nav,
                         foot_items=[(f"🏠 {site.label} 생활정보", site.base), ("가이드 전체", site.base + "guide/")],
                         back="../")
    G.write_page(repo, "guide/gu/", html)
    paths.append("guide/gu/")

    def sec(title, items, fn, limit=240):
        if not items:
            return ''
        out = [f"<h2>{G.esc(title)} <span class=\"n\">{G.fmt(len(items))}</span></h2>", '<ul class="plist">']
        for p in items[:limit]:
            out.append(fn(p))
        out.append('</ul>')
        if len(items) > limit:
            out.append(f'<p class="note">이 밖에 {G.fmt(len(items) - limit)}곳이 더 있습니다. 표의 동네 이름을 누르면 그 동네 전체 목록을 볼 수 있습니다.</p>')
        return "\n".join(out)

    for g, b in by.items():
        slug = SLUG[g]
        path = f"guide/gu/{slug}/"
        n_med = len(b['clinic']) + len(b['pharm'])
        n_all = n_med + len(b['mart']) + len(b['sports']) + len(b['park'])
        title = f"{g} 생활정보 — 병원·약국·마트·놀이터·나들이 | {site.label} 생활정보"
        desc = (f"{g} 병의원·약국 {G.fmt(n_med)}곳, 마트·편의 {G.fmt(len(b['mart']))}, 운동·체육 {G.fmt(len(b['sports']))}, "
                f"놀이터·키즈 {G.fmt(len(b['park']))}, 아이 나들이 {G.fmt(len(b['kids']))}곳을 이름·주소·전화·영업시간과 함께 정리했습니다.")
        h1g = f"{g} 생활정보 ({G.fmt(n_all)}곳)"
        leadg = (f"{g}에 실제 수록된 병의원·약국 {G.fmt(n_med)}곳, 마트·편의 {G.fmt(len(b['mart']))}곳, "
                 f"운동·체육 {G.fmt(len(b['sports']))}곳, 놀이터·키즈 {G.fmt(len(b['park']))}곳"
                 + (f", 아이 나들이 {G.fmt(len(b['kids']))}곳" if b['kids'] else "") + "입니다.")
        parts = [leadg]
        # 동네 칩
        chips = Counter()
        for p in b['clinic'] + b['pharm'] + b['mart'] + b['sports'] + b['park']:
            nm = site.dong_of.get(id(p))
            if nm and nm in site.dongs:
                chips[nm] += 1
        if chips:
            li = "".join(f'<li><a href="../../dong/{site.dongs[nm][
                "slug"]}/">{G.esc(nm)} {G.fmt(c)}</a></li>' for nm, c in chips.most_common(30))
            parts.append(f'<nav class="toc"><b>동네별로 보기</b><ul>{li}</ul></nav>')
        parts.append(sec("병의원·약국", b['clinic'] + b['pharm'], lambda p: G.place_li(p)))
        parts.append(sec("마트·편의", b['mart'], lambda p: G.place_li(p)))
        parts.append(sec("운동·체육", b['sports'], lambda p: G.place_li(p)))
        parts.append(sec("놀이터·키즈", b['park'], lambda p: G.place_li(p)))
        if b['kids']:
            parts.append(sec("아이 나들이", b['kids'], lambda k: G.place_li(k)))
        if b['events']:
            parts.append('<h2>축제·공연</h2><ul class="plist">' + "".join(
                f'<li><b>{G.esc_t(e.get("name"))}</b> <span>{G.esc_t(e.get("period") or "")}</span></li>'
                for e in b['events'][:60]) + '</ul>')
        ldg = [G.breadcrumb_ld(site, [(f"{site.label} 생활정보", site.base), ("생활정보 가이드", site.base + "guide/"),
                                       ("구·군별 보기", site.base + "guide/gu/"), (g, site.base + path)]),
               {"@context": "https://schema.org", "@type": "CollectionPage", "name": h1g, "url": site.base + path}]
        html = G.render_page(site, path, title, desc, h1g, leadg, "\n".join(parts), ldg,
                             nav_items=[("📋 가이드 전체", "../../"), ("🏘️ 동·읍·면별", "../../dong/"),
                                        ("🗺️ 구·군별", "../")],
                             foot_items=[(f"🏠 {site.label} 생활정보", site.base), ("가이드 전체", site.base + "guide/")],
                             back="../../")
        G.write_page(repo, path, html)
        paths.append(path)
        print('[gu]', g, n_med, len(b['mart']), len(b['sports']), len(b['park']), len(b['kids']))

    # 사이트맵에 추가
    sp = repo / 'sitemap.xml'
    txt = sp.read_text(encoding='utf-8')
    add = []
    for p in paths:
        u = site.base + p
        if u not in txt:
            add.append(f'  <url>\n    <loc>{u}</loc>\n    <lastmod>{site.updated}</lastmod>\n  </url>\n')
    if add:
        txt = txt.replace('</urlset>', ''.join(add) + '</urlset>')
        sp.write_text(txt, encoding='utf-8')
    print('[sitemap] +', len(add), 'gu urls →', len(paths))


if __name__ == '__main__':
    main()
