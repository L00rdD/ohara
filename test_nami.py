"""Tests of nami.py, against a Prowlarr kept in memory: python3 -m unittest test_nami.py"""

import copy
import unittest

import nami

SCHEMA = [
    {"name": "Nyaa.si", "definitionName": "nyaasi", "privacy": "public", "language": "en-US", "description": "Anime",
     "appProfileId": 0, "priority": 25, "indexerUrls": ["https://nyaa.si/"],
     "capabilities": {"categories": [{"id": 7030}]},
     "fields": [{"name": "definitionFile", "value": "nyaasi"}, {"name": "baseUrl", "type": "select"},
                {"name": "baseSettings.queryLimit", "type": "number", "advanced": True},
                {"name": "filter-id", "label": "Filter", "type": "select", "value": 0,
                 "selectOptions": [{"value": 0, "name": "No filter", "order": 0}, {"value": 2, "name": "Trusted only", "order": 0}]}]},
    {"name": "Knaben", "definitionName": "Knaben", "privacy": "public", "language": "en-US",
     "capabilities": {"categories": [{"id": 7000}, {"id": 2000}]}, "fields": []},
    {"name": "YggReborn (API)", "definitionName": "yggreborn-api", "privacy": "private", "language": "fr-FR",
     "capabilities": {"categories": [{"id": 7000}]},
     "fields": [{"name": "passkey", "label": "PassKey", "type": "textbox"},
                {"name": "info_key", "label": "About", "type": "info",
                 "value": 'See the <a href="https://ygg.example/guide" target="_blank">guide</a> &amp; scroll.'}]},
    {"name": "Torrent9", "definitionName": "torrent9", "privacy": "public", "language": "fr-FR",
     "capabilities": {"categories": [{"id": 2000}]}, "fields": []},
    {"name": "Captcha Site", "definitionName": "captcha", "privacy": "private", "language": "en-US",
     "fields": [{"name": "captcha", "type": "cardigannCaptcha"}, {"name": "username", "type": "textbox"}]},
]
FLARESOLVERR_SCHEMA = [{"implementation": "Http", "fields": []},
                       {"implementation": "FlareSolverr", "fields": [{"name": "host", "value": "http://localhost:8191/"},
                                                                     {"name": "requestTimeout", "value": 60}]}]


class FakeProwlarr:
    """The parts of Prowlarr's API Nami uses, kept in memory."""

    def __init__(self, auth="none", indexers=(), proxies=(), tags=(), refuse=()):
        self.host = {"authenticationMethod": auth, "authenticationRequired": "enabled", "username": "", "password": "", "port": 9696}
        self.indexers = [dict(i) for i in indexers]
        self.proxies = list(proxies)
        self.tags = list(tags)
        self.refuse = set(refuse)  # names (indexers or proxies) Prowlarr refuses to add
        self.asked = []

    def __call__(self, method, path, body=None):
        self.asked.append((method, path))
        return getattr(self, method.lower())(path, copy.deepcopy(body))

    def get(self, path, _):
        return copy.deepcopy({"/api/v1/config/host": self.host, "/api/v1/indexer": self.indexers, "/api/v1/indexerProxy": self.proxies,
                              "/api/v1/tag": self.tags, "/api/v1/indexer/schema": SCHEMA,
                              "/api/v1/indexerProxy/schema": FLARESOLVERR_SCHEMA}[path])

    def put(self, path, body):
        assert path == "/api/v1/config/host"
        self.host = body

    def post(self, path, body):
        if body.get("name") in self.refuse:
            raise nami.Refused("Unable to connect to indexer")
        made = dict(body, id=100 + len(self.indexers) + len(self.proxies) + len(self.tags))
        {"/api/v1/tag": self.tags, "/api/v1/indexer": self.indexers, "/api/v1/indexerProxy": self.proxies}[path].append(made)
        return made

    def delete(self, path, _):
        iid = int(path.rsplit("/", 1)[1])
        self.indexers = [i for i in self.indexers if i["id"] != iid]


class Chart(unittest.TestCase):
    def test_a_fresh_prowlarr_is_set_up(self):
        p = FakeProwlarr()
        kept = []
        done, login = nami.chart(p, "http://flaresolverr:8191/", keep_login=kept.append)
        self.assertEqual(done, ["login", "flaresolverr", "nyaasi", "knaben"])
        self.assertEqual(kept, [login])
        self.assertEqual(p.host["authenticationMethod"], "forms")
        self.assertEqual(p.host["authenticationRequired"], "enabled")
        self.assertEqual(login, {"username": "ohara", "password": p.host["password"]})
        self.assertEqual(p.host["username"], "ohara")
        self.assertEqual(p.host["password"], p.host["passwordConfirmation"])
        self.assertGreaterEqual(len(p.host["password"]), 16)
        self.assertEqual(p.host["port"], 9696)  # the rest of the host settings is sent back as it was
        self.assertEqual([t["label"] for t in p.tags], ["flaresolverr"])
        tag = p.tags[0]["id"]
        (proxy,) = p.proxies
        self.assertEqual((proxy["name"], proxy["tags"]), ("FlareSolverr", [tag]))
        self.assertEqual({f["name"]: f["value"] for f in proxy["fields"]}["host"], "http://flaresolverr:8191/")
        self.assertEqual([i["name"] for i in p.indexers], ["Nyaa.si", "Knaben"])
        for i in p.indexers:
            self.assertTrue(i["enable"])
            self.assertEqual(i["tags"], [tag])
            self.assertEqual(i["appProfileId"], 1)

    def test_nothing_already_chosen_is_touched(self):
        p = FakeProwlarr(auth="forms", indexers=[{"id": 1, "name": "Mine"}], proxies=[{"implementation": "FlareSolverr"}],
                         tags=[{"id": 4, "label": "flaresolverr"}])
        self.assertEqual(nami.chart(p, "http://flaresolverr:8191/"), ([], None))
        self.assertEqual([m for m, _ in p.asked if m != "GET"], [])

    def test_a_prowlarr_set_up_without_the_tag_is_given_none(self):
        p = FakeProwlarr(auth="forms", indexers=[{"id": 1, "name": "Mine"}], proxies=[{"implementation": "FlareSolverr"}])
        self.assertEqual(nami.chart(p, "http://flaresolverr:8191/"), ([], None))
        self.assertEqual(p.tags, [])

    def test_charted_twice_is_charted_once(self):
        p = FakeProwlarr()
        nami.chart(p, "http://flaresolverr:8191/")
        self.assertEqual(nami.chart(p, "http://flaresolverr:8191/"), ([], None))
        self.assertEqual(len(p.indexers), 2)
        self.assertEqual(len(p.proxies), 1)

    def test_no_flaresolverr_asked_for(self):
        p = FakeProwlarr()
        self.assertEqual(nami.chart(p, "")[0], ["login", "nyaasi", "knaben"])
        self.assertEqual(p.indexers[0]["tags"], [])

    def test_a_flaresolverr_that_does_not_answer_is_left_out(self):
        p = FakeProwlarr(refuse={"FlareSolverr"})
        self.assertEqual(nami.chart(p, "http://nowhere:8191/")[0], ["login", "nyaasi", "knaben"])
        self.assertEqual(p.proxies, [])

    def test_a_site_down_today_is_left_for_later(self):
        p = FakeProwlarr(refuse={"Nyaa.si"})
        self.assertEqual(nami.chart(p, "")[0], ["login", "knaben"])

    def test_a_starter_prowlarr_does_not_know_is_skipped(self):
        p = FakeProwlarr()
        self.assertEqual(nami.chart(p, "", starters=("gone", "knaben"))[0], ["login", "knaben"])

    def test_the_login_is_kept_even_if_the_rest_fails(self):
        p = FakeProwlarr()
        p.indexers = None  # Prowlarr stops answering after the login
        kept = []
        with self.assertRaises(KeyError):
            original = p.get
            p.get = lambda path, body: (_ for _ in ()).throw(KeyError(path)) if path == "/api/v1/indexerProxy" else original(path, body)
            nami.chart(p, "http://flaresolverr:8191/", keep_login=kept.append)
        self.assertEqual(kept[0]["username"], "ohara")
        self.assertEqual(kept[0]["password"], p.host["password"])

    def test_a_login_refused_leaves_the_rest_to_do(self):
        p = FakeProwlarr()
        p.put = lambda path, body: (_ for _ in ()).throw(nami.Refused("Allowed Hosts is required"))
        self.assertEqual(nami.chart(p, ""), (["nyaasi", "knaben"], None))

    def test_an_existing_tag_is_reused(self):
        p = FakeProwlarr(tags=[{"id": 7, "label": "flaresolverr"}])
        nami.chart(p, "http://flaresolverr:8191/")
        self.assertEqual(len(p.tags), 1)
        self.assertEqual(p.proxies[0]["tags"], [7])


class Refusal(unittest.TestCase):
    def test_prowlarr_failures_are_said(self):
        body = b'[{"propertyName": "", "errorMessage": "Unable to connect"}, {"errorMessage": "invalid api key"}]'
        self.assertEqual(nami.refusal(body), "Unable to connect invalid api key")

    def test_other_answers(self):
        self.assertEqual(nami.refusal(b'{"message": "Bad"}'), "Bad")
        self.assertEqual(nami.refusal(b"{}"), "refused")
        self.assertEqual(nami.refusal(b"[]"), "refused")
        self.assertEqual(nami.refusal(b'"just words"'), "just words")
        self.assertEqual(nami.refusal(b"<html>oops</html>"), "<html>oops</html>")
        self.assertEqual(nami.refusal("text"), "text")


class Settings(unittest.TestCase):
    def test_catalog_puts_books_french_and_public_first(self):
        found = nami.catalog(SCHEMA, added=["nyaa.si"])
        self.assertEqual([i["name"] for i in found], ["YggReborn (API)", "Knaben", "Nyaa.si", "Torrent9", "Captcha Site"])
        self.assertEqual(found[1]["definition"], "Knaben")
        nyaa = found[2]
        self.assertEqual(nyaa, {"definition": "nyaasi", "name": "Nyaa.si", "language": "en-US", "privacy": "public",
                                "description": "Anime", "books": True, "added": True})
        self.assertFalse(found[0]["added"])

    def test_form_shows_what_must_be_typed(self):
        f = nami.form(nami.definition(SCHEMA, "yggreborn-api"))
        self.assertEqual(f["name"], "YggReborn (API)")
        self.assertFalse(f["captcha"])
        passkey, info = f["fields"]
        self.assertEqual((passkey["name"], passkey["label"], passkey["type"]), ("passkey", "PassKey", "textbox"))
        self.assertEqual(info["value"], "See the guide & scroll.")
        self.assertEqual(info["link"], "https://ygg.example/guide")

    def test_form_leaves_out_what_prowlarr_fills(self):
        f = nami.form(nami.definition(SCHEMA, "Nyaa.si"))
        self.assertEqual([x["name"] for x in f["fields"]], ["filter-id"])
        self.assertEqual(f["fields"][0]["options"], [{"value": 0, "name": "No filter"}, {"value": 2, "name": "Trusted only"}])
        self.assertEqual(f["link"], "https://nyaa.si/")

    def test_a_captcha_is_for_prowlarr(self):
        f = nami.form(nami.definition(SCHEMA, "captcha"))
        self.assertTrue(f["captcha"])
        self.assertEqual([x["name"] for x in f["fields"]], ["username"])
        self.assertIsNone(f["link"])

    def test_an_unknown_indexer(self):
        with self.assertRaises(KeyError):
            nami.definition(SCHEMA, "nope")

    def test_add_with_the_values_typed(self):
        p = FakeProwlarr(tags=[{"id": 3, "label": "flaresolverr"}])
        self.assertEqual(nami.add(p, SCHEMA, "yggreborn-api", {"passkey": "abc"}), "YggReborn (API)")
        (added,) = p.indexers
        self.assertEqual({f["name"]: f.get("value") for f in added["fields"]}["passkey"], "abc")
        self.assertEqual(added["tags"], [3])

    def test_add_without_flaresolverr(self):
        p = FakeProwlarr()
        nami.add(p, SCHEMA, "knaben", {})
        self.assertEqual(p.indexers[0]["tags"], [])

    def test_a_refusal_comes_back(self):
        p = FakeProwlarr(refuse={"YggReborn (API)"})
        with self.assertRaises(nami.Refused):
            nami.add(p, SCHEMA, "yggreborn-api", {})

    def test_remove(self):
        p = FakeProwlarr(indexers=[{"id": 1, "name": "Knaben"}, {"id": 2, "name": "Nyaa.si"}])
        nami.remove(p, "Knaben")
        self.assertEqual([i["name"] for i in p.indexers], ["Nyaa.si"])
        with self.assertRaises(KeyError):
            nami.remove(p, "Knaben")


if __name__ == "__main__":
    unittest.main()
