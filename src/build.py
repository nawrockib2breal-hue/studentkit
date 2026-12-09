import os, re, json, html, sys, shutil, datetime
from content import TOOLS, ARTICLES

SITE = os.environ.get("SITE", "https://studentkit.pl").rstrip("/")
BASE = os.environ.get("BASE", "/")
GSC = os.environ.get("GSC", "")  # google-site-verification content
OUT = "dist"
TODAY = datetime.date.today().isoformat()
E = html.escape

src = open("index.html", encoding="utf-8").read()
VIEW_SLUG = {"pdf": "polacz-pdf", "obrazy": "kompresja-zdjec", "zdjecie": "zdjecie-do-legitymacji", "cv": "generator-cv", "prezentacja": "generator-prezentacji",
             "zlecenie": "kalkulator-umowy-zlecenie", "erasmus": "kalkulator-erasmus", "srednia": "kalkulator-sredniej",
             "bibliografia": "generator-bibliografii", "znaki": "licznik-znakow"}

# --- statyczna nawigacja i kafle (linki widoczne dla Google) ---
TOOLS_JS = re.search(r"const TOOLS=(\[.*?\]);", src).group(1)
tools_list = json.loads(TOOLS_JS.replace("'", '"'))
nav = "".join(f'<a href="{BASE}{VIEW_SLUG[t[0]]}/" data-v="{t[0]}">{t[2]}</a>' for t in tools_list) + f'<a href="{BASE}poradnik/" data-v="poradnik">Poradnik</a><a href="{BASE}cennik/" data-v="cennik" class="navpro">Premium</a>'
ICON = {"polacz-pdf":"PDF","podziel-pdf":"PDF","jpg-na-pdf":"JPG","pdf-na-jpg":"JPG","kompresja-pdf":"MB","kompresja-zdjec":"IMG","heic-na-jpg":"HEIC","zdjecie-do-legitymacji":"35×45","generator-cv":"CV","szablony-cv":"CV","generator-prezentacji":"PPT","kalkulator-umowy-zlecenie":"ZŁ","kalkulator-erasmus":"€","kalkulator-sredniej":"4,5","generator-bibliografii":"APA","licznik-znakow":"ABC","word-na-pdf":"DOC","pdf-na-word":"DOC"}
PRIO = ["szablony-cv","generator-prezentacji","generator-cv"]
TILES = sorted(TOOLS, key=lambda x: (PRIO.index(x["slug"]) if x["slug"] in PRIO else 9))
KW = {"polacz-pdf":"scal złącz merge łączenie kilka pdf jeden plik","podziel-pdf":"wytnij strony rozdziel split wyodrębnij","jpg-na-pdf":"zdjęcie obraz skan png na pdf zrób pdf ze zdjęć","pdf-na-jpg":"pdf do obrazka png zdjęcie strony","kompresja-pdf":"zmniejsz pdf za duży plik usos rozmiar mb kompresuj","kompresja-zdjec":"zmniejsz zdjęcie zmień format webp png jpg kompresuj","heic-na-jpg":"iphone heic zdjęcia z telefonu konwertuj","zdjecie-do-legitymacji":"35x45 legitymacja dyplom zdjęcie paszportowe biometryczne","generator-cv":"życiorys resume cv kreator praca praktyki staż","szablony-cv":"wzór cv szablon ładne cv premium ats","generator-prezentacji":"prezentacja slajdy powerpoint pptx google slides referat","kalkulator-umowy-zlecenie":"zlecenie netto brutto pensja wypłata podatek zus student 26","kalkulator-erasmus":"erasmus stypendium wyjazd zagranica budżet","kalkulator-sredniej":"średnia ważona ects oceny stypendium rektora","generator-bibliografii":"przypisy bibliografia apa harvard cytowanie źródła praca dyplomowa licencjat","licznik-znakow":"znaki ze spacjami słowa strony znormalizowane","word-na-pdf":"docx doc word do pdf konwertuj","pdf-na-word":"edytuj pdf docx word"}
tiles = "".join(f'<a class="tile" data-k="{E(KW.get(x["slug"],""))}" href="{BASE}{x["slug"]}/"><i>{E(ICON.get(x["slug"], x["nav"][:4]))}</i><h3>{E(x["h1"].split(" – ")[0].split(":")[0])}</h3><p>{E(re.split(r"(?<=[.!?])\s", x["desc"])[0])}</p></a>' for x in TILES)

app = src
app = app.replace('<nav class="nav" id="nav"></nav>', f'<nav class="nav" id="nav">{nav}</nav>')
app = app.replace('<div class="tiles" id="tiles"></div>', f'<div class="tiles" id="tiles">{tiles}</div>')
app = re.sub(r"\$\('#nav'\)\.innerHTML=.*?\n", "\n", app)
app = re.sub(r"\$\('#tiles'\)\.innerHTML=.*?\n", "\n", app)
app = app.replace('<script>', '<script>window.SK_ART=' + json.dumps([[f'{BASE}poradnik/{a["slug"]}/', a['title'], a.get('description', a.get('desc',''))] for a in ARTICLES], ensure_ascii=False) + ';</script><script>', 1)
app = app.replace('<a class="logo" href="#start">', f'<a class="logo" href="{BASE}"><img src="{BASE}logo.svg" alt="" width="30" height="30">')
app = app.replace("location.hash.slice(1)||'start'", "location.hash.slice(1)||document.body.dataset.start||'start'")
app = re.sub(r";document\.title=.*?'StudentKit\.pl'\}", "}", app)
app = app.replace("window.scrollTo(0,0);", "")
app = app.replace("let pdfMode='merge'", "let pdfMode=document.body.dataset.pdf||'merge'")
assert "dataset.start" in app and "dataset.pdf" in app

FOOT_LINKS = "<p>" + " · ".join(f'<a href="{BASE}{x["slug"]}/">{E(x["h1"].split(" – ")[0].split(":")[0])}</a>' for x in TOOLS) + "</p><p>" + " · ".join(f'<a href="{BASE}poradnik/{a["slug"]}/">{E(a["title"].split(" – ")[0])}</a>' for a in ARTICLES) + f'</p><p><a href="{BASE}regulamin/">Regulamin</a> · <a href="{BASE}polityka-prywatnosci/">Polityka prywatności</a> · <a href="{BASE}cennik/">Cennik</a> · <a href="{BASE}pomoc/">Pomoc i kontakt</a> · <a href="mailto:kontakt@studentkit.pl">kontakt@studentkit.pl</a></p><p>NAWROCKI VENTURES sp. z o.o., ul. Grzybowska 61B, Warszawa · KRS 0001258594 · NIP 5273231238</p>'
app = app.replace('<footer class="band"><div class="wrap">', f'<footer class="band"><div class="wrap">{FOOT_LINKS}')

SEO_CSS = "<style>.seo h2{font-size:26px;margin-top:1.2em}.seo p,.seo li{max-width:72ch}.seo details{border-bottom:1px solid var(--line);padding:12px 0}.seo summary{font-weight:600;cursor:pointer}.rel{display:flex;flex-wrap:wrap;gap:8px}.rel a{padding:8px 12px;border:1px solid var(--line);border-radius:8px;text-decoration:none}blockquote{margin:12px 0;padding:12px 16px;background:var(--grid);border-left:4px solid var(--acc)}</style>"

def head(title, desc, path, extra=""):
    url = SITE + "/" + path
    gsc = f'<meta name="google-site-verification" content="{E(GSC)}">' if GSC else ""
    return (f"<title>{E(title)}</title>\n<meta name=\"description\" content=\"{E(desc)}\">\n<link rel=\"canonical\" href=\"{url}\">"
            f"<meta property=\"og:type\" content=\"website\"><meta property=\"og:title\" content=\"{E(title)}\"><meta property=\"og:description\" content=\"{E(desc)}\">"
            f"<meta property=\"og:url\" content=\"{url}\"><meta property=\"og:locale\" content=\"pl_PL\"><meta property=\"og:site_name\" content=\"StudentKit.pl\"><meta name=\"robots\" content=\"index,follow\"><meta property=\"og:image\" content=\"{SITE}/og.png\"><meta name=\"twitter:card\" content=\"summary_large_image\"><link rel=\"icon\" href=\"{BASE}logo.svg\" type=\"image/svg+xml\"><link rel=\"apple-touch-icon\" href=\"{BASE}og.png\">{gsc}{extra}")

def set_head(page, title, desc, path, extra=""):
    page = re.sub(r"<title>.*?</title>\n<meta name=\"claude:search\"[^>]*>\n<meta name=\"description\"[^>]*>", lambda m: head(title, desc, path, extra), page, flags=re.S)
    return page

def ld(obj): return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"

def crumbs(items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + "/" + p} for i, (n, p) in enumerate(items)]}

def write(path, content):
    fp = os.path.join(OUT, path, "index.html") if path else os.path.join(OUT, "index.html")
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w", encoding="utf-8").write(content)

shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
urls = [""]

# --- strona główna ---
home = set_head(app, "StudentKit.pl – darmowe narzędzia dla studentów: PDF, CV, kalkulatory",
                "Darmowe narzędzia online dla studentów: połącz i kompresuj PDF, HEIC na JPG, zdjęcie do legitymacji, generator CV z RODO, kalkulator umowy zlecenie, Erasmus+, średnia ECTS, bibliografia APA.", "",
                ld({"@context": "https://schema.org", "@type": "WebSite", "name": "StudentKit.pl", "url": SITE + "/", "inLanguage": "pl-PL"}))
write("", home)

# --- strony narzędzi ---
for t in TOOLS:
    p = t["slug"] + "/"; urls.append(p)
    faq = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]}
    appld = {"@type": "WebApplication", "name": t["h1"], "url": SITE + "/" + p, "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "inLanguage": "pl-PL", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "PLN"}}
    extra = ld({"@context": "https://schema.org", "@graph": [appld, faq, crumbs([("StudentKit", ""), (t["h1"].split(" – ")[0], p)])]})
    pg = set_head(app, t["title"], t["desc"], p, extra)
    pg = pg.replace("<body>", f'<body data-start="{t["view"]}"' + (f' data-pdf="{t["pdf"]}"' if t.get("pdf") else "") + ">", 1)
    pg = pg.replace('<section class="view band hero" id="v-start"><div class="wrap">\n<h1>', '<section class="view band hero" id="v-start"><div class="wrap">\n<h2 class="h1">', 1).replace("bez wysyłania plików.</h1>", "bez wysyłania plików.</h2>", 1)
    pg = re.sub(rf'(<section class="view band" id="v-{t["view"]}"><div class="wrap">\n)<h2>.*?</h2>', lambda m: m.group(1) + f"<h1>{E(t['h1'])}</h1>", pg, count=1, flags=re.S)
    rel = [x for x in TOOLS if x["slug"] != t["slug"]][:6]
    arts = [a for a in ARTICLES if a["tool"] == t["slug"]]
    seo = SEO_CSS + '<section class="band seo"><div class="wrap">' + "".join(f"<h2>{E(h)}</h2><p>{E(x)}</p>" for h, x in t["secs"])
    if arts: seo += "<h2>Poradnik</h2>" + "".join(f'<p><a href="{BASE}poradnik/{a["slug"]}/">{E(a["title"])}</a></p>' for a in arts)
    seo += "<h2>Najczęstsze pytania</h2>" + "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in t["faq"])
    seo += '<h2>Inne narzędzia</h2><div class="rel">' + "".join(f'<a href="{BASE}{x["slug"]}/">{E(x["h1"].split(" – ")[0].split(":")[0])}</a>' for x in rel) + "</div></div></section>"
    pg = pg.replace("</main>", seo + "</main>", 1)
    pg = pg.replace("<style>.top{", "<style>.h1{font-size:clamp(32px,5vw,50px)}.top{", 1)
    write(p, pg)

# --- poradnik ---
SHELL_HEAD = src.split("</head>")[0] + "</head>"
shell_css = re.search(r"<style>\n\.top\{.*?</style>", src, re.S).group(0)
def shell(title, desc, path, body, extra=""):
    h = set_head(SHELL_HEAD, title, desc, path, extra)
    return (h + "<body>" + shell_css + f'<header class="top"><div class="wrap"><a class="logo" href="{BASE}"><img src="{BASE}logo.svg" alt="" width="30" height="30">Student<b>Kit</b>.pl</a><nav class="nav">{nav}</nav></div></header>'
            + SEO_CSS + f'<main class="band seo"><div class="wrap">{body}</div></main><footer class="band" style="border-top:1px solid var(--line);color:var(--mute);font-size:14px"><div class="wrap">{FOOT_LINKS}StudentKit.pl – darmowe narzędzia dla studentów.</div></footer></body></html>')

# --- strony prawne ---
FIRMA = "NAWROCKI VENTURES sp. z o.o., ul. Grzybowska 61B, Warszawa, KRS 0001258594, NIP 5273231238"
MAIL = os.environ.get("SK_MAIL", "kontakt@studentkit.pl")
REG = f"""<h1>Regulamin StudentKit.pl</h1><p>Obowiązuje od 9 grudnia 2026 r.</p>
<h2>1. Usługodawca</h2><p>Serwis StudentKit.pl prowadzi {FIRMA}. Kontakt: <a href="mailto:{MAIL}">{MAIL}</a> lub <a href="/pomoc/">formularz pomocy</a>.</p>
<h2>2. Usługi bezpłatne</h2><p>Narzędzia serwisu (konwersje plików, kreator CV, generator prezentacji, kalkulatory) są bezpłatne i działają w przeglądarce użytkownika. Pliki nie są wysyłane na nasze serwery. Korzystanie nie wymaga konta.</p>
<h2>3. Treści płatne</h2><p>Odpłatnie udostępniamy treści cyfrowe: pojedynczy szablon CV premium (2,99 zł brutto) oraz Pakiet Premium (10 zł brutto) obejmujący wszystkie szablony CV premium, szablony dodawane w przyszłości i pełny raport dopasowania CV do ogłoszenia (ATS) oraz recenzję CV przez AI (do 15 recenzji na dobę). Płatność jest jednorazowa.</p>
<h2>4. Płatności</h2><p>Płatności obsługuje Stripe (BLIK, karta i inne dostępne metody). Umowa zostaje zawarta z chwilą opłacenia zamówienia. Dostęp odblokowuje się w przeglądarce, w której dokonano zakupu, zaraz po płatności. Potwierdzenie płatności przesyła Stripe na podany adres e-mail.</p>
<h2>5. Prawo odstąpienia</h2><p>Konsument może odstąpić od umowy w ciągu 14 dni. Prawo to wygasa, gdy dostarczanie treści cyfrowej rozpoczęło się za wyraźną zgodą konsumenta, wyrażoną przed płatnością, po poinformowaniu go o utracie tego prawa (art. 38 ust. 1 pkt 13 ustawy o prawach konsumenta). Zgodę wyraża się przy płatności.</p>
<h2>6. Reklamacje</h2><p>Jeśli treść nie działa lub dostęp się nie odblokował, napisz na {MAIL} lub przez <a href="/pomoc/">formularz pomocy</a>, podając datę płatności i adres e-mail z potwierdzenia. Odpowiadamy w ciągu 14 dni. Gdy problemu nie da się usunąć, zwracamy pieniądze.</p>
<h2>7. Zastrzeżenia</h2><p>Szablony i analiza ATS pomagają przygotować CV, ale nie gwarantują zaproszenia na rozmowę ani zatrudnienia. Wyniki kalkulatorów mają charakter poglądowy.</p>
<h2>8. Postanowienia końcowe</h2><p>Konsument może skorzystać z pozasądowych sposobów rozwiązywania sporów, np. rzecznika konsumentów. W sprawach nieuregulowanych stosuje się prawo polskie.</p>"""
POL = f"""<h1>Polityka prywatności</h1><p>Administratorem danych jest {FIRMA}, kontakt: <a href="mailto:{MAIL}">{MAIL}</a>.</p>
<h2>Pliki i treść CV</h2><p>Pliki, które konwertujesz, i dane wpisane do kreatora CV są przetwarzane wyłącznie w Twojej przeglądarce i zapisywane lokalnie (localStorage). Nie wysyłamy ich na nasze serwery.</p>
<h2>Płatności</h2><p>Przy zakupie dane płatnicze i e-mail przetwarza Stripe Payments Europe Ltd. jako dostawca płatności. My otrzymujemy informację o płatności, kwotę i e-mail, które przechowujemy przez okres wymagany przepisami podatkowymi (podstawa: art. 6 ust. 1 lit. b i c RODO).</p>
<h2>Recenzja CV przez AI</h2><p>Gdy w Pakiecie Premium klikniesz „Zrób recenzję AI”, treść CV (bez e-maila, telefonu i linków) oraz wklejone ogłoszenie trafiają do modelu AI uruchomionego w Cloudflare Workers AI. Nie zapisujemy ich i nie używamy do trenowania modeli. Zapisujemy tylko liczbę recenzji na zakup, żeby pilnować dziennego limitu.</p><h2>Statystyki</h2><p>Korzystamy z Cloudflare Web Analytics, które liczy odwiedziny bez plików cookie i bez identyfikowania użytkowników.</p>
<h2>Formularz pomocy</h2><p>Gdy piszesz przez formularz, zapisujemy Twój e-mail, temat i treść wiadomości, żeby odpowiedzieć (art. 6 ust. 1 lit. f RODO). Przechowujemy je do 12 miesięcy od zakończenia sprawy. Dane trzyma Supabase (serwery w UE).</p><h2>Twoje prawa</h2><p>Masz prawo dostępu do danych, ich sprostowania, usunięcia, ograniczenia przetwarzania, przenoszenia i sprzeciwu oraz skargi do Prezesa UODO.</p>"""
write("regulamin", shell("Regulamin – StudentKit.pl", "Regulamin serwisu StudentKit.pl: usługi bezpłatne, treści płatne, płatności, odstąpienie i reklamacje.", "regulamin/", REG))
write("polityka-prywatnosci", shell("Polityka prywatności – StudentKit.pl", "Jak StudentKit.pl przetwarza dane: pliki zostają w przeglądarce, płatności obsługuje Stripe.", "polityka-prywatnosci/", POL))

POMOC = """<h1>Pomoc i kontakt</h1><p>Napisz, jeśli płatność nie odblokowała szablonu, coś nie działa albo masz pomysł na nowe narzędzie. Odpowiadamy e-mailem, zwykle w ciągu 1–2 dni roboczych.</p>
<details><summary>Zapłaciłem, a szablon nadal ma znak „Podgląd”</summary><p>Otwórz StudentKit.pl w tej samej przeglądarce, w której płaciłeś, i odśwież stronę. Jeśli to nie pomoże, napisz poniżej i podaj e-mail z potwierdzenia Stripe.</p></details>
<details><summary>Czy mogę użyć zakupu na telefonie i komputerze?</summary><p>Tak, napisz do nas z e-mailem z potwierdzenia, a wyślemy link odblokowujący na drugie urządzenie.</p></details>
<details><summary>Jak dostać zwrot?</summary><p>Jeśli szablon nie działa i nie umiemy tego naprawić, zwracamy pieniądze. Szczegóły w <a href="/regulamin/">regulaminie</a>.</p></details>
<form id="sup" style="display:grid;gap:12px;max-width:560px;margin-top:24px">
<label>Twój e-mail<br><input type="email" name="email" required maxlength="200" style="width:100%;padding:12px;border:1px solid var(--line);border-radius:10px;font:inherit"></label>
<label>Temat<br><select name="topic" style="width:100%;padding:12px;border:1px solid var(--line);border-radius:10px;font:inherit"><option value="platnosc">Płatność lub odblokowanie</option><option value="szablon">Szablon CV lub prezentacji</option><option value="narzedzie">Narzędzie nie działa</option><option value="pomysl">Pomysł na nową funkcję</option><option value="inne">Inne</option></select></label>
<label>Wiadomość<br><textarea name="message" required minlength="10" maxlength="4000" rows="6" style="width:100%;padding:12px;border:1px solid var(--line);border-radius:10px;font:inherit"></textarea></label>
<input name="website" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">
<p class="small" style="color:var(--mute);margin:0">Wysyłając, zgadzasz się na przetwarzanie e-maila i treści wiadomości w celu odpowiedzi (<a href="/polityka-prywatnosci/">polityka prywatności</a>).</p>
<button type="submit" style="padding:14px 20px;border:0;border-radius:12px;background:#2453ff;color:#fff;font:600 16px inherit;cursor:pointer;justify-self:start">Wyślij wiadomość</button>
<p id="supMsg" role="status" style="margin:0;font-weight:600"></p></form>
<script>document.getElementById('sup').addEventListener('submit',async e=>{e.preventDefault();const f=e.target,m=document.getElementById('supMsg'),btn=f.querySelector('button');btn.disabled=true;m.textContent='Wysyłam…';
try{const r=await fetch('https://wkjtsvtgjlasolphncwg.supabase.co/functions/v1/studentkit-support',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({email:f.email.value,topic:f.topic.value,message:f.message.value,website:f.website.value,page:document.referrer})});const d=await r.json();
if(d.ok){f.reset();m.textContent='Dziękujemy! Odpowiemy na podany e-mail.'}else m.textContent=d.error==='email'?'Sprawdź adres e-mail.':d.error==='short'?'Napisz trochę więcej (min. 10 znaków).':d.error==='limit'?'Za dużo wiadomości. Spróbuj za godzinę.':'Nie udało się wysłać. Spróbuj ponownie.'}catch(_){m.textContent='Brak połączenia. Spróbuj ponownie.'}btn.disabled=false});</script>"""
write("pomoc", shell("Pomoc i kontakt – StudentKit.pl", "Napisz do StudentKit.pl: płatności, odblokowanie szablonów, błędy narzędzi i pomysły.", "pomoc/", POMOC))

# --- cennik (styl: ciemny, 3 plany, wyróżniony środek) ---
PAY_PAKIET = "https://buy.stripe.com/aFaaEX9U59NYdFk1mRaVa01"
CEN = f"""<style>
main.seo{{background:#0b0f1c;color:#e8ecff;padding-bottom:60px}}main.seo .wrap{{max-width:1120px}}
.cz-h{{text-align:center;margin:10px 0 6px;font-size:clamp(34px,5vw,56px);letter-spacing:-.02em;color:#fff}}
.cz-sub{{text-align:center;color:#a6afd0;max-width:60ch;margin:0 auto 34px}}
.cz{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;align-items:start}}@media(max-width:880px){{.cz{{grid-template-columns:1fr}}.cz .best{{order:-1}}}}
.pl{{position:relative;border-radius:22px;padding:24px;background:#141a2e;border:1px solid #252d4a}}
.pl h3{{margin:0;font-size:28px;color:#fff;display:flex;gap:8px;align-items:center;flex-wrap:wrap}}.pl .for{{color:#a6afd0;font-size:14px;margin:4px 0 16px}}
.pl .pr{{font-size:44px;font-weight:800;color:#fff;letter-spacing:-.02em}}.pl .pr small{{font-size:15px;font-weight:500;color:#a6afd0}}.pl .pr s{{font-size:22px;color:#6f7899;font-weight:600;margin-right:6px}}
.pl .cta{{display:flex;justify-content:center;align-items:center;gap:8px;margin:16px 0 18px;padding:14px;border-radius:14px;background:#fff;color:#0b0f1c;font-weight:700;text-decoration:none}}
.pl .save{{font-size:12px;font-weight:800;padding:3px 8px;border-radius:999px;background:#ff3d7f;color:#fff}}
.pl ul{{list-style:none;padding:0;margin:0}}.pl li{{display:flex;gap:10px;padding:7px 0;font-size:15px;color:#dfe4ff;border-top:1px solid #222a45}}.pl li:first-child{{border-top:0}}
.pl li i{{flex:none;width:20px;height:20px;border-radius:50%;display:grid;place-items:center;font-style:normal;font-size:12px;font-weight:800;background:#2a3355;color:#9fb0ff}}.pl li.no{{color:#6f7899}}.pl li.no i{{background:none;color:#4b5375}}
.pl .grp{{color:#8d97bd;font-size:13px;margin:16px 0 4px}}
.best{{background:linear-gradient(160deg,#2453ff 0%,#5b3dff 55%,#141a2e 100%);border:0;box-shadow:0 0 0 1.5px #7e95ff,0 20px 60px rgba(36,83,255,.45)}}
.best .tag{{font-size:12px;font-weight:800;padding:4px 10px;border-radius:999px;background:#d7ff3a;color:#0b0f1c}}.best .for,.best .pr small{{color:#dbe2ff}}.best li{{border-color:rgba(255,255,255,.14)}}.best li i{{background:#d7ff3a;color:#0b0f1c}}
.best .cta{{background:#d7ff3a}}
.cz-why{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:34px}}@media(max-width:880px){{.cz-why{{grid-template-columns:1fr}}}}
.cz-why div{{background:#141a2e;border:1px solid #252d4a;border-radius:16px;padding:18px}}.cz-why b{{color:#fff;display:block;margin-bottom:4px}}.cz-why p{{margin:0;color:#a6afd0;font-size:14px}}
main.seo h2{{color:#fff}}main.seo details{{border-color:#252d4a}}main.seo a{{color:#9fb0ff}}main.seo .pl a.cta{{color:#0b0f1c}}
.cz-note{{color:#6f7899;font-size:13px;text-align:center;margin:18px auto 0;max-width:none}}
</style>
<h1 class="cz-h">Jedno CV może zmienić Twoje lato</h1>
<p class="cz-sub">Wszystkie narzędzia są darmowe na zawsze. Premium dodaje style, które wyróżniają Cię wśród setek aplikacji, i AI, które sprawdzi CV jak rekruter.</p>
<div class="cz">
<div class="pl"><h3>Free</h3><div class="for">Na co dzień na studiach</div><div class="pr">0 zł <small>na zawsze</small></div>
<a class="cta" href="{BASE}generator-cv/">Zacznij za darmo</a>
<div class="grp">W planie</div><ul>
<li><i>✓</i>Wszystkie narzędzia PDF, zdjęcia, HEIC</li><li><i>✓</i>Kreator CV i 15 klasycznych szablonów</li><li><i>✓</i>Generator prezentacji, 11 palet</li><li><i>✓</i>Kalkulatory: zlecenie, Erasmus, średnia</li><li><i>✓</i>Wynik ATS i 3 brakujące słowa</li>
<li class="no"><i>✕</i>Style premium (Temida, Eskulap, Cyberpunk…)</li><li class="no"><i>✕</i>Pełny raport ATS</li><li class="no"><i>✕</i>Recenzja CV przez AI</li></ul></div>

<div class="pl best"><h3>Pakiet Premium <span class="tag">Najlepsza wartość</span></h3><div class="for">Gdy szukasz praktyk lub pracy</div>
<div class="pr"><s>17,94 zł</s>10 zł <small>jednorazowo</small></div>
<a class="cta" href="{PAY_PAKIET}" rel="nofollow">Kup Pakiet <span class="save">−44% · oszczędzasz 7,94 zł</span></a>
<div class="grp">Wszystko z Free oraz</div><ul>
<li><i>✓</i><span><b>Recenzja CV przez AI</b> – ocena 0–100, poprawki i lepsze sformułowania, do 15 dziennie</span></li>
<li><i>✓</i><span><b>Pełny raport ATS</b> – wszystkie brakujące słowa z ogłoszenia</span></li>
<li><i>✓</i><span><b>Wszystkie 6 stylów premium</b> pod kierunek: prawo, medycyna, IT, finanse, media, pedagogika</span></li>
<li><i>✓</i><span><b>Nowe style w cenie</b> – dodajemy je co miesiąc</span></li>
<li><i>✓</i>CV bez znaku „Podgląd”, gotowe do wysłania</li>
<li><i>✓</i>Płatność raz, bez subskrypcji</li></ul></div>

<div class="pl"><h3>Jeden styl</h3><div class="for">Gdy wiesz, czego chcesz</div><div class="pr">2,99 zł <small>za styl</small></div>
<a class="cta" href="{BASE}szablony-cv/">Wybierz styl</a>
<div class="grp">Wszystko z Free oraz</div><ul>
<li><i>✓</i>1 wybrany styl premium na zawsze</li><li><i>✓</i>CV bez znaku „Podgląd”</li>
<li class="no"><i>✕</i>Pozostałe style premium</li><li class="no"><i>✕</i>Pełny raport ATS</li><li class="no"><i>✕</i>Recenzja CV przez AI</li></ul></div>
</div>
<p class="cz-note">Cena 17,94 zł to 6 stylów premium kupowanych osobno po 2,99 zł. Płatność BLIK lub kartą przez Stripe. Dostęp od razu, w przeglądarce, w której płacisz. <a href="{BASE}regulamin/">Regulamin</a></p>
<div class="cz-why">
<div><b>7 sekund</b><p>Tyle zwykle rekruter poświęca na pierwsze spojrzenie na CV. Czytelny układ i mocne punkty robią różnicę.</p></div>
<div><b>Filtr ATS</b><p>Wiele firm wstępnie sortuje CV automatycznie. Raport pokaże słowa z ogłoszenia, których Ci brakuje.</p></div>
<div><b>Twoje dane zostają u Ciebie</b><p>CV tworzysz w przeglądarce. Do AI trafia tylko treść CV, bez e-maila i telefonu, i nie jest zapisywana.</p></div>
</div>
<h2>Pytania</h2>
<details><summary>Czy to subskrypcja?</summary><p>Nie. Płacisz raz i dostęp zostaje w Twojej przeglądarce.</p></details>
<details><summary>Czy AI napisze CV za mnie?</summary><p>AI ocenia Twoje CV i proponuje lepsze sformułowania. Nie dopisuje doświadczenia, którego nie masz – miejsca na liczby oznacza jako [uzupełnij].</p></details>
<details><summary>Czy premium gwarantuje pracę?</summary><p>Nie. Pomaga przygotować lepsze CV, ale decyzję podejmuje pracodawca.</p></details>"""
write("cennik", shell("Cennik i Pakiet Premium – StudentKit.pl", "Darmowe narzędzia na zawsze. Pakiet Premium za 10 zł: recenzja CV przez AI, pełny raport ATS i wszystkie style CV premium.", "cennik/", CEN))

TOOL_BY = {t["slug"]: t for t in TOOLS}
for a in ARTICLES:
    p = f"poradnik/{a['slug']}/"; urls.append(p)
    tool = TOOL_BY[a["tool"]]
    body = f'<p class="small mute"><a href="{BASE}">StudentKit</a> › <a href="{BASE}poradnik/">Poradnik</a></p><h1>{E(a["title"])}</h1><p class="mute">{E(a["desc"])}</p>'
    body += f'<p><a class="btn" style="display:inline-block;text-decoration:none" href="{BASE}{tool["slug"]}/">Otwórz: {E(tool["h1"].split(" – ")[0].split(":")[0])} →</a></p>'
    body += "".join(f"<h2>{E(h)}</h2>" + (x if x.startswith("<") else f"<p>{E(x)}</p>") for h, x in a["body"])
    body += f'<p style="margin-top:28px"><a class="btn" style="display:inline-block;text-decoration:none" href="{BASE}{tool["slug"]}/">Przejdź do narzędzia →</a></p><p class="small mute">Aktualizacja: {TODAY}. Treść ma charakter informacyjny.</p>'
    extra = ld({"@context": "https://schema.org", "@graph": [{"@type": "Article", "headline": a["title"], "description": a["desc"], "inLanguage": "pl-PL", "datePublished": TODAY, "dateModified": TODAY, "author": {"@type": "Organization", "name": "StudentKit.pl"}, "mainEntityOfPage": SITE + "/" + p}, crumbs([("StudentKit", ""), ("Poradnik", "poradnik/"), (a["title"], p)])]})
    write(p, shell(a["title"] + " | StudentKit", a["desc"], p, body, extra))

urls.append("poradnik/")
idx = '<h1>Poradnik studenta</h1><p class="mute">Praktyczne odpowiedzi: umowy, stypendia, CV, PDF, średnia.</p>' + "".join(f'<h2><a href="{BASE}poradnik/{a["slug"]}/">{E(a["title"])}</a></h2><p>{E(a["desc"])}</p>' for a in ARTICLES)
write("poradnik/", shell("Poradnik studenta – umowa zlecenie, Erasmus, CV, PDF | StudentKit", "Poradniki dla studentów: umowa zlecenie 2026, stawki Erasmus+, klauzula RODO w CV, łączenie PDF, średnia ważona ECTS.", "poradnik/", idx))

# --- sitemap, robots, 404 ---
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}/{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) + "</urlset>\n"
open(f"{OUT}/sitemap.xml", "w").write(sm)
open(f"{OUT}/robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
open(f"{OUT}/404.html", "w", encoding="utf-8").write(shell("Nie znaleziono strony | StudentKit", "Strona nie istnieje.", "404", f'<h1>Nie ma takiej strony</h1><p><a href="{BASE}">Wróć na stronę główną</a></p>').replace('<meta name="robots" content="index,follow">', '<meta name="robots" content="noindex">'))
open(f"{OUT}/.nojekyll", "w").write("")
shutil.copy("logo.svg", OUT); shutil.copy("og.png", OUT)
shutil.copytree("functions", os.path.join(OUT, "functions"))
open(f"{OUT}/CNAME", "w").write(os.environ.get("CNAME", "studentkit.pl"))
print(len(urls), "URL-i")
