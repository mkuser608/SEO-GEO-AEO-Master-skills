#!/usr/bin/env python3
"""Report which search and AI crawlers a site allows, from robots.txt and live responses.

Usage:
  python3 check_ai_crawlers.py https://example.com/some-page
  python3 check_ai_crawlers.py https://example.com/some-page --probe
  python3 check_ai_crawlers.py https://example.com/ --json

Without --probe only robots.txt is fetched. With --probe the page is also requested once
per crawler user agent. Probe only sites you own or are allowed to test.

A probe comes from your IP address, not the crawler's. A firewall that verifies crawler IPs may
block the probe and still admit the real crawler, so confirm any block in server or CDN logs.
"""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

# token, operator, purpose, does the operator say robots.txt is honored, probe user agent.
# Probe user agents carry the right token but are shortened forms of the real strings.
CRAWLERS = [
    ("Googlebot", "Google", "search", "yes", "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"),
    ("Bingbot", "Microsoft", "search", "yes", "Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)"),
    ("OAI-SearchBot", "OpenAI", "search", "yes", "Mozilla/5.0 (compatible; OAI-SearchBot/1.0; +https://openai.com/searchbot)"),
    ("Claude-SearchBot", "Anthropic", "search", "yes", "Mozilla/5.0 (compatible; Claude-SearchBot/1.0)"),
    ("PerplexityBot", "Perplexity", "search", "yes", "Mozilla/5.0 (compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)"),
    ("Applebot", "Apple", "search", "yes", "Mozilla/5.0 (compatible; Applebot/0.1; +http://www.apple.com/go/applebot)"),
    ("DuckDuckBot", "DuckDuckGo", "search", "yes", "DuckDuckBot/1.1; (+http://duckduckgo.com/duckduckbot.html)"),
    ("DuckAssistBot", "DuckDuckGo", "search", "yes", "DuckAssistBot/1.2; (+http://duckduckgo.com/duckassistbot.html)"),
    ("Amzn-SearchBot", "Amazon", "search", "yes", "Mozilla/5.0 (compatible; Amzn-SearchBot/0.1)"),
    ("Meta-WebIndexer", "Meta", "search", "yes", "meta-webindexer/1.1"),
    ("MistralAI-Index", "Mistral", "search", "not stated", "Mozilla/5.0 (compatible; MistralAI-Index/1.0; +https://docs.mistral.ai/robots)"),
    ("ChatGPT-User", "OpenAI", "user request", "may not apply", "Mozilla/5.0 (compatible; ChatGPT-User/1.0; +https://openai.com/bot)"),
    ("Claude-User", "Anthropic", "user request", "yes", "Mozilla/5.0 (compatible; Claude-User/1.0)"),
    ("Perplexity-User", "Perplexity", "user request", "generally ignored", "Mozilla/5.0 (compatible; Perplexity-User/1.0)"),
    ("MistralAI-User", "Mistral", "user request", "yes", "Mozilla/5.0 (compatible; MistralAI-User/1.0; +https://docs.mistral.ai/robots)"),
    ("GPTBot", "OpenAI", "training", "yes", "Mozilla/5.0 (compatible; GPTBot/1.1; +https://openai.com/gptbot)"),
    ("ClaudeBot", "Anthropic", "training", "yes", "Mozilla/5.0 (compatible; ClaudeBot/1.0)"),
    ("Google-Extended", "Google", "training and Gemini app grounding", "yes", None),
    ("Applebot-Extended", "Apple", "training", "yes", None),
    ("Amazonbot", "Amazon", "products and training", "yes", "Mozilla/5.0 (compatible; Amazonbot/0.1)"),
    ("Meta-ExternalAgent", "Meta", "training and indexing", "yes", "meta-externalagent/1.1"),
    ("MistralAI-Training", "Mistral", "training", "yes", None),
    ("__usage_ai-training", "shared draft signal", "training preference", "draft", None),
]
# Tokens for which a "*" group does not count, by the owner's own definition.
NO_WILDCARD = {"__usage_ai-training"}
# Crawlers that follow another crawler's group when they have none of their own.
FALLBACK = {"Applebot": "Googlebot"}
MAX_ROBOTS = 500 * 1024


def fetch(url, agent, limit=300_000):
    """Return (status, final_url, headers, body). Status is None on a network failure."""
    req = urllib.request.Request(url, headers={"User-Agent": agent, "Accept": "text/html,text/plain,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=20) as res:
            return res.status, res.geturl(), res.headers, res.read(limit)
    except urllib.error.HTTPError as err:
        return err.code, url, err.headers, err.read(limit)
    except (OSError, ValueError) as err:
        return None, url, {}, str(err).encode()


def parse_robots(text):
    """Parse to a list of (set of agent tokens, list of (is_allow, path)), per RFC 9309."""
    groups, agents, rules, in_rules = [], set(), [], False
    for line in text.lstrip("\ufeff").splitlines():
        line = line.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        key = key.lower()
        if key == "user-agent":
            if in_rules:
                groups.append((agents, rules))
                agents, rules, in_rules = set(), [], False
            match = re.match(r"[A-Za-z_-]+", value)
            agents.add("*" if value.startswith("*") else (match.group(0).lower() if match else value.lower()))
        elif key in ("allow", "disallow") and agents:
            in_rules = True
            if value:
                rules.append((key == "allow", value))
    if agents:
        groups.append((agents, rules))
    return groups


def normalize(path):
    return urllib.parse.quote(path, safe="/?#[]@!$&'()*+,;=%:~-._")


def rule_matches(rule, path):
    anchored = rule.endswith("$")
    body = rule[:-1] if anchored else rule
    pattern = ".*".join(re.escape(part) for part in normalize(body).split("*"))
    return re.match(pattern + ("$" if anchored else ""), path) is not None


def rules_for(groups, token):
    """Return (rules, name of the group used), or (None, None) when no group applies."""
    for name in filter(None, (token, FALLBACK.get(token))):
        own = [r for agents, r in groups if name.lower() in agents]
        if own:
            return [rule for r in own for rule in r], name
    if token not in NO_WILDCARD:
        star = [r for agents, r in groups if "*" in agents]
        if star:
            return [rule for r in star for rule in r], "*"
    return None, None


def is_allowed(rules, path):
    """Longest matching rule wins, and allow wins a tie."""
    if path == "/robots.txt":
        return True
    best = (-1, True)
    for allow, rule in rules or []:
        if rule_matches(rule, normalize(path)):
            best = max(best, (len(rule.encode()), allow))
    return best[1]


def path_of(url):
    parts = urllib.parse.urlsplit(url)
    return (parts.path or "/") + (f"?{parts.query}" if parts.query else "")


def visible_text_length(html):
    html = re.sub(r"(?is)<(script|style|noscript|template)\b.*?</\1>", " ", html)
    return len(re.sub(r"\s+", " ", re.sub(r"(?s)<[^>]+>", " ", html)).strip())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--probe", action="store_true", help="also request the page with each crawler's user agent")
    ap.add_argument("--delay", type=float, default=1.0, help="seconds between probe requests (default 1)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    parts = urllib.parse.urlsplit(args.url)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        ap.error("give a full http or https URL")

    robots_url = f"{parts.scheme}://{parts.netloc}/robots.txt"
    code, final, _, body = fetch(robots_url, "Mozilla/5.0 (compatible; seo-audit/1.0)", MAX_ROBOTS)
    if code is None or code >= 500 or code == 429:
        note, groups = "unreachable: RFC 9309 crawlers must assume everything is disallowed", None
    elif 400 <= code < 500:
        note, groups = "unavailable: no crawl restrictions apply", []
        if code in (401, 403):
            note += "; a firewall may have refused this script, so open the file in a browser too"
    else:
        note, groups = "ok", parse_robots(body.decode("utf-8", "replace"))
        if body.lstrip()[:1] == b"<":
            note = "WARNING: robots.txt looks like an HTML page"

    results = []
    for token, operator, purpose, honors, agent in CRAWLERS:
        rules, used = rules_for(groups or [], token)
        if groups is None:
            verdict = "unknown"
        elif token == "__usage_ai-training" and rules is None:
            verdict = "not set"
        else:
            verdict = "allowed" if is_allowed(rules, path_of(args.url)) else "BLOCKED"
        row = {"token": token, "operator": operator, "purpose": purpose, "robots": verdict,
               "group": used or "none", "honors_robots": honors}
        if args.probe and agent:
            status, _, headers, page = fetch(args.url, agent)
            row["http"] = status
            row["text_chars"] = visible_text_length(page.decode("utf-8", "replace")) if status == 200 else 0
            row["x_robots_tag"] = headers.get("X-Robots-Tag", "") if headers else ""
            time.sleep(max(args.delay, 0))
        results.append(row)

    report = {"url": args.url, "robots_url": final, "robots_status": code, "robots_note": note, "crawlers": results}
    if args.json:
        print(json.dumps(report, indent=2))
        return 0
    print(f"URL         {args.url}\nrobots.txt  {final} -> {code} ({note})\n")
    head = f"{'Token':21}{'Operator':21}{'robots.txt':12}{'Group':21}"
    print(head + (f"{'HTTP':6}{'Text chars':12}" if args.probe else "") + "Purpose")
    for r in results:
        line = f"{r['token']:21}{r['operator']:21}{r['robots']:12}{r['group']:21}"
        if args.probe:
            line += f"{str(r.get('http', '-')):6}{str(r.get('text_chars', '-')):12}"
        print(line + r["purpose"])
    if args.probe:
        print("\nProbes came from this machine's IP. Confirm any difference in server or CDN logs.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
