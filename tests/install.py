"""Ohara installed from nothing, for real, as someone who has only Docker would: a
copy of the sources as a clone gives them (the files git keeps), `docker compose up
-d`, nothing else; the image is built there, as on anyone's machine. Each scenario
gets its own folder, Compose project and ports, and is taken down after, its image
with it.

    python3 tests/install.py                 # every scenario
    python3 tests/install.py fresh           # some of them
    python3 tests/install.py --keep fresh    # left running, to look around

The folders go under ~/.ohara-install-tests, as Docker on a Mac only sees the home
folder (colima's default). Needs the internet: Prowlarr tries Nyaa and Knaben before
taking them."""

import argparse
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = Path(os.environ.get("OHARA_INSTALL_TESTS", Path.home() / ".ohara-install-tests"))


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def ask(url, data=None, headers=None, method=None, timeout=10):
    """(status, final url, JSON or text) of an HTTP request; status 0 when nothing answers."""
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, method=method, headers={"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw, status, final = r.read(), r.status, r.geturl()
    except urllib.error.HTTPError as e:
        raw, status, final = e.read(), e.code, url
    except (OSError, ValueError):
        return 0, url, None
    try:
        return status, final, json.loads(raw)
    except ValueError:
        return status, final, raw.decode(errors="replace")


def wait(what, test, timeout):
    """test() until it gives something true, or None after timeout seconds."""
    end = time.time() + timeout
    while time.time() < end:
        got = test()
        if got:
            return got
        time.sleep(3)
    print(f"    … gave up waiting for {what} after {timeout} s")
    return None


def clone(folder):
    """The sources as a clone gives them: what git keeps, uncommitted changes included,
    nothing it ignores (no .env, no library, no config)."""
    listed = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], cwd=ROOT,
                            check=True, capture_output=True).stdout.decode().split("\0")
    for name in filter(None, listed):
        if (ROOT / name).is_file():
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / name, folder / name)


class Install:
    """One install: a folder with the compose file (and a .env if asked), up and down."""

    def __init__(self, name, env=None, library="./manga"):
        WORK.mkdir(parents=True, exist_ok=True)
        self.dir = Path(tempfile.mkdtemp(prefix=f"{name}-", dir=WORK))
        self.project = "ohara-test-" + re.sub(r"[^a-z0-9]", "", self.dir.name.lower())
        clone(self.dir)
        self.ports = {k: free_port() for k in ("OHARA_PORT", "PROWLARR_PORT", "TRANSMISSION_PORT", "TORRENT_PORT")}
        self.env = {**self.ports, "MANGA_DIR": library, **(env or {})}
        self.library = (self.dir / library).resolve() if not library.startswith("/") else Path(library)
        self.results = []

    def compose(self, *args, check=True):
        env = {**os.environ, **{k: str(v) for k, v in self.env.items()}, "COMPOSE_PROJECT_NAME": self.project}
        return subprocess.run(["docker", "compose", *args], cwd=self.dir, env=env, check=check, capture_output=True, text=True)

    def write_env(self, values):
        (self.dir / ".env").write_text("".join(f"{k}={v}\n" for k, v in values.items()))

    @property
    def ohara(self):
        return f"http://localhost:{self.ports['OHARA_PORT']}"

    @property
    def prowlarr(self):
        return f"http://localhost:{self.ports['PROWLARR_PORT']}"

    def prowlarr_key(self):
        try:
            return re.search(r"<ApiKey>([^<]+)</ApiKey>", (self.dir / "config/prowlarr/config.xml").read_text()).group(1)
        except (OSError, AttributeError):
            return None

    def prowlarr_api(self, path):
        return ask(self.prowlarr + path, headers={"X-Api-Key": self.prowlarr_key() or ""})[2]

    def container(self, service):
        return self.compose("ps", "-q", service).stdout.strip()

    def inspect(self, service, fmt):
        return subprocess.run(["docker", "inspect", "-f", fmt, self.container(service)], capture_output=True, text=True).stdout.strip()

    def check(self, what, ok, detail="", soft=False):
        """A soft check depends on the sites of the day, not on Ohara: said, never failed."""
        if not soft:
            self.results.append((what, bool(ok), detail))
        mark = "✓" if ok else "⚠" if soft else "✗"
        print(f"  {mark} {what}" + (f"  ({detail})" if detail and not ok else ""))
        return ok

    def logs(self):
        return self.compose("logs", "--no-color", "--tail", "40", check=False).stdout

    def down(self):
        self.compose("down", "-v", "--remove-orphans", "--rmi", "local", check=False)
        # what the containers wrote may belong to another user: removed from a container
        subprocess.run(["docker", "run", "--rm", "-v", f"{self.dir}:/x", "alpine", "sh", "-c", "rm -rf /x/* /x/.[!.]*"],
                       capture_output=True)
        shutil.rmtree(self.dir, ignore_errors=True)


# ---------- the checks every install must pass ----------

def comes_up(inst):
    up = inst.compose("up", "-d", check=False)
    if not inst.check("docker compose up", up.returncode == 0, up.stderr.strip()[-400:]):
        return False
    ping = wait("Ohara", lambda: ask(inst.ohara + "/api/ping")[0] == 200, 120)
    return inst.check("Ohara answers", ping, inst.logs()[-800:])


def is_healthy(inst):
    def healthy():  # and Nami done with Prowlarr
        status, _, h = ask(inst.ohara + "/api/health", timeout=60)
        return h if status == 200 and isinstance(h, dict) and h.get("ok") and h.get("charted") else None
    h = wait("every installation check", healthy, 240)
    if not h:
        h = ask(inst.ohara + "/api/health", timeout=60)[2]
    for c in (h or {}).get("checks", []):
        inst.check(f"installation: {c['what']}", c["ok"], f"{c['why']}: {c['detail']}", soft=c.get("advice"))
    if not h:
        inst.check("installation answers", False, inst.logs()[-800:])
    restarts = inst.inspect("ohara", "{{.RestartCount}}")
    inst.check("Ohara never restarted", restarts == "0", f"{restarts} restarts\n{inst.logs()[-800:]}")
    inst.check("Ohara's healthcheck", wait("Docker's healthcheck", lambda: inst.inspect("ohara", "{{.State.Health.Status}}") == "healthy", 90),
               inst.inspect("ohara", "{{json .State.Health}}")[-400:])


def prowlarr_is_set_up(inst):
    indexers = [i["name"] for i in inst.prowlarr_api("/api/v1/indexer") or []]
    inst.check("Prowlarr has Nyaa and Knaben", {"Nyaa.si", "Knaben"} <= set(indexers), f"has {indexers}")
    proxies = [p["implementation"] for p in inst.prowlarr_api("/api/v1/indexerProxy") or []]
    inst.check("Prowlarr goes through FlareSolverr", "FlareSolverr" in proxies, f"proxies {proxies}")
    host = inst.prowlarr_api("/api/v1/config/host") or {}
    inst.check("Prowlarr has a login", host.get("authenticationMethod") == "forms", host.get("authenticationMethod"))
    login = ask(inst.ohara + "/api/prowlarr/login")[2] or {}
    inst.check("the settings show Prowlarr's login", login.get("username") == host.get("username"), str(login))
    inst.check("that login opens Prowlarr", prowlarr_lets_in(inst, login), "")
    return indexers


def prowlarr_lets_in(inst, login):
    """Prowlarr's login page, filled with what the settings show, then its pages."""
    import http.cookiejar
    import urllib.parse
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    form = urllib.parse.urlencode({"username": login.get("username", ""), "password": login.get("password", ""), "rememberMe": "on"}).encode()
    try:
        opener.open(inst.prowlarr + "/login", data=form, timeout=10)
        return b"apiKey" in opener.open(inst.prowlarr + "/initialize.json", timeout=10).read()
    except OSError:
        return False


def library_is_ohara_s(inst):
    state = inst.library / ".ohara" / "state.json"
    inst.check("the library keeps Ohara's state", wait("state.json", state.exists, 30), str(state))
    if sys.platform == "linux":  # a Mac's Docker shows its own owners for the host's folders
        owner = inst.compose("exec", "-T", "ohara", "stat", "-c", "%u:%g", "/manga/.incoming", check=False).stdout.strip()
        inst.check(".incoming belongs to PUID:PGID", owner == f"{inst.env.get('PUID', 1000)}:{inst.env.get('PGID', 1000)}", owner)
    uid = inst.compose("exec", "-T", "ohara", "sh", "-c", 'stat -c %u /proc/$(pgrep -f "^python -u ohara.py")', check=False).stdout.strip()
    inst.check("Ohara runs as PUID, not root", uid == str(inst.env.get("PUID", 1000)), uid)


def settings_manage_indexers(inst):
    status, _, catalog = ask(inst.ohara + "/api/prowlarr/catalog", timeout=120)
    inst.check("the settings list Prowlarr's catalog", status == 200 and len(catalog) > 100, f"{status}")
    status, _, form = ask(inst.ohara + "/api/prowlarr/form?name=yggreborn-api", timeout=60)
    inst.check("a site's form asks for its passkey", status == 200 and "passkey" in [f["name"] for f in form["fields"]], str(form)[:200])
    status, _, said = ask(inst.ohara + "/api/prowlarr/add", {"name": "yggreborn-api", "values": {"passkey": "wrong"}}, timeout=120)
    inst.check("a site Prowlarr refuses says why", status == 400 and said.get("error"), f"{status} {said}")
    status, _, left = ask(inst.ohara + "/api/prowlarr/remove", {"name": "Knaben"}, timeout=60)
    inst.check("an indexer is removed from the settings", status == 200 and "Knaben" not in [i["name"] for i in left], f"{status} {left}")
    status, _, back = ask(inst.ohara + "/api/prowlarr/add", {"name": "knaben", "values": {}}, timeout=120)
    chosen = {i["name"]: i["chosen"] for i in back} if status == 200 else {}
    inst.check("an indexer is added from the settings, ticked", chosen.get("Knaben"), f"{status} {back}")


DEBIAN = "https://cdimage.debian.org/debian-cd/current/amd64/bt-cd/"


def downloads_into_library(inst):
    """A real download (Debian's installer, shared by many, legal) must be written in
    the library's .incoming folder: Transmission seeing the seeders is not enough (with
    linuxserver's own incomplete folder, every download stopped at its first piece)."""
    listing = ask(DEBIAN)[2] or ""
    name = re.search(r'href="([^"]*netinst\.iso\.torrent)"', listing if isinstance(listing, str) else "")
    if not inst.check("Debian's torrent is found", name, "cdimage.debian.org", soft=True):
        return
    remote = ["exec", "-T", "transmission", "transmission-remote"]
    inst.compose(*remote, "-a", DEBIAN + name.group(1), "-w", "/data/manga/.incoming/download-test", check=False)
    folder = inst.library / ".incoming" / "download-test"

    def written():
        return sum(f.stat().st_size for f in folder.rglob("*") if f.is_file()) if folder.exists() else 0
    got = wait("a download written in the library", lambda: written() > 1_000_000, 180)
    info = inst.compose(*remote, "-t", "all", "-i", check=False).stdout
    received = re.search(r"Downloaded: (\S+ \S+)", info)
    came = received and not received.group(1).startswith("None")
    if came:
        inst.check("a download is written in the library", got, re.sub(r"\s+", " ", info)[-400:])
    else:
        inst.check("a download comes in today", False, "no data from the swarm", soft=True)
    inst.compose(*remote, "-t", "all", "-rad", check=False)


def searches(inst):
    status, _, found = ask(inst.ohara + "/api/search?q=naruto", timeout=200)
    inst.check("a search answers", status == 200, f"{status} {str(found)[:200]}")
    inst.check("the search finds releases today", found, "the sites found nothing", soft=True)


def survives_a_restart(inst, before):
    inst.compose("restart")
    wait("Ohara after a restart", lambda: ask(inst.ohara + "/api/ping")[0] == 200, 120)
    time.sleep(5)
    after = [i["name"] for i in inst.prowlarr_api("/api/v1/indexer") or []]
    inst.check("a restart adds nothing twice", sorted(after) == sorted(before), f"{before} → {after}")
    status, _, h = ask(inst.ohara + "/api/health", timeout=60)
    inst.check("healthy after a restart", status == 200 and h.get("ok"), str(h)[:300])


# ---------- the scenarios ----------

def fresh(inst):
    """A clone and nothing else: no .env, no library folder (Docker makes it, for root on Linux)."""
    if comes_up(inst):
        is_healthy(inst)
        indexers = prowlarr_is_set_up(inst)
        library_is_ohara_s(inst)
        settings_manage_indexers(inst)
        searches(inst)
        downloads_into_library(inst)
        survives_a_restart(inst, [i["name"] for i in inst.prowlarr_api("/api/v1/indexer") or []] or indexers)


def own_user(inst):
    """A .env with the user's own ids (as `id` says on a Mac: 501 and 20) and a library
    folder elsewhere, not made yet."""
    inst.env.update(PUID=os.getuid(), PGID=os.getgid())
    inst.write_env({"PUID": os.getuid(), "PGID": os.getgid(), "TZ": "Europe/Paris"})
    if comes_up(inst):
        is_healthy(inst)
        library_is_ohara_s(inst)


def library_of_root(inst):
    """A library folder already there, belonging to root (made by sudo, or by Docker)."""
    inst.library.mkdir(parents=True, exist_ok=True)
    subprocess.run(["docker", "run", "--rm", "-v", f"{inst.library}:/m", "alpine", "chown", "0:0", "/m"], check=True, capture_output=True)
    if comes_up(inst):
        is_healthy(inst)
        library_is_ohara_s(inst)


def run_as_user(inst):
    """Ohara given a user by the compose file (`user:`, as older installs and the Pi's
    have it), with its library already there and that user's: it runs as that user,
    without making nor handing over anything. (A library Docker makes for root cannot
    be taken back by a user: the Installation then says it is not writable.)"""
    (inst.dir / "docker-compose.override.yml").write_text('services:\n  ohara:\n    user: "1000:1000"\n')
    inst.library.mkdir(parents=True, exist_ok=True)
    subprocess.run(["docker", "run", "--rm", "-v", f"{inst.library}:/m", "alpine", "chown", "1000:1000", "/m"], check=True, capture_output=True)
    if comes_up(inst):
        is_healthy(inst)
        library_is_ohara_s(inst)


SCENARIOS = {"fresh": (fresh, {}, "./manga"), "own-user": (own_user, {}, "./elsewhere/library"),
             "library-of-root": (library_of_root, {}, "./manga"), "run-as-user": (run_as_user, {}, "./manga")}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scenarios", nargs="*", choices=[[], *SCENARIOS], default=[])
    parser.add_argument("--keep", action="store_true", help="leave the installs running")
    args = parser.parse_args()
    failed = []
    for name in args.scenarios or SCENARIOS:
        run, env, library = SCENARIOS[name]
        print(f"\n{name}: {run.__doc__.strip()}")
        inst = Install(name, env, library)
        try:
            run(inst)
        finally:
            if args.keep:
                print(f"  left running in {inst.dir}: Ohara at {inst.ohara}, Prowlarr at {inst.prowlarr}")
            else:
                inst.down()
        failed += [f"{name}: {what}" for what, ok, _ in inst.results if not ok]
    print("\n" + ("All good." if not failed else "Failed:\n  " + "\n  ".join(failed)))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
