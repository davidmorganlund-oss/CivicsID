"""Idaho-only parts: the legislator readers and the link check over this
site's own pages. The calendar connectors are tested in the shared engine."""

import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import build  # noqa: E402

TZ = ZoneInfo("America/Los_Angeles")


def test_officials_parsers():
    import officials
    text = ("id,name,current_party,current_district,current_chamber,email,links,capitol_voice,district_voice\n"
            "x1,Sam Sample,Democratic,16,upper,sam@example.org,https://legislature.idaho.gov/s;https://x.org,208-555-0100,\n"
            "x2,Bea Seat,Republican,16B,lower,,,,208-555-0102\n"
            "x3,Al Seat,Republican,16A,lower,al@example.org,,208-555-0101,\n"
            "x4,No District,Republican,,lower,,,,\n")
    leg = officials.parse_legislators(text)
    assert list(leg) == ["16"]
    assert leg["16"]["senate"][0] == {"name": "Sam Sample", "party": "Democrat", "phone": "208-555-0100",
                                      "email": "sam@example.org"}
    assert [(m["seat"], m["name"]) for m in leg["16"]["house"]] == [("A", "Al Seat"), ("B", "Bea Seat")]
    assert leg["16"]["house"][1]["phone"] == "208-555-0102"
    rows = [{"name": {"official_full": "A Senator"}, "terms": [{"type": "sen", "state": "ID", "party": "Republican"}]},
            {"name": {"first": "B", "last": "Rep"}, "terms": [{"type": "rep", "state": "ID", "district": 2}]},
            {"name": {"official_full": "Other"}, "terms": [{"type": "rep", "state": "OR", "district": 1}]}]
    c = officials.parse_congress(rows)
    assert c["senators"][0]["name"] == "A Senator" and c["house"]["2"]["name"] == "B Rep" and len(c["house"]) == 1



def test_link_check_flags_generic_redirects_and_covers_schools():
    import checks
    assert checks.generic_redirect("https://co.org/emergency/alerts", "https://co.org/") == "https://co.org/"
    assert checks.generic_redirect("https://vendor.com/signup/123", "https://other.com/signup/") == "https://other.com/signup/"
    assert checks.generic_redirect("http://co.org/page", "https://www.co.org/page") == ""
    assert checks.generic_redirect("https://co.org/", "https://co.org/home") == ""
    urls = checks.site_links()
    assert any("lili.org" in u for u in urls)  # library links are covered
    assert "https://legislature.idaho.gov/sessioninfo/agenda/" in urls
