"""Makes the pages from the texts in the app's repo: python3 build.py ~/Dev/steghn/store"""
import datetime, html, pathlib, re, sys

STORE, HERE = pathlib.Path(sys.argv[1]).expanduser(), pathlib.Path(__file__).parent
CONTACT = "https://github.com/aram-p/steghn-keyboard/issues"
PAGES = {  # text, language, place, (Help, Privacy, other language, where to write)
    ("support.en.md", "en"): "", ("support.hy.md", "hy"): "hy/",
    ("privacy.en.md", "en"): "privacy/", ("privacy.hy.md", "hy"): "privacy/hy/"}
WORDS = {"en": ("Help", "Privacy", "Հայերեն", "GitHub"), "hy": ("Օգնություն", "Գաղտնիություն", "English", "GitHub")}
MONTHS = "հունվարի փետրվարի մարտի ապրիլի մայիսի հունիսի հուլիսի օգոստոսի սեպտեմբերի հոկտեմբերի նոյեմբերի դեկտեմբերի".split()
today = datetime.date.today()
DATE = {"en": f"{today.day} {today:%B %Y}", "hy": f"{today.year} թ. {MONTHS[today.month - 1]} {today.day}"}


def body(text, language):
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"\[date\]", DATE["en"], text)
    text = re.sub(r"\[ամսաթիվ\]-ից", DATE["hy"] + "-ից", text)
    out = []
    for block in filter(None, (b.strip() for b in re.split(r"\n\s*\n", text))):
        block = html.escape(" ".join(block.split()), quote=False)
        block = re.sub(r"\[(email|էլ\. հասցե)\]", f'<a href="{CONTACT}">{WORDS[language][3]}</a>', block)
        block = re.sub(r"\[([^\]]+)\]\((https://[^)]+)\)", r'<a href="\2">\1</a>', block)
        if block.startswith("# "): out.append(f"<h1>{block[2:]}</h1>")
        elif part := re.match(r"\*\*(.+?)\*\*\s*(.*)", block): out.append(f"<h2>{part[1].rstrip('.։:՝')}</h2>\n<p>{part[2]}</p>")
        else: out.append(f"<p>{block}</p>")
    return "\n".join(out)


for (name, language), place in PAGES.items():
    text = (STORE / name).read_text()
    up = "../" * place.count("/") or "./"
    home = up + ("hy/" if language == "hy" else "")
    privacy = up + "privacy/" + ("hy/" if language == "hy" else "")
    other = up + {"": "hy/", "hy/": "", "privacy/": "privacy/hy/", "privacy/hy/": "privacy/"}[place]
    help_, private, switch, _ = WORDS[language]
    title = re.search(r"^# (.+)", text, re.M)[1]
    here = lambda on: ' aria-current="page"' if on else ""
    page = f"""<!DOCTYPE html>
<html lang="{language}">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="icon" href="{up}icon.png">
<link rel="stylesheet" href="{up}style.css">
<nav><a class="app" href="{home}"><img src="{up}icon.png" alt="" width="32" height="32">Ստեղն</a>
<a href="{home}"{here("privacy" not in place)}>{help_}</a>
<a href="{privacy}"{here("privacy" in place)}>{private}</a>
<a class="language" href="{other}" lang="{'en' if language == 'hy' else 'hy'}">{switch}</a></nav>
<main>
{body(text, language)}
</main>
</html>
"""
    (HERE / place).mkdir(parents=True, exist_ok=True)
    (HERE / place / "index.html").write_text(page)
