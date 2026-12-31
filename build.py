"""Builds every page of ojana.app: index, privacy, terms, support and 404.

privacy.html and terms.html come from legal/privacy-policy.md and legal/terms-of-use.md, which are copies of
Legal/ in the app's repository (the words inside the app, from OjanaCore/Legal.swift). When those change in the
app, copy them here and run (consumer-health-data.md lives only here):

    python3 build.py

The app's name, domain, email and beta link live in the lines below, so a change is quick.
"""
import hashlib
import html
import pathlib
import re

APP = "Ojana"
DOMAIN = "ojana.app"
MAKER = "Gati Labs LLC"
EMAIL = "hello@ojana.app"  # questions, privacy requests and the beta (Brand.contactEmail in the app)
FEEDBACK = "feedback@ojana.app"  # ideas and problems (Brand.feedbackEmail in the app)
BETA = "https://testflight.apple.com/join/tCHFGFHr"  # TestFlight public link once there is one; empty shows "Coming soon" instead of Join the beta

root = pathlib.Path(__file__).resolve().parent
# The stylesheet link carries a short fingerprint of style.css, so a browser never shows a new page with an old, cached stylesheet.
STYLE_VERSION = hashlib.sha256((root / "style.css").read_bytes()).hexdigest()[:8]
NAV = [("/#how", "How it works"), ("/#research", "Research"), ("/support.html", "Support"), ("/privacy.html", "Privacy"), ("/terms.html", "Terms")]

# Ojana's feather (BirdDrawing.plume in the app's Shared/UI/Hummingbird.swift): two greens and a gold quill.
FEATHER = """<svg class="feather" viewBox="-24 -20 128 40" aria-hidden="true" focusable="false"><g transform="rotate(-9 40 0)"><path fill="#3BA684" d="M0 0C30 -17.9 78 -17 100 -2L100 0Z" /><path fill="#1C6E66" d="M0 0C30 17.9 78 17 100 2L100 0Z" /><path class="quill" d="M-22 0H86" /></g></svg>"""


def page(filename, title, description, body):
    at_dawn = filename == "index.html"  # the home page opens at sunrise; the others keep the night sky
    nav = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if href == "/" + filename else ""}>{label}</a>'
        for href, label in NAV
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="{"#DCE4F7" if at_dawn else "#0D0B2A"}">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:image" content="https://{DOMAIN}/assets/apple-touch-icon.png">
<link rel="icon" href="/assets/favicon.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="stylesheet" href="/style.css?v={STYLE_VERSION}">
</head>
<body{' class="at-dawn"' if at_dawn else ""}>
<header>
  <div class="wrap">
    <a class="wordmark" href="/"><img src="/assets/apple-touch-icon.png" alt="" width="34" height="34">{APP}</a>
    <nav aria-label="Main">{nav}</nav>
  </div>
</header>
<main>
{body}
</main>
<footer>
  <div class="wrap">
    <div class="top">
      <div>
        <a class="wordmark" href="/"><img src="/assets/apple-touch-icon.png" alt="" width="34" height="34">{APP}</a>
        <p class="say">Better habits,<br>built into your day.</p>
      </div>
      <div>
        <h3>Help</h3>
        <ul><li>Contact: <a href="mailto:{EMAIL}">{EMAIL}</a></li><li>Feedback: <a href="mailto:{FEEDBACK}">{FEEDBACK}</a></li><li><a href="/support.html">Support</a></li></ul>
      </div>
      <div>
        <h3>{APP}</h3>
        <ul><li><a href="/privacy.html">Privacy policy</a> · <a href="/terms.html">Terms</a></li><li><a href="/consumer-health-data.html">Consumer health data</a></li><li>Made by <a href="https://gati-labs.com">{MAKER}</a></li></ul>
      </div>
    </div>
    <div class="legal">
      <p>© 2026 {MAKER}. All rights reserved.</p>
      <p>Apple, iPhone, Apple Watch and Apple Health are trademarks of Apple Inc. {APP} is for everyday wellbeing. It isn't a medical device and isn't medical advice.</p>
    </div>
  </div>
</footer>
</body>
</html>
"""


def inline(text):
    """Escapes text, then turns bare web and email addresses into links."""
    text = html.escape(text, quote=False)
    text = re.sub(r"(https://[^\s<]+?)([.)]?)(?=[\s,;)]|$)", r'<a href="\1">\1</a>\2', text)
    text = re.sub(r"\b([\w.+-]+@[\w-]+\.[\w.-]*\w)", r'<a href="mailto:\1">\1</a>', text)
    return text


def markdown_to_html(md):
    """The small part of Markdown the policy and terms use: headings, italic lines, bullets, paragraphs."""
    out = []
    for block in md.strip().split("\n\n"):
        block = block.strip()
        if block.startswith("# "):
            out.append(f"<h1>{inline(block[2:])}</h1>")
        elif block.startswith("## "):
            heading = block[3:]
            anchor = re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-")
            out.append(f'<h2 id="{anchor}">{inline(heading)}</h2>')
        elif re.fullmatch(r"_.*_", block, flags=re.S):
            out.append(f'<p class="status">{inline(block[1:-1])}</p>')
        elif block.startswith("- "):
            items = "".join(f"<li>{inline(line[2:])}</li>" for line in block.split("\n") if line.startswith("- "))
            out.append(f"<ul>{items}</ul>")
        else:
            out.append(f"<p>{inline(block)}</p>")
    return "\n".join(out)


def page_head(label, title, lede):
    return f"""<section class="sky page-hero"><div class="narrow"><span class="label">{label}</span><h1>{title}</h1>{f'<p class="lede">{lede}</p>' if lede else ''}</div></section>"""


def legal_page(source, label):
    text = (root / "legal" / source).read_text(encoding="utf-8").strip()
    first, _, rest = text.partition("\n\n")
    title = first.lstrip("# ").split(": ", 1)[-1]
    lede = ""
    if rest.startswith("_"):
        status, _, rest = rest.partition("\n\n")
        lede = inline(status.strip("_"))
    return page_head(label, html.escape(title), lede) + f'\n<div class="narrow prose">\n{markdown_to_html(rest)}\n</div>'


if BETA:
    cta = f'<a class="btn gold" href="{BETA}">Join the beta</a>'
    when = f"Now, as a free beta. <a href=\"{BETA}\">Join the beta</a> on your iPhone and Apple's TestFlight app installs {APP}. It comes to the App Store after the beta."
    closing_line = "Free beta through Apple's TestFlight app, for iPhone and Apple Watch."
    facts_first = "Free beta on TestFlight"
else:
    cta = f'<a class="btn gold" href="mailto:{EMAIL}?subject={APP}%20beta">Ask to join the beta</a>'
    when = f"Soon, for iPhone and Apple Watch. Write to <a href=\"mailto:{EMAIL}?subject={APP}%20beta\">{EMAIL}</a> to join the beta."
    closing_line = "Coming soon to iPhone and Apple Watch."
    facts_first = "Coming soon"

# Choosing a time, then the seven mechanisms (CLAUDE.md), each with the study the app's own FAQ links.
RESEARCH = [
    ("Choosing a time helps you follow through.", f"Across 94 studies, people who planned when and where they'd do something were more likely to reach their goals. So {APP} suggests a time for each habit, not only a reminder.", "Gollwitzer and Sheeran, 2006", "https://doi.org/10.1016/S0065-2601(06)38002-1"),
    ("Sleep sets how hard the day can be.", "After two weeks of six-hour nights, people focused as badly as if they'd been up all night. On a Yellow or Red morning, your plan is lighter.", "Van Dongen and colleagues, 2003", "https://doi.org/10.1093/sleep/26.2.117"),
    ("Focused work goes in your best hours.", "Attention and memory change through the day with your body clock and how long you've been awake. Hard thinking goes where you're most alert.", "Schmidt and colleagues, 2007", "https://doi.org/10.1080/02643290701754158"),
    ("Stress gets a two-minute reset.", "When your watch shows signs of stress and you're free, it offers two minutes of slow breathing, then asks how you feel. Slow sighing breaths lifted people's mood.", "Balban and colleagues, 2023", "https://pmc.ncbi.nlm.nih.gov/articles/PMC9873947/"),
    ("Short breaks keep you fresher.", "Across 22 studies, breaks of up to 10 minutes left people less tired and more energetic. After three meetings in a row, your plan finds one.", "Albulescu and colleagues, 2022", "https://doi.org/10.1371/journal.pone.0272460"),
    ("Every day has a stopping point.", "Across 86 studies, people who switched off from work after hours slept better and were less exhausted. Each day gets a time to stop, and late meetings count against it.", "Wendsche and Lohmann-Haislah, 2017", "https://doi.org/10.3389/fpsyg.2016.02072"),
    ("A steady bedtime, set from tomorrow.", f"In 60,977 adults, steady sleep times mattered more than long nights. {APP} counts back from when tomorrow starts and the sleep you need.", "Windred and colleagues, 2024", "https://doi.org/10.1093/sleep/zsad253"),
]
studies = [
    f'<div><h3>{title}</h3><p>{text}</p><p class="source"><a href="{link}">{source}</a></p></div>'
    for title, text, source, link in RESEARCH
]
FIRST = (0, 1, 2)  # the three behind the page's promise: a time for each habit, sleep, best hours
research = "".join(studies[i] for i in FIRST)
more_research = "".join(s for i, s in enumerate(studies) if i not in FIRST) + f'<div><h3>Check-ins, set beside your days.</h3><p>Say how you feel, and {APP} saves it to Apple Health as your State of Mind, then sets it beside your sleep and stress. What it finds is a pattern so far, never proof of a cause.</p></div>'

home = f"""<section class="sunrise">
  <svg class="rise" viewBox="0 0 1440 720" preserveAspectRatio="none" aria-hidden="true" focusable="false"><path class="under" d="M0 690C360 690 620 640 840 530S1200 310 1440 250V720H0Z" /><path class="line" d="M0 690C360 690 620 640 840 530S1200 310 1440 250" /></svg>
  <div class="wrap sunrise-grid">
    <div class="hero-copy">
      <span class="label">{APP}, for iPhone and Apple Watch</span>
      <h1>Better habits, <em>built into your day.</em></h1>
      <p class="lede">Build good habits for work and for life, like focused work, exercise, reading or a better bedtime. {APP} suggests a time that suits your energy and your calendar. Nothing goes on your calendar until you say yes.</p>
      <div class="buttons">{cta}<a class="btn line" href="#how">See how it works</a></div>
      <div class="facts"><span>{facts_first}</span><span>An iPhone is all you need</span><span>No account</span></div>
    </div>
    <img class="bird" src="/assets/hummingbird.webp" alt="{APP}'s hummingbird, in flight at sunrise" width="767" height="985">
  </div>
</section>
<section id="how">
  <div class="wrap">
    <div class="center stack"><span class="label">Good habits, for work and for life</span><h2>You pick the habit. {APP} finds the time.</h2><p class="lede">Start with one or two. {APP} looks at your energy and your calendar, then suggests one small step at a time.</p></div>
    <div class="halves">
      <div>
        <span class="label">For work</span><h3 class="big">Bring your best to what matters most.</h3>
        <ul>
          <li><b>Focused work in your best hours.</b><span>Time for one important task, when you're likely to think most clearly.</span></li>
          <li><b>Meetings at a better time.</b><span>{APP} finds a good time for a new one, and suggests a better time for one that drains you.</span></li>
          <li><b>Short breaks.</b><span>A walk, a two-minute reset or a glass of water, logged in one tap.</span></li>
          <li><b>A time to stop.</b><span>So your evening is yours.</span></li>
        </ul>
      </div>
      <div>
        <span class="label">For life</span><h3 class="big">Make time for what's good for you.</h3>
        <ul>
          <li><b>Something of your own.</b><span>Read, learn, play music, call family. Add any habit, and {APP} looks for a good time for it.</span></li>
          <li><b>Exercise at a time that fits you.</b><span>An open time you like, clear of your best work hours and your bedtime.</span></li>
          <li><b>A better bedtime.</b><span>A time to wind down, set from when tomorrow starts and the sleep you need.</span></li>
          <li><b>An earlier last coffee.</b><span>Try one change for two weeks, and see whether it helped your sleep.</span></li>
        </ul>
      </div>
    </div>
  </div>
</section>
<section class="dawn day-band" id="energy">
  <div class="wrap day-grid">
    <div class="day-copy">
      <span class="label">Energy points</span>
      <h2>Good habits give you an energy boost.</h2>
      <p class="lede">{APP} shows your energy as points out of 100. Your sleep sets where you start, and your day uses it up. Each good habit adds some back.</p>
      <h3>Encouragement, never pressure.</h3><p>There are no streaks, and you never lose points for missing a habit. You can add up to 15 points a day.</p>
      <h3>Honest about what it is.</h3><p>Energy boosts are here to encourage you. They aren't a measurement.</p>
    </div>
    <div>
      <ol class="day-list points">
        <li><b>Workout</b><span>+5</span></li>
        <li><b>Walk</b><span>+3</span></li>
        <li><b>Asleep on time</b><span>+3</span></li>
        <li><b>Reading</b><span>+2</span></li>
        <li><b>A habit of your own</b><span>+2</span></li>
        <li><b>Short break, or a glass of water</b><span>+1</span></li>
      </ol>
    </div>
  </div>
</section>
<section class="panel day-band" id="calendar">
  <div class="wrap day-grid">
    <div class="day-copy">
      <span class="label">You're always in control</span>
      <h2>Your calendar changes only when you say yes.</h2>
      <p class="lede">{APP} shows you every change first. You choose what to add, and whether it shows as busy or free.</p>
      <h3>See the list.</h3><p>Focused work, a walk, a break, exercise: each one has a checkbox. Uncheck what you don't want, then add the rest in one tap. Undo takes it all back.</p>
      <h3>See your best times.</h3><p>Turn on time slots to see good times for focused work, meetings and tasks on your own calendar. New ones wait for your yes, too.</p>
      <h3>Find a time.</h3><p>Say what a meeting is for and how long it is. {APP} suggests up to three times that suit your energy, then opens a new event with the time filled in. You add the people.</p>
      <h3>Move what drains you.</h3><p>When a demanding meeting lands in your afternoon dip, {APP} suggests a better time and says why. A meeting moves only when you say yes.</p>
    </div>
    <div class="devices single" role="img" aria-label="Add to your calendar? A list with focused work, a walk and a run, each with a checkbox and shown as busy, then Add 3 to calendar and Not now">
      <div class="phone front"><img src="/assets/screen-calendar.jpg" alt="" width="552" height="1200" loading="lazy"></div>
    </div>
  </div>
</section>
<section class="dawn day-band">
  <div class="wrap day-grid">
    <div class="day-copy">
      <span class="label">Your day</span>
      <h2>Room for work, and for you.</h2>
      <p class="lede">Your day, hour by hour. Tap any part to see why it's there.</p>
      <ol class="day-list">
        <li><time>9:30</time><span class="dot deep"></span><div><b>Focused work, 90 minutes</b><span>In your best hours</span></div></li>
        <li><time>11:50</time><span class="dot walk"></span><div><b>Walk, 15 minutes</b><span>One of your habits, for 3 energy points</span></div></li>
        <li><time>6:15</time><span class="dot stop"></span><div><b>Stop work</b><span>So your mind has time to switch off</span></div></li>
        <li><time>9:00</time><span class="dot walk"></span><div><b>Read, 20 minutes</b><span>Before bed, for 2 energy points</span></div></li>
      </ol>
    </div>
    <div class="devices single" role="img" aria-label="One day in Plan, hour by hour: focused work suggested at 9:30 AM, a 15-minute walk for 3 energy points, and a better time for a budget review">
      <div class="phone front"><img src="/assets/screen-good-times.jpg" alt="" width="552" height="1200" loading="lazy"></div>
    </div>
  </div>
</section>
<section class="morning">
  <div class="wrap hero-grid">
    <div class="devices" role="img" aria-label="{APP}'s Today screen, with a hummingbird on the line of the day's energy, the day's meetings and habits with their energy points, and three ideas for today, starting with a walk outside, and its Plan screen, with the week's meetings and tomorrow's meetings and habits">
      <div class="phone back"><img src="/assets/screen-plan-dark.jpg" alt="" width="552" height="1200"></div>
      <div class="phone front"><img src="/assets/screen-today-light.jpg" alt="" width="552" height="1200"></div>
    </div>
    <div class="hero-copy">
      <span class="label">Every morning</span>
      <h2>A day that fits how you slept.</h2>
      <p class="lede">{APP} has a few ideas for your day, the best one first. Take the ones you like. After a rough night, it suggests a lighter day.</p>
      <div class="from">{FEATHER}<span><small>Today</small>You're free until 11:10 AM. Want to take a walk outside?</span></div>
      <p class="lede">Your iPhone estimates your sleep. An Apple Watch adds your overnight recovery.</p>
    </div>
  </div>
</section>
<section class="day-band" id="tonight">
  <div class="wrap day-grid">
    <div class="day-copy">
      <span class="label">Tonight and tomorrow</span>
      <h2>A better tomorrow starts tonight.</h2>
      <p class="lede">The evening shapes how you'll show up in the morning.</p>
      <h3>A last coffee time.</h3><p>Log a drink in a tap. {APP} shows about how much caffeine is still in your system, and when to have your last coffee.</p>
      <h3>A bedtime that fits tomorrow.</h3><p>It's counted back from the first thing on tomorrow's calendar and the sleep you need.</p>
      <h3>A gentle alarm.</h3><p>Your iPhone rings softly, then gets louder. Wear an Apple Watch to bed, and it wakes you if you stir in the 25 minutes before.</p>
    </div>
    <div class="devices" role="img" aria-label="{APP}'s Body screen, with a week of recovery colors, and its Habits screen, with sleep on time, caffeine and exercise, each with its last seven days">
      <div class="phone back"><img src="/assets/screen-body-light.jpg" alt="" width="552" height="1200" loading="lazy"></div>
      <div class="phone front"><img src="/assets/screen-habits-light.jpg" alt="" width="552" height="1200" loading="lazy"></div>
    </div>
  </div>
</section>
<section class="day-band" id="without-a-watch">
  <div class="wrap day-grid">
    <div class="day-copy">
      <span class="label">iPhone, with or without a watch</span>
      <h2>An iPhone is all you need.</h2>
      <p class="lede">{APP} estimates your sleep from when your iPhone was still, and plans around your calendar.</p>
      <h3>Build the same habits.</h3><p>Choose one, or add your own. {APP} looks for a good time around your calendar, and you mark it done with a tap.</p>
      <h3>Say how rested you feel.</h3><p>One tap each morning: Rested, Okay or Worn out. Your answer and your sleep set how hard the day should be.</p>
      <h3>Check your energy as you go.</h3><p>After three meetings in a row, {APP} asks how your energy is, and can offer a two-minute reset or lighter tasks.</p>
      <h3>Add an Apple Watch any time.</h3><p>It adds your overnight recovery and signs of stress as they happen. Your history stays.</p>
    </div>
    <div class="devices single" role="img" aria-label="Today without a watch: the day's estimated energy, and the question How rested do you feel, with Rested, Okay and Worn out">
      <div class="phone front"><img src="/assets/screen-no-watch.jpg" alt="" width="552" height="1200" loading="lazy"></div>
    </div>
  </div>
</section>
<section id="research">
  <div class="wrap">
    <div class="center stack"><span class="label">Built on research</span><h2>Every suggestion has a reason.</h2><p class="lede">The studies are linked here and in the app's Help.</p></div>
    <div class="grid research">{research}</div>
    <details class="more"><summary>Five more reasons</summary><div class="grid research">{more_research}</div></details>
  </div>
</section>
<section class="panel">
  <div class="wrap">
    <div class="center"><span class="label">What {APP} stands for</span></div>
    <div class="grid">
      <div><h3>Fresher, not busier.</h3><p>No streaks, no lost points and no pressure to do more. A good day here has breaks, a walk and a time to stop.</p></div>
      <div><h3>Honest about estimates.</h3><p>Fitness age, energy and stress are {APP}'s estimates, and energy boosts are encouragement. The app says so. {APP} isn't a medical device, so trust how you feel.</p></div>
      <div><h3>Private by design.</h3><p>No account and no server. Your readings stay on your iPhone and Apple Watch, and {APP} never sends your health readings to us or anyone else. <a href="/privacy.html">Read the privacy policy.</a></p></div>
    </div>
  </div>
</section>
<section>
  <div class="narrow">
    <div class="center stack faq-head"><h2>Questions</h2>{FEATHER}</div>
    <details><summary>What does {APP} do?</summary><p>{APP} helps you build good habits, for work and for life. Pick a habit, and it suggests a time that suits your energy and your calendar. Each one you do gives you an energy boost. {APP} also finds good times for focused work and meetings. Nothing goes on your calendar until you say yes.</p></details>
    <details><summary>What do I need?</summary><p>An iPhone with iOS 18 or later is all you need. An Apple Watch adds more, like signs of stress as they happen. An Oura ring or Garmin watch works through Apple Health for sleep, heart rate and your plan, without heart rate variability or cardio fitness.</p></details>
    <details><summary>Does it work without a watch?</summary><p>Yes. Your iPhone estimates your sleep, and you say how rested you feel. In a <a href="https://doi.org/10.1002/job.541">study of 99 workers</a>, feeling recovered in the morning went with a better day's work, so your answer helps set how hard the day is. Recovery and stress need a watch or ring, so they're hidden.</p></details>
    <details><summary>What does {APP} do that my watch doesn't?</summary><p>Your watch measures your body. {APP} sets those readings beside your calendar and plans your day from both: when to focus, when to meet, when to take a break and when to stop.</p></details>
    <details><summary>How does {APP} know my energy?</summary><p>It's an estimate, in points out of 100. It starts each morning from your sleep, and from your overnight readings if you wear a watch or ring. Being awake takes about 2.5 points an hour, and meetings and stress take more. Good habits, naps and body scans add to it.</p></details>
    <details><summary>How do energy points work?</summary><p>Good habits add energy points, such as 5 for a workout, 3 for a walk and 1 for a short break. You can add up to 15 a day, and you never lose points for missing a habit. Energy boosts are here to encourage you. They aren't a measurement, and the values are {APP}'s own choice.</p></details>
    <details><summary>Will {APP} change my calendar?</summary><p>Only when you say yes. {APP} shows you every change first, and you choose which ones to make. It may suggest a better time for a meeting, and that waits for your yes, too. If you set the meeting up, your calendar tells the people invited.</p></details>
    <details><summary>What can other people see on my calendar?</summary><p>You choose: the name and time, only that you're busy, or that you're free. Names can be hidden only on a Google or Outlook calendar you connect. Nothing about your sleep, energy or stress goes on your calendar. Time slots are off until you turn them on.</p></details>
    <details><summary>Will my time slots change by themselves?</summary><p>No. Each morning, {APP} may suggest new times for that day, to match your energy. They wait in the app until you see the list and say yes. A time slot you move or delete yourself stays as you left it.</p></details>
    <details><summary>Does {APP} need my contacts?</summary><p>No. You add people to a meeting in your own calendar. {APP} keeps only how many people are invited to a meeting, not who they are.</p></details>
    <details><summary>What about workouts?</summary><p>{APP} sizes and times a session to how you recovered, then opens the app made for it: runs in Gladmile, strength and Flow in Quiet Fitness, anything else in Apple's Workout app. The result comes back through Apple Health.</p></details>
    <details><summary>Does it work with Outlook and Google Calendar?</summary><p>Yes. {APP} reads the calendars already on your iPhone, and can also connect a Microsoft 365 or Google account. With Google, it uses only your account's own calendar. You sign in on their own page, so {APP} never sees your password.</p></details>
    <details><summary>Where does my data go?</summary><p>Your readings stay on your iPhone and Apple Watch. What you log, your settings and each morning's color can go into your own iCloud Backup, and you can switch that off. Only the blocks and time slots you add go on your calendar, and they say nothing about your health.</p></details>
    <details><summary>Is this medical advice?</summary><p>No. {APP} is for everyday wellbeing. Its readings and plans are estimates and can be wrong. If you're worried about your health, talk to a doctor.</p></details>
    <details><summary>When can I get it?</summary><p>{when}</p></details>
    <details><summary>How do I get in touch?</summary><p>Write to <a href="mailto:{EMAIL}">{EMAIL}</a> with a question, or <a href="mailto:{FEEDBACK}">{FEEDBACK}</a> with an idea or a problem. More help is on the <a href="/support.html">support page</a>.</p></details>
  </div>
</section>
<section class="sky closing center">
  <div class="wrap stack">
    <h2>Excel at work. <em>Thrive in life.</em></h2>
    <p class="lede">{closing_line}</p>
    <div class="buttons">{cta}</div>
  </div>
</section>"""

support = page_head("Support", "We're glad to help.", "Write to us any time.") + f"""
<div class="narrow prose">
<div class="contact">
  <h2>Contact</h2>
  <p><b>Questions:</b> <a href="mailto:{EMAIL}">{EMAIL}</a></p>
  <p><b>Ideas and problems:</b> <a href="mailto:{FEEDBACK}">{FEEDBACK}</a>. In the app, open Settings and tap Send feedback. The email includes your app and iOS versions, and nothing about your health.</p>
  <p>{APP} has no account and no server, so we can't see your data. If something looks wrong, tell us what you saw and on which screen, and include a screenshot if you can.</p>
</div>
<h2>A reading is missing.</h2>
<p>{APP} reads Apple Health, so a reading shows once your watch has synced it. Some take a few minutes, and overnight ones need a night's wear. If one never comes, open {APP}'s Settings, then Apple Health access. For fitness, turn on Cardio Fitness, Biological Sex and Date of Birth.</p>
<h2>How do I connect a Google or Outlook calendar?</h2>
<p>{APP} reads the calendars on your iPhone, and can also connect a Microsoft 365 or Google calendar. You sign in on Microsoft's or Google's own page, so {APP} never sees your password. If an account belongs to your employer or school, connect it only if they allow it.</p>
<h2>What happens when I get a new iPhone?</h2>
<p>Restore it from your iCloud Backup, then set up {APP}. Your history, each morning's color and your settings come back. Apple Health readings aren't in {APP}'s backup. {APP} reads them again, so keep Health turned on in your iPhone's Settings, under your name, then iCloud. Then sign in to your Google or Outlook calendar again.</p>
<p>No iCloud Backup? Export everything to a file in {APP}'s Settings, then import it on the new iPhone.</p>
<h2>How do I delete my data?</h2>
<p>Use Delete everything in the app's settings. It removes everything {APP} keeps on your iPhone, including its nightly copies and any calendar sign-in. What {APP} saved to Apple Health stays there until you delete it in the Health app. The <a href="/privacy.html">privacy policy</a> has the details.</p>
<h2>Who makes {APP}?</h2>
<p>{MAKER}, a New York limited liability company. Write to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</div>"""

not_found = page_head("Page not found", "This page isn't here.", 'The link may be old. <a href="/">Go to the home page</a>.')

pages = {
    "index.html": (f"{APP}: better habits, built into your day", f"Build good habits for work and for life. {APP} suggests a time for each that suits your energy and your calendar. For iPhone, with or without an Apple Watch.", home),
    "privacy.html": (f"{APP}: Privacy policy", f"What {APP} reads, keeps and shares. No account, no server, no advertising.", legal_page("privacy-policy.md", "Privacy")),
    "terms.html": (f"{APP}: Terms", f"{APP} uses Apple's Standard End User License Agreement, with a few short terms. Made by {MAKER}.", legal_page("terms-of-use.md", "Terms")),
    "consumer-health-data.html": (f"{APP}: Consumer health data", f"What {APP} does with health information, for US state consumer health data laws.", legal_page("consumer-health-data.md", "Privacy")),
    "support.html": (f"{APP}: Support", f"Help with {APP}, and how to contact us.", support),
    "404.html": (f"{APP}: Page not found", f"This page isn't on {DOMAIN}.", not_found),
}
for name, (title, description, body) in pages.items():
    (root / name).write_text(page(name, title, description, body), encoding="utf-8")
print("Wrote " + ", ".join(pages))
