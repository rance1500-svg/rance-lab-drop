#!/usr/bin/env python3
"""
Top 100 sender — Apple Mail (iCloud) via AppleScript.
Personalized first line. 30s jitter. Full log.
DRY RUN by default. Pass --send to actually fire.
"""
import json, subprocess, time, sys, os, html
from pathlib import Path

ROOT = Path(__file__).parent
CONTACTS = json.loads((ROOT/"top100.json").read_text())
LANDING = "https://rance1500-svg.github.io/rance-lab-drop/"
SUBJECT = "from the lab"
LOG = ROOT/"send_log.txt"
DRY = "--send" not in sys.argv

def first_name(n): return n.strip().split()[0].title()

def body_html(name):
    fn = first_name(name)
    return f"""<div style="background:#0a0a0a;padding:48px 16px;font-family:-apple-system,Helvetica,Arial,sans-serif;">
<div style="max-width:600px;margin:0 auto;color:#f4f1ea;">
<div style="font-family:Georgia,serif;font-size:11px;letter-spacing:2px;color:#c8a45c;text-transform:uppercase;margin-bottom:36px;">RANCE 1500 &middot; PRIVATE NOTE</div>
<div style="font-family:Georgia,serif;font-size:30px;line-height:1.2;margin-bottom:24px;">Hey {html.escape(fn)} &mdash; hope you and the family good.</div>
<p style="font-size:16px;line-height:1.7;color:#e8e4dc;">Been locked in building, and just put something together I wanted you to see &mdash; a confidential deck plus a new chapter with WePlay, <strong>WPFH</strong>.</p>
<p style="font-size:16px;line-height:1.7;color:#e8e4dc;">Thought of you, so I&rsquo;m sending it your way. No pressure. If there&rsquo;s anything you ever need, where I could be of service or bring value, I&rsquo;m always here.</p>
<p style="font-size:16px;line-height:1.7;color:#e8e4dc;">Also been deep in agentic architecture, working with a group that&rsquo;s really shifting culture and changing how a lot of companies are moving right now. Would love to tap in and share more with you when we get a moment.</p>
<div style="height:1px;background:#1f1d1a;margin:36px 0;"></div>
<a href="{LANDING}" style="display:block;padding:22px 24px;border:1px solid #1f1d1a;border-radius:14px;text-decoration:none;color:#f4f1ea;background:#0d0d0d;margin-bottom:14px;">
  <div style="font-size:11px;letter-spacing:2px;color:#c8a45c;text-transform:uppercase;">The Deck &amp; The Brief</div>
  <div style="font-family:Georgia,serif;font-size:20px;margin-top:6px;">WePlay &mdash; Cultural IP Venture Platform</div>
  <div style="font-size:13px;color:#9a958c;margin-top:4px;">Confidential &middot; WPFH chapter &middot; Dopson Partnership Intelligence</div>
</a>
<div style="margin-top:48px;font-family:Georgia,serif;font-size:20px;">Rance</div>
<div style="font-size:11px;letter-spacing:2px;color:#9a958c;text-transform:uppercase;margin-top:4px;">1500 &middot; DOPTECH &middot; WePlay</div>
</div></div>"""

def body_plain(name):
    fn = first_name(name)
    return f"""Hey {fn} — hope you and the family good.

Been locked in building, and just put something together I wanted you to see — a confidential deck plus a new chapter with WePlay, WPFH.

Thought of you, so I'm sending it your way. No pressure. If there's anything you ever need, where I could be of service or bring value, I'm always here.

Also been deep in agentic architecture, working with a group that's really shifting culture and changing how a lot of companies are moving right now. Would love to tap in and share more with you when we get a moment.

{LANDING}

— Rance
1500 · DOPTECH · WePlay"""

def send_one(to_email, name):
    content = body_plain(name).replace('"','\\"').replace('\n','\\n')
    script = f'''
tell application "Mail"
    set newMessage to make new outgoing message with properties {{subject:"{SUBJECT}", content:"{content}", visible:false}}
    tell newMessage
        make new to recipient at end of to recipients with properties {{address:"{to_email}"}}
        send
    end tell
end tell
'''
    if DRY:
        return "DRY"
    r = subprocess.run(["osascript","-e",script], capture_output=True, text=True, timeout=30)
    if r.returncode != 0:
        return f"ERR: {r.stderr.strip()[:200]}"
    return "OK"

def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with LOG.open("a") as f: f.write(line+"\n")

def main():
    log(f"=== TOP 100 SEND === DRY={DRY} count={len(CONTACTS)}")
    sent = errs = 0
    for i,c in enumerate(CONTACTS,1):
        name, email = c.get('n','friend'), c.get('e','')
        if not email or '@' not in email:
            log(f"{i:3}/100 SKIP no-email {name}"); continue
        result = send_one(email, name)
        if result == "OK": sent += 1
        elif result == "DRY": pass
        else: errs += 1
        log(f"{i:3}/100 {result:6} {name} <{email}>")
        if not DRY and i < len(CONTACTS):
            time.sleep(30)  # 30s pacing → ~50min total
    log(f"=== DONE === sent={sent} errs={errs} dry={DRY}")

if __name__ == "__main__": main()
