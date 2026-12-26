# Ohara

A manga library for a home server, made to read the volumes you own anywhere, on the
computer or the phone, without wearing out the paper ones. Type a title: Ohara finds
the volumes through your [Prowlarr](https://prowlarr.com/) indexers, picks the best
release, downloads it with [Transmission](https://transmissionbt.com/), files every
volume in its series' folder and lets you read it in the browser. Follow a series and
it fetches the missing volumes, then the new ones as they come out.

Named after the island of scholars in *One Piece*, whose library stood around the
Tree of Knowledge.

## What it does

- **Inside the Tree of Knowledge.** The library is the round wall of a hollow trunk,
  drawn in 3D around you: one bay per series with its carved plaque, the volumes on
  the shelves by their spines, the missing ones as empty places. Turn it by dragging,
  with the wheel, the arrow keys or the buttons on the sides; light falls from the
  canopy on the bay in front, lanterns hang on the posts, dust floats in the light.
- **Spines and decor.** Scans hardly ever hold a volume's real spine, and no public
  database has them, so Robin, Ohara's librarian, reads the cover of each volume
  that comes in: the colour of its left edge (where a cover meets its spine), its
  main and accent colours, and the liveliest square of the illustration for the top
  of the spine. Three styles of spines in the settings: *Comme le tome* (from the
  cover), *Reliure d'Ohara* (leather in the series' colour, gilt bands) and *Sobre*.
  Each series' bays wear its AniList banner on their back wall; a colour edition ("One
  Piece en couleurs") takes the banner, cover and chapters of the series it colours,
  and only ever takes colour releases, as the original only ever takes the others. A long series takes
  as many bays as its volumes need; small ones (a shelf's worth) share a bay, each on
  its own shelf under a small plaque. A tome kept in several formats (an EPUB and a
  PDF) stands once, and counts once. The contents (≡) list every series A to Z and
  turn the rotunda to it.
- **Ambient music.** Brook, Ohara's musician, finds the soundtrack of each series that
  comes in among the indexers' audio releases (its title must name the series, under
  any of its AniList names, and say OST or soundtrack; with seeders, MP3 over FLAC,
  a sensible size), downloads it and files it by album in `.ost/<Series>/`, archives
  opened. In the reader, a ♪ pill opens the player: the ambiences of the series being
  read (your own ones, its albums, everything shuffled), the track playing with its
  controls (repeat, volume), and its tracks, each one ready to go into one of your
  ambiences (Fight, Calm…). The music goes on from one volume to the next, starts
  again where you left it, and the phone's lock screen controls it. Brook can be
  switched off in the settings; a series' sheet says what he did and lets you pick
  another soundtrack. Your own music files can go in `.ost/<Series>/<Album>/` too.
  Titles and albums in Japanese, Chinese or Korean are shown translated into the
  interface's language, the original after them in brackets: Google Translate's free
  endpoint (no key, only the titles are sent) translates each once, in the
  background, and Ohara keeps them in `.ohara/translations.json`.
- **Where you are.** A volume read wears a gilt tick on its spine, one started a
  ribbon; a plaque says how much of its series is read. A series' sheet says how many
  volumes are read, started and still to read, with *Tout marquer comme lu* and *Tout
  marquer comme non lu* (touched twice), and each volume's ⋯ menu marks it read, reads up
  to it (handy for a series already read on paper) or puts it back to unread. On the
  shelves, touching a volume pins a card under the lectern: read it, mark it read (or
  back to unread), or open its series' sheet; touching it again opens it. The card
  says which chapters the volume holds, read from the English Wikipedia's lists of
  chapters for the series that have one.
- **Who reads.** Several people can share one Ohara: the volumes, the music and the
  settings are everyone's, but each reader keeps their own place in every volume, their
  volumes read, their ribbons and their lectern. As soon as there are two readers, a
  browser that does not know who it is asks *Qui lit ?* (a name to touch, or a new
  one); the answer is kept in that browser for years, and the badge in the header
  switches reader. The settings add, rename and forget readers (touched twice). No
  passwords: it is a household's library, not a safe. A library read by one person
  never asks; the reading kept before readers existed is the first reader's.
- **The back of the shelves.** A series' bays wear its AniList banner by default; its
  sheet lets you put its AniList cover there instead, bare wood, a volume's cover (from
  that volume's ⋯ menu), or an image of its own: sent from the phone or the computer,
  or fetched from a link. Ohara keeps that image itself, in `.ohara/decors`.
- **The lectern.** The volume you are reading (or the next one, once it is finished) lies open in the middle of the rotunda (its ✕ puts it away, the 📖 in the corner or reading another volume brings it back; its red ribbon can be taken off in the settings),
  at your page, a ribbon in it: touch it to carry on. Other volumes you started keep
  a ribbon hanging from their spine. The rotunda opens facing the series being read.
- **The lantern.** Downloads under way light the lantern in the header, the more the
  further they have come; it opens on a parchment with each one. Off when idle.
- **One result per series.** Search from the header: the releases an indexer returns
  are grouped by series, whatever each one calls it ("Frieren", "Sousou no Frieren"),
  on a librarian's index card with the cover, status and number of volumes from
  [AniList](https://anilist.co). The best release is picked for you (French first,
  then one that has seeders, then the most volumes) and said in one sentence:
  *Tomes 1 à 14 en français, 3,6 Go, téléchargement rapide*. Ohara asks the indexers
  for their *Books* category and drops videos, music, games and adult releases.
- **The whole series.** A series' sheet says which volumes are missing and fetches
  them: the cheapest releases per missing volume (a fixed price per torrent favours
  packs, slow torrents cost more, colour editions count as another series), then
  drops the packs a bigger one made useless. A followed series is kept complete, at
  once and every 12 hours.
- **Webtoons.** A webtoon comes by chapters (`Ashtarte c001.cbz`), hardly ever in
  French: its chapters are named as chapters, and a switch on its sheet (*Webtoon*,
  turned on by itself when its files are chapters or a webtoon's pack is taken)
  follows it by chapters, in English too, up to AniList's count of chapters: the
  packs saying the most missing chapters first; for packs that say no chapters
  (*S1-2*), only one bigger than the last taken, as when a pack is uploaded again
  with more chapters.
- **Filing.** When a download is done, the volumes go to `<library>/<Series>/` by hard
  link, or by copy where the disk has none, and the torrent goes on seeding. How long
  is Transmission's call, not Ohara's: once Transmission stops it at its seed limit
  (its ratio, set once for every app), Ohara removes it with its copy. A torrent
  paused by hand stays. Volumes already there are left out of a pack.
  `.zip` becomes `.cbz`, `.cbr`/`.cb7` are converted with 7-Zip, a release of plain
  images becomes one `.cbz` per folder. PDF and EPUB open in the browser's viewer.
- **Reading.** A click on the right half turns to the next page, on the left half
  back, as a hint fading in and out says when a volume opens. Two pages of a manga
  are laid as in the book, the first on the right (a webtoon's the other way). One
  page or two side by side, fitted to the height or the width. A double page kept as
  one wide image (as in some colour editions) is shown alone, and the pages before it
  paired so it opens a spread, as in the book; which pages are wide is read once per
  volume and kept in `.ohara/shapes`; the page reached is saved on the server, so
  another device picks it up. Pages come at the width of the screen, in WebP, made
  from the page you are at as soon as a volume opens, and kept in `.ohara/pages` (for
  the last 12 volumes opened) and in memory for the volumes being read, as the
  library's disk is slow when busy. The reader then fetches the whole volume in the
  background and keeps it in memory, so turning a page does not wait on the network;
  near the end, the next volume gets ready. A page shows only once it is whole, the
  one before stays until then.
- **Eyecatches.** Between two volumes, as between the two halves of an episode of the
  anime, an eyecatch plays while the next volume opens: a short video or an animated
  drawing (SVG) put in `.ohara/eyecatches/<Series>/`, each in turn, a click cutting it
  short; a series' sheet shows them all. A series without its own takes the generic
  ones put in `.ohara/eyecatches/` itself, or else Ohara's own three drawings (a book
  turning its pages, the Tree of Knowledge growing, a lantern lighting up).
- **Adding volumes by hand.** Drop files (CBZ, ZIP, CBR, CB7, PDF, EPUB) or folders on
  the library, or choose them from the ＋ in the header or *Ajouter des tomes* on a
  series' sheet. Each lot (the loose files, and each folder) goes into one of the
  library's series, guessed from its names, or into a new one you name, so a folder per
  series adds several at once; dropped on a series' bay or its sheet, they go to that
  series. They are filed as a download is (`.zip` becomes `.cbz`, `.cbr` is converted).
- **Taking volumes out.** A volume's ⋯ menu deletes it, and *Supprimer la série* at the
  bottom of its sheet deletes a whole series: its files, its music, its own decor
  image, its downloads under way and where everyone was in it (both touched twice;
  the files are gone for good). A volume of a followed series comes back with the
  next look for missing tomes, which the menu says; the eyecatches put by hand stay.
- **Franky, the shipwright.** In the background, one volume after the other, Franky
  remakes each `.cbz`'s pages in WebP at quality 85, at their own size: the difference
  does not show, the room saved does (about 40 % on a black and white series). A few
  pages tried first tell whether a volume is worth it; a series already well squeezed
  is left as it is. The new volume is written under a hidden name, checked, and only
  then replaces the original, which is gone. As he replaces your files, Franky is off
  until you switch him on in the settings, which then say how far he has gone. The
  volumes being read wait.
- **Chopper, the doctor.** Chopper examines the library and says what ails it under
  the 🩺 in the header (and on each series' sheet): a tome kept twice, a file Ohara
  cannot read, a folder named after its author, a download that never starts… Each
  ailment comes with remedies to choose from, or can be set aside for good; nothing
  is changed without your choice, and a remedy that renames or deletes files asks to
  be touched twice. Renaming a volume or a series keeps where you are in it. Each
  family of examinations is a file of its own, `ailments_*.py`.
- **Kept safe.** Once a day, the state (where you are in each volume, every choice
  made) is copied to `.ohara/backups`, the last 7 days kept. A download that never
  comes can be given up for another release of the same tomes, from the lantern
  (*Une autre version*) or from Chopper; Ohara remembers the one given up on, and one
  cancelled, and does not take it again.
- **On Discord.** With a channel's webhook, pasted in the settings (a test message is
  posted at once) or set in `OHARA_DISCORD_WEBHOOK`, the Den Den
  Mushi says there when tomes come in (« 3 tomes de Naruto arrivés : T12 à T14 », with
  the cover and a link) and when following a series sends for new ones. The tomes that
  come in can also be told to a phone notifier, as JSON posted to `OHARA_NOTIFY_URL`.
- **French or English.** The flag in the header switches the interface; the choice
  is kept in the browser.
- **Settings.** Where to search: Prowlarr's indexers, each with its state (failing,
  off in Prowlarr, no Books category), ticked or not, and a link to add one in
  Prowlarr.

## Run it

Ohara does not search nor download by itself: it leans on three other programs,
each in its own container.

- [Prowlarr](https://prowlarr.com/) searches the torrent sites, its *indexers*.
- [FlareSolverr](https://github.com/FlareSolverr/FlareSolverr) gets Prowlarr past the
  sites behind Cloudflare, as YggReborn is.
- [Transmission](https://transmissionbt.com/) downloads the torrents.

All you need is [Docker](https://docs.docker.com/get-docker/) (Docker Desktop,
OrbStack or colima on a Mac): `docker-compose.yml` brings the three along, and builds
Ohara's image from the sources, on your machine (Intel or ARM alike).

### From nothing

1. Get Ohara and start it (the first start builds the image, a few minutes):

   ```bash
   git clone https://github.com/L00rdD/ohara.git
   cd ohara
   docker compose up -d
   ```

2. Open Ohara at `http://localhost:8585` (or `http://<host>:8585`). That is all: on
   its first start Ohara sets Prowlarr up itself (a login, FlareSolverr, and Nyaa.si
   and Knaben, two public sites that need no account), reads Prowlarr's API key from
   its configuration, and Transmission already sees the library.

The library goes in `./manga`. A `.env` file next to the compose file changes what
differs on your machine (see `.env.example`): `MANGA_DIR` for another folder,
`PUID`/`PGID` for its owner (`id -u`, `id -g`), and the ports when one is already
taken (`OHARA_PORT`, `PROWLARR_PORT`, `TRANSMISSION_PORT`, `TORRENT_PORT`).

**Where to search.** The settings (⚙) list Prowlarr's indexers, tick those Ohara
searches, and *Add an indexer* picks a site from Prowlarr's whole catalog, with the
form it asks for (a passkey for YggReborn, the French one, with an account on the
site); Prowlarr tries the site first and says why when it refuses it. Each indexer
added from there goes through FlareSolverr when a site is behind Cloudflare. Prowlarr
itself is a link away, its login (made by Ohara) written beside it.

**When something is wrong.** The settings' *Installation* checks what Ohara needs:
the library folder it must write in, Prowlarr and its indexers, and Transmission
seeing the library's `.incoming` folder (a folder is made there and Transmission asked
about it). Each failure says what to change. The same checks are at `/api/health`,
and in the log at start (`docker compose logs ohara`).

**Downloads that see seeders but never come.** Two causes, both said by the
*Installation*:
- Transmission must be able to write a download under way. linuxserver's image keeps
  those in `/downloads/incomplete`, which this compose file does not give it: every
  download would stop at its first piece. Ohara turns that folder off when it starts
  (the downloads then go straight to the library's `.incoming`) and starts its own
  downloads again.
- Others must be able to reach Transmission. With its port closed from the internet,
  Transmission can only download from sources whose own port is open, and a manga few
  people share may never start. *Sharing* (⚠) then asks to forward the port (51413,
  or `TORRENT_PORT`, TCP and UDP) from the router to this machine. Docker cannot do it
  by itself (UPnP does not cross Docker's network, nor a Mac's Docker machine).

After a `git pull`, `docker compose up -d --build` builds the image again.

### With your own Prowlarr and Transmission

1. Copy `docker-compose.existing.yml`, set `OHARA_PROWLARR_KEY` (Prowlarr → Settings
   → General → API Key), the library folder and the network Prowlarr and Transmission
   are on.
2. Transmission must see the library's `.incoming` folder: mount the same disk in
   both containers and set `OHARA_TRANSMISSION_DIR` to the path Transmission uses.
   This is the step most often missed: when it is wrong, downloads finish but never
   reach the library.
3. `docker compose -f docker-compose.existing.yml up -d`, then open
   `http://<host>:8585`; its settings' *Installation* says whether Ohara reaches both,
   and whether Transmission sees the library.

On a Prowlarr nobody has set up yet (no login made), Ohara sets it up as from
nothing; one already set up is left as it is, and `OHARA_PROWLARR_SETUP=0` leaves it
alone in any case.

| Variable | Default | |
| :--- | :--- | :--- |
| `OHARA_PROWLARR_URL` | `http://prowlarr:9696` | |
| `OHARA_PROWLARR_KEY` | | Prowlarr's API key. Without it, Ohara reads it from `OHARA_PROWLARR_CONFIG`. |
| `OHARA_PROWLARR_CONFIG` | `/config/prowlarr/config.xml` | Prowlarr's `config.xml`, mounted read-only, if you prefer that to the key. |
| `OHARA_INDEXERS` | `YggReborn,Nyaa.si,Knaben` | The Prowlarr indexers to search until some are ticked in the settings. Names are compared without case or Prowlarr's suffix: `YggReborn` is also `YggReborn (API)`. |
| `OHARA_TRANSMISSION_URL` | `http://transmission:9091/transmission/rpc` | |
| `OHARA_TRANSMISSION_USER`, `OHARA_TRANSMISSION_PASSWORD` | | When Transmission asks for a login. |
| `OHARA_TRANSMISSION_DIR` | `/data/manga/.incoming` | The library's `.incoming` folder as Transmission sees it. |
| `OHARA_MANGA` | `/manga` | The library inside the container. |
| `OHARA_FOLLOW_HOURS` | `12` | How often followed series are completed. |
| `OHARA_DISCORD_WEBHOOK` | | A Discord channel's webhook URL: Ohara says there when tomes come in and when following a series finds new ones. Without it, nothing is said. |
| `OHARA_URL` | | The address Ohara is reached at (`http://<host>:8585`), for the links of its Discord messages. |
| `OHARA_DISCORD_LANG` | `fr` | `en` for Discord messages in English. |
| `OHARA_DISCORD_NAME` | | The name its messages are signed with; without it, the name and picture given to the webhook in Discord. |
| `OHARA_NOTIFY_URL` | | An address Ohara also POSTs to when tomes come in, for a service that tells phones: JSON `{"title": "2 tomes de One Piece arrivés", "body": "T3 et T7", "url": "<OHARA_URL>/#One%20Piece"}` (`url` only when Ohara's address is known), in the language of `OHARA_DISCORD_LANG`. Works with or without Discord. |
| `OHARA_PORT` | `8585` | |
| `OHARA_PROWLARR_SETUP` | `1` | `0`: Ohara never sets Prowlarr up, even a fresh one. |
| `OHARA_FLARESOLVERR_URL` | `http://flaresolverr:8191/` | FlareSolverr as Prowlarr sees it, given to a fresh Prowlarr. |
| `OHARA_PROWLARR_PORT` | `9696` | The port Prowlarr is opened at from a browser, for the settings' link. |
| `PUID`, `PGID` | `1000` | The owner of the library: Ohara runs as them, and gives them the library's folders when Docker made them for root. |

Ohara fetches each `.torrent` itself and hands it to Transmission, so it works when
Transmission sits behind a VPN that cannot reach Prowlarr.

## The library

```text
manga/
├── Frieren/
│   ├── Frieren T01.cbz
│   └── …
├── .ost/           the music of each series, by album
├── .incoming/      downloads under way
└── .ohara/         state.json (downloads, reading progress, followed series,
                    AniList answers, each reader's progress) and the covers made
                    from the volumes
```

Volumes you already have can go straight into a series folder: Ohara reads the volume
number in the file name (`T05`, `Tome 5`, `v05`, `Vol. 5`).

## API

`GET /api/status.json` (CORS open) gives the number of series and volumes, the new
volumes, the downloads under way and the volume being read (by the only reader, or the
one its `ohara-reader` cookie names), for a dashboard card.
The page itself uses `/api/search`, `/api/library`, `/api/grab`, `/api/complete`,
`/api/follow`, `/api/pages`, `/api/page`, `/api/cover`, `/api/file`,
`/api/progress`, `/api/read`, `/api/readers`, `/api/add` (a volume sent by hand, its
bytes as the body), `/api/shelf`, `/api/cancel`, and `/api/prowlarr/*` (the
settings' indexers); `/api/health` says what is wrong with the installation, and
`/api/ping` that Ohara answers (Docker's healthcheck). Those about reading
answer 401 when, among several readers, the `ohara-reader` cookie names none.

## Development

Python 3 with only the standard library, plus Pillow for the covers and
[Franky](https://github.com/L00rdD/franky) (volumes rebuilt lighter, shared with other projects); plain HTML, CSS
and JavaScript for the pages: `i18n.js` (the words in French and English),
`words.js` (what is said and shown, decided from the data), `rotunda.js` (the
rotunda's geometry and what each bay holds), `library.js` (the page),
`robin.py` (what a spine needs, read from a cover), `chapters.py` (the chapters of each volume, from Wikipedia), `chopper.py` and
`ailments_*.py` (what ails the library, and the remedies), `den_den.py` (Discord),
`nami.py` and `nami.js` (Prowlarr set up on a fresh install, and its indexers from the
settings), `brook.py` (which soundtrack,
and the titles of its tracks), `ui.js`, `search.js` and `settings.js` (the drawer of
the search and the settings), `music.js` and `player.js` (the reader's music), `sheet.js` (a series' sheet),
`adding.js` (volumes added by hand), `eyecatch.js` (the eyecatches, Ohara's own in
`web/eyecatches/`), `reader.js` (the reader).

```bash
python3 -m unittest discover -p 'test_*.py'  # the server, without Prowlarr, Transmission or a socket
node --test tests/                           # words.js, rotunda.js, reader.js
python3 tests/install.py                     # Ohara installed from nothing with Docker, for real
OHARA_MANGA=/tmp/manga python3 ohara.py
```

`tests/install.py` installs Ohara as someone who has only Docker would, in a new
folder each time, from a copy of the sources as a clone gives them: with nothing
else, with a `.env` of one's own ids and a library elsewhere, with a library folder
belonging to root, and with a `user:` set in the compose file. Each install must come up, pass every check of the settings' *Installation*,
have Prowlarr set up, search, add and remove an indexer from the settings, and come
back from a restart unchanged. GitHub runs it (`install.yml`) when what the
installation is made of changes (Dockerfile, compose files, `nami.py`…), and by hand
from Actions; the tests run on every push.

## Credits

- Series facts and covers: [AniList](https://anilist.co)'s public API.
- Titles in [Cormorant Garamond](https://github.com/CatharsisFonts/Cormorant), under
  the SIL Open Font License (`web/fonts/OFL-cormorant-garamond.txt`).

Ohara downloads what your indexers offer. Download only what you have the right to.

## License

MIT
