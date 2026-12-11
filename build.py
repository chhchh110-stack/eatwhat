#!/usr/bin/env python3
# 把主文件构建成 GitHub Pages 站点：注入 PWA/分享标签，生成分享图与 Service Worker
import os, re, json
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "今天吃啥-4.0.html")
BASE_URL = "https://chhchh110-stack.github.io/eatwhat/"
VERSION = "4.2"

def build_index():
    html = open(SRC, encoding="utf-8").read()
    head = f"""<meta name="description" content="转盘、签筒、滚轮，随机决定今天吃什么。带今日黄历宜忌。">
<meta property="og:type" content="website">
<meta property="og:site_name" content="今天吃啥">
<meta property="og:title" content="今天吃啥">
<meta property="og:description" content="转盘、签筒、滚轮，随机决定今天吃什么。带今日黄历宜忌。">
<meta property="og:url" content="{BASE_URL}">
<meta property="og:image" content="{BASE_URL}share.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="今天吃啥">
<meta name="mobile-web-app-capable" content="yes">
<link rel="manifest" href="./manifest.webmanifest">
<link rel="apple-touch-icon" href="./icon-180.png">
<script>
if('serviceWorker' in navigator){{
  window.addEventListener('load', function(){{
    navigator.serviceWorker.register('./sw.js').catch(function(){{}});
  }});
}}
</script>
"""
    assert "<title>今天吃啥</title>" in html
    html = html.replace("<title>今天吃啥</title>", "<title>今天吃啥</title>\n" + head, 1)
    open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(html)
    return len(html)

def build_share():
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), "#F6EFE5")
    d = ImageDraw.Draw(im)
    for y in range(H):
        f = y / H
        d.line([(0, y), (W, y)], fill=(int(246 - 14*f), int(238 - 26*f), int(227 - 46*f)))
    # 右侧圆形装饰
    d.ellipse([W-430, -90, W+60, 400], fill="#F3DFC6")
    d.ellipse([W-330, 20, W+150, 500], fill="#EBD0AE")
    font_path = "/System/Library/Fonts/Supplemental/Songti.ttc"
    big = ImageFont.truetype(font_path, 132, index=0)
    sub = ImageFont.truetype(font_path, 42, index=0)
    tag = ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", 30)
    d.text((90, 170), "今天吃啥", font=big, fill="#2B1C12")
    d.text((94, 330), "转盘 · 签筒 · 滚轮", font=sub, fill="#7A5B42")
    d.text((94, 400), "随机决定今天吃什么，附带今日黄历宜忌", font=tag, fill="#94826F")
    d.rounded_rectangle([94, 470, 330, 536], radius=33, fill="#D0451B")
    d.text((128, 484), "点开抽一个", font=tag, fill="#FFF7F1")
    im.save(os.path.join(HERE, "share.png"), "PNG")

def build_sw():
    sw = f"""/* 今天吃啥 — {VERSION} 离线缓存（先给缓存，后台更新） */
const CACHE = 'eatwhat-{VERSION}';
const ASSETS = ['./', './index.html', './manifest.webmanifest', './icon-192.png', './icon-512.png', './share.png'];

self.addEventListener('install', e => {{
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS)).then(() => self.skipWaiting()));
}});

self.addEventListener('activate', e => {{
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
      .then(() => self.clients.matchAll({{ type: 'window' }}))
      .then(cs => cs.forEach(c => c.postMessage({{ type: 'updated' }})))
  );
}});

self.addEventListener('fetch', e => {{
  if (e.request.method !== 'GET') return;
  const url = new URL(e.request.url);
  if (url.origin !== location.origin) return;
  e.respondWith(
    caches.match(e.request, {{ ignoreSearch: true }}).then(hit => {{
      const net = fetch(e.request).then(res => {{
        const copy = res.clone();
        caches.open(CACHE).then(c => c.put(e.request, copy)).catch(() => {{}});
        return res;
      }}).catch(() => hit);
      return hit || net;
    }})
  );
}});
"""
    open(os.path.join(HERE, "sw.js"), "w", encoding="utf-8").write(sw)

if __name__ == "__main__":
    n = build_index()
    build_share()
    build_sw()
    print(f"index.html {n/1024:.1f} KB, share.png, sw.js ({VERSION}) 已生成")
