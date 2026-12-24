"""Render a self-contained, read-only view of exported local versions."""

from datetime import datetime, timezone
from html import escape
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import secrets


class _StaticPage(HTMLParser):
    """Keep document structure and local styles, without navigation or active content."""

    tags = set(("article section nav aside main header footer div span address h1 h2 h3 h4 h5 h6 "
                "p ul ol li dl dt dd blockquote pre code b strong em i small mark sub sup "
                "table thead tbody tr th td figure figcaption a button br hr style").split())

    def __init__(self):
        super().__init__()
        self.output = []
        self.skip = self.in_style = False

    def handle_starttag(self, tag, attrs):
        if tag in ("title", "script"):
            self.skip = True
        elif tag in self.tags and not self.skip:
            self.in_style = tag == "style"
            allowed = "".join(f' {k}="{escape(v)}"' for k, v in attrs
                              if k in ("class", "id", "style", "lang", "dir") and v)
            self.output.append(f"<{tag}{allowed}>")

    def handle_endtag(self, tag):
        if tag in ("title", "script"):
            self.skip = False
        elif tag in self.tags and not self.skip:
            self.output.append(f"</{tag}>")
            self.in_style = False

    def handle_data(self, text):
        if not self.skip:
            self.output.append(text.replace("<", r"\3c ") if self.in_style else escape(text))


def _content(path, data):
    if data is None or b"\0" in data:
        return {}
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return {}
    if path.suffix.lower() in (".html", ".htm"):
        page = _StaticPage()
        page.feed(text)
        page.close()
        return {"html": "".join(page.output)}
    return {"text": text}


def _files(root, budget):
    names = []
    for parent, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d.lower() != ".git")
        names.extend((Path(parent) / n).relative_to(root).as_posix() for n in files if n.lower() != ".git")

    def read(name, room):
        path = root / name
        if path.is_symlink() or not path.is_file() or path.stat().st_size > room:
            return None
        with path.open("rb") as stream:
            data = stream.read(room + 1)
        return data if len(data) <= room else None

    return _listing(names, read, budget)


def _listing(names, read, budget):
    # The same limits apply to disk files and immutable Git blobs. Charge
    # binary inputs too so discarded data cannot force unlimited reads.
    def order(name):
        name = name.lower()
        return (name not in ("index.html", "index.htm"), name != "readme.md", name)

    files = []
    for name in sorted(names, key=order)[:500]:
        data = read(name, min(budget, 256 * 1024)) if budget > 0 else None
        content = _content(Path(name), data)
        cost = len(json.dumps(content, ensure_ascii=False).replace("<", r"\u003c").encode())
        if cost > budget:
            content = {}
        budget -= max(len(data or b""), cost if content else 0)
        files.append({"name": name, **content})
    files.sort(key=lambda file: "html" not in file and "text" not in file)
    return {"files": files, "omitted": len(names) - len(files)}


def _prompts(number, draft, lang):
    """Only saved versions have stable numbers. Actions take place in the chat."""
    if lang == "zh-CN":
        target = "当前草稿" if draft else f"第 {number} 版"
        keep = "帮我把当前草稿留一版，保存在本机。" if draft else f"恢复到{target}，保留当前草稿。"
        return [keep, f"把{target}导出到一个新文件夹，告诉我在哪里。"]
    target = "the current draft" if draft else f"version {number}"
    keep = "Save the current draft as a local version." if draft else f"Restore {target} and keep my current draft."
    return [keep, f"Export {target} to a new folder and show me where it is."]


def render_preview(directory: Path, title: str, versions: list[dict], selected: str,
                   language: str = "en", *, saved_files=None) -> Path:
    """Compare verified saved blobs and exported drafts without running user code."""
    if not versions or selected not in {item["id"] for item in versions}:
        raise ValueError("Choose a version from this task.")
    directory = Path(directory).resolve(strict=True)
    lang = "zh-CN" if language == "zh-CN" else "en"
    entries = []
    for number, item in enumerate(versions, 1):
        budget = 4 * 1024 * 1024 // len(versions)
        if saved_files is not None and number < len(versions):
            with saved_files(item) as (names, read):
                listing = _listing(names, read, budget)
        else:
            root = Path(item["path"])
            if root.is_symlink() or not root.is_dir() or root.resolve().parent != directory:
                raise ValueError("Expected an exported version inside the preview directory.")
            listing = _files(root, budget)
        entry = {key: item[key] for key in ("id", "kind", "label", "created_at")}
        entry["prompts"] = _prompts(number, item["kind"] == "draft", lang)
        entries.append({**entry, **listing})
    data = json.dumps({"title": title, "versions": entries, "selected": selected,
                       "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds")},
                      ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    shell = _PAGE.replace("@LANG@", lang).replace("@NONCE@", secrets.token_urlsafe(18))
    output = directory / "index.html"
    with output.open("x", encoding="utf-8") as stream:
        stream.write(shell.replace("@DATA@", data))
    return output


_PAGE = """<!doctype html>
<html lang="@LANG@"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'nonce-@NONCE@'; style-src 'unsafe-inline'; frame-src 'self'; form-action 'none'; base-uri 'none'">
<title>Easy GitHub</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f6f7f4;color:#172f30;font:16px/1.55 system-ui,sans-serif}
main{width:min(1140px,93%);margin:20px auto}header,.bar,.intro{display:flex;align-items:center;justify-content:space-between;gap:10px}
header{font-size:14px;color:#126756;padding-bottom:12px;border-bottom:1px solid #d6dfdc}
.intro{margin:16px 0 6px;flex-wrap:wrap;gap:6px}
h1{font-size:clamp(24px,4vw,32px);line-height:1.25;margin:0;overflow-wrap:anywhere}
time{font-size:14px;font-weight:600;color:#126756;font-variant-numeric:tabular-nums}
p{color:#526969;font-size:14px;margin:12px 0}#notice{margin:0 0 18px}
section{display:grid;grid-template-columns:minmax(210px,26%) minmax(0,1fr);gap:24px}
article{min-width:0;background:white;border-radius:15px;overflow:hidden;border:1px solid #d6dfdc}
button,select{font:inherit;color:inherit;text-align:left;cursor:pointer}
button{padding:13px 16px;border:1px solid transparent;display:block;width:100%;background:transparent;border-radius:12px;overflow-wrap:anywhere}
button:hover{background:#ecf1ed}button[aria-pressed=true]{background:#e1f2e8;border-color:#5f9383;color:#104f43}
button b{display:block;font-size:14px}button small{display:block;color:#526969;margin-top:4px}
.bar{padding:12px 18px;border-bottom:1px solid #e5e9e7}select{width:75%;padding:6px;border:1px solid #d6dfdc;border-radius:6px;background:white;font-size:14px}
iframe,pre{display:block;width:100%;height:clamp(502px,56vh,640px);border:0;margin:0}
pre{padding:22px;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere}
[hidden]{display:none}footer{padding:14px 18px;border-top:1px solid #e5e9e7;background:#f9fcfa;overflow-wrap:anywhere}
#tip{font-size:14px;color:#526969}
dl{display:grid;grid-template-columns:auto 1fr;gap:6px 16px;margin:8px 0 0;font-size:15px}
dt{color:#126756;font-weight:600}dd{margin:0;user-select:all}
@media(max-width:680px){section{grid-template-columns:minmax(0,1fr);gap:14px}nav{display:flex;overflow:auto;gap:6px}button{min-width:145px;padding:10px}}
</style>
<main><header><b>Easy GitHub</b><span id="mode"></span></header>
<div class="intro"><h1></h1><time></time></div><p id="notice"></p>
<section><nav></nav><article>
<div class="bar"><label for="file"></label><select id="file"></select></div>
<iframe sandbox="" referrerpolicy="no-referrer" hidden></iframe><pre hidden></pre>
<footer><span id="tip"></span><dl aria-live="polite">
<dt id="action"></dt><dd id="prompt"></dd>
<dt id="export"></dt><dd id="folder"></dd></dl></footer>
</article></section><p id="limits"></p></main>
<script type="application/json" id="data">@DATA@</script>
<script nonce="@NONCE@">
const el=s=>document.querySelector(s), {title,versions,selected,generated_at}=JSON.parse(el('#data').textContent);
const zh=document.documentElement.lang==='zh-CN', t=(en,cn)=>zh?cn:en;
const names={original:t('Original','原件'),saved:t('Saved','留存版'),checkpoint:t('Before edit','修改前自动保存'),
  backup:t('Before restore','恢复前备份'),draft:t('Draft','当前草稿')};
const frame=el('iframe'), text=el('pre'), menu=el('select'), nav=el('nav');
document.title=title+' · Easy GitHub';el('h1').textContent=title;
el('#mode').textContent=t('File comparison · Read only','文件对比 · 仅供查看');
const timestamp=el('time');
timestamp.dateTime=generated_at;
timestamp.textContent=t('Generated ','生成于 ')+new Date(generated_at).toLocaleString(document.documentElement.lang,
    {dateStyle:'medium',timeStyle:'medium'});
el('#notice').textContent=t('This page stays as it was when generated. After an edit or restore, open the new link from your assistant.',
    '这个预览不会自动刷新。修改或恢复后，请打开助手发来的新链接。');
el('#tip').textContent=t('Copy one of these messages and send it to your assistant in the same chat.',
    '选一句复制，回到刚才的对话发给助手。');
el('#export').textContent=t('Export','导出');
el('label').textContent=t('File','文件');frame.title=t('Page preview','网页预览');
function show(file){
  const html=file?.html;
  frame.hidden=html===undefined;text.hidden=!frame.hidden;
  frame.srcdoc=html===undefined?'':`<!doctype html><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"><style>body{font:16px/1.6 system-ui;margin:6%}</style>`+html;
  text.textContent=file?(file.text??t('This file is too large or cannot be previewed.','文件过大或暂不支持预览。')):t('No files in this version.','这一版没有文件。');
}
function choose(item,index){
  [...nav.children].forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)));
  const previous=menu.value;
  menu.replaceChildren(...item.files.map(f=>new Option(f.name,f.name)));
  if(item.files.some(f=>f.name===previous))menu.value=previous;
  menu.disabled=!item.files.length;
  menu.onchange=()=>show(item.files[menu.selectedIndex]);menu.onchange();
  el('#action').textContent=item.kind==='draft'?t('Save','留一版'):t('Restore','恢复');
  el('#prompt').textContent=item.prompts[0];
  el('#folder').textContent=item.prompts[1];
  el('#limits').textContent=t('Static preview only. Scripts and external resources are disabled.','这里展示静态内容，不运行脚本，也不加载外部资源。')+
    (item.omitted?t(` ${item.omitted} more files are not listed.`,`另有 ${item.omitted} 个文件未列出。`):'');
}
versions.forEach((item,i)=>{
  const button=document.createElement('button'), heading=document.createElement('b'), date=document.createElement('small');
  heading.textContent=t(`Version ${i+1}`,`第 ${i+1} 版`)+' · '+names[item.kind];button.append(heading,item.label);
  if(item.created_at){date.textContent=new Date(item.created_at).toLocaleString(document.documentElement.lang);button.append(date)}
  button.onclick=()=>choose(item,i);nav.append(button);
});
const start=versions.findIndex(v=>v.id===selected);choose(versions[start],start);
nav.children[start].scrollIntoView({block:'nearest',inline:'nearest'});
</script></html>"""
