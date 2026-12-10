"""Nami, Ohara's navigator: charts Prowlarr's course on a fresh install (a login, which
the settings show, FlareSolverr, two public indexers that file manga under Books), so
that a library set up from nothing searches at once, and lets the settings add and
remove indexers without opening Prowlarr.

Each function is given call(method, path, body=None), which asks Prowlarr's API and
returns its answer (ohara.py makes it with the API key, and turns a refusal into
Refused); none imports ohara. Nami only ever adds to a Prowlarr nobody has set up:
a login already chosen, a FlareSolverr already there, indexers already added are left
as they are."""

import html
import json
import re
import secrets

FLARESOLVERR_TAG = "flaresolverr"
# public, no account asked, manga under Books
STARTERS = ("nyaasi", "knaben")
LOGIN = "ohara"
# fields of an indexer's form the settings never show: Prowlarr fills them itself
HIDDEN_FIELDS = {"definitionFile", "baseUrl", "torrentBaseSettings.seedRatio"}


class Refused(Exception):
    """Prowlarr refused what it was asked (a field missing, a site that does not answer)."""


def refusal(body):
    """Prowlarr's words for a refusal: its list of failures, or whatever it said."""
    try:
        failures = json.loads(body)
    except ValueError:
        return body.decode(errors="replace") if isinstance(body, bytes) else str(body)
    if isinstance(failures, list):
        return " ".join(f.get("errorMessage", "") for f in failures if isinstance(f, dict)).strip() or "refused"
    if isinstance(failures, dict):
        return failures.get("message") or failures.get("errorMessage") or "refused"
    return str(failures)


def chart(call, flaresolverr_url="", starters=STARTERS, keep_login=lambda login: None):
    """Sets up what a fresh Prowlarr lacks; returns what was done, and the login made
    (None when Prowlarr had one). The login is given to keep_login as soon as it is
    made: were the rest to fail, Prowlarr would have it and not say it again."""
    done = []
    try:
        login = secure(call)
    except Refused:  # a Prowlarr that wants more than a login: the rest is set up all the same
        login = None
    if login:
        keep_login(login)
        done.append("login")
    proxied = any(p.get("implementation") == "FlareSolverr" for p in call("GET", "/api/v1/indexerProxy"))
    if flaresolverr_url and not proxied and add_flaresolverr(call, flaresolverr_url, flaresolverr_tag(call)):
        done.append("flaresolverr")
    tag = existing_tag(call)
    if not call("GET", "/api/v1/indexer"):
        done += add_starters(call, starters, tag)
    return done, login


def secure(call):
    """A fresh Prowlarr asks whoever opens it to make a login first: a login is made
    for it, {"username", "password"}, for the settings to show. (No login at home would
    need Prowlarr told every name the house reaches it by, its Allowed Hosts.)"""
    host = call("GET", "/api/v1/config/host")
    if (host.get("authenticationMethod") or "none").lower() != "none":
        return None
    password = secrets.token_urlsafe(12)
    host.update(authenticationMethod="forms", authenticationRequired="enabled",
                username=LOGIN, password=password, passwordConfirmation=password)
    call("PUT", "/api/v1/config/host", host)
    return {"username": LOGIN, "password": password}


def existing_tag(call):
    """The id of the tag FlareSolverr's indexers wear, or None."""
    return next((t["id"] for t in call("GET", "/api/v1/tag") if t.get("label") == FLARESOLVERR_TAG), None)


def flaresolverr_tag(call):
    """The id of the tag FlareSolverr's indexers wear, made if missing."""
    found = existing_tag(call)
    return found if found is not None else call("POST", "/api/v1/tag", {"label": FLARESOLVERR_TAG})["id"]


def add_flaresolverr(call, url, tag):
    """FlareSolverr as Prowlarr's proxy for the sites behind Cloudflare, unless it does
    not answer."""
    proxy = next(p for p in call("GET", "/api/v1/indexerProxy/schema") if p.get("implementation") == "FlareSolverr")
    proxy.update(name="FlareSolverr", tags=[tag])
    for f in proxy["fields"]:
        if f["name"] == "host":
            f["value"] = url
    try:
        call("POST", "/api/v1/indexerProxy", proxy)
    except Refused:
        return False
    return True


def add_starters(call, starters, tag):
    schema = call("GET", "/api/v1/indexer/schema")
    added = []
    for name in starters:
        try:
            call("POST", "/api/v1/indexer", filled(definition(schema, name), {}, tag))
        except (Refused, KeyError):  # gone from Prowlarr, or not answering today: the settings can add it later
            continue
        added.append(name)
    return added


# ---------- the indexers, from the settings ----------

def definition(schema, name):
    """The schema entry of an indexer, by its definition's name or its own name, in any
    case (Prowlarr's own indexers are named Knaben, its Cardigann ones nyaasi)."""
    name = name.lower()
    for entry in schema:
        if name in ((entry.get("definitionName") or "").lower(), entry.get("name", "").lower()):
            return entry
    raise KeyError(name)


def has_books(entry):
    cats = (entry.get("capabilities") or {}).get("categories") or []
    return any(c.get("id", 0) // 1000 == 7 for c in cats)


def catalog(schema, added=()):
    """Every indexer Prowlarr knows, as the settings list it: those with books first,
    then French ones, then public ones, and whether each is added already."""
    added = {a.lower() for a in added}
    out = [{"definition": e.get("definitionName") or e["name"], "name": e["name"], "language": e.get("language") or "",
            "privacy": e.get("privacy") or "", "description": e.get("description") or "", "books": has_books(e),
            "added": e["name"].lower() in added} for e in schema]
    return sorted(out, key=lambda i: (not i["books"], not i["language"].startswith("fr"), i["privacy"] != "public", i["name"].lower()))


def info_text(value):
    """An info field's HTML, said as plain text with its first link apart."""
    link = re.search(r'href="([^"]+)"', value or "")
    text = html.unescape(re.sub(r"<[^>]+>", "", value or "")).strip()
    return text, link.group(1) if link else None


def form_field(f):
    field = {"name": f["name"], "label": f.get("label") or f["name"], "type": f.get("type"), "value": f.get("value"),
             "help": f.get("helpText") or ""}
    if f.get("type") == "select":
        field["options"] = [{"value": o["value"], "name": o["name"]} for o in f.get("selectOptions") or []]
    if f.get("type") == "info":
        field["value"], field["link"] = info_text(f.get("value"))
    return field


def form(entry):
    """What the settings ask to add an indexer: its fields that are not advanced, and
    whether it wants a captcha solved (only Prowlarr itself can show that)."""
    shown = [f for f in entry.get("fields", []) if not f.get("advanced") and f["name"] not in HIDDEN_FIELDS]
    return {"definition": entry.get("definitionName") or entry["name"], "name": entry["name"],
            "description": entry.get("description") or "", "privacy": entry.get("privacy") or "",
            "link": (entry.get("indexerUrls") or [None])[0],
            "captcha": any(f.get("type") == "cardigannCaptcha" for f in shown),
            "fields": [form_field(f) for f in shown if f.get("type") != "cardigannCaptcha"]}


def filled(entry, values, tag=None):
    """The schema entry made into an indexer to add: on, with the values typed in the
    settings, and FlareSolverr's tag (Prowlarr only calls it on a Cloudflare page)."""
    body = dict(entry, enable=True, appProfileId=entry.get("appProfileId") or 1, priority=entry.get("priority") or 25,
                tags=[tag] if tag is not None else [])
    body["fields"] = [dict(f, value=values[f["name"]]) if f["name"] in values else f for f in entry.get("fields", [])]
    return body


def add(call, schema, name, values):
    """Adds an indexer from the settings, and returns its name; Prowlarr tries it first
    and refuses it if it does not answer."""
    entry = definition(schema, name)
    call("POST", "/api/v1/indexer", filled(entry, values, existing_tag(call)))
    return entry["name"]


def remove(call, name):
    for i in call("GET", "/api/v1/indexer"):
        if i.get("name") == name:
            call("DELETE", f"/api/v1/indexer/{i['id']}")
            return
    raise KeyError(name)
