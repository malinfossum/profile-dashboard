"""Renderer tests pin the exact HTML the frozen README v6 design expects."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from src import renderer

TIDSRO = {
    "name": "tidsro",
    "html_url": "https://github.com/malinfossum/tidsro",
    "stargazers_count": 1,
    "description": "A calm desktop timer & alarm. Local-first, for Windows.",
}
IGNITE = {
    "name": "ignite",
    "html_url": "https://github.com/malinfossum/ignite",
    "stargazers_count": 1,
    "description": "ADHD-friendly task app. A small flame, kept going.",
}
VARDE = {
    "name": "varde",
    "html_url": "https://github.com/malinfossum/varde",
    "stargazers_count": 0,
    "description": "A bilingual directory of Norwegian social services.",
}
WINUTIL = {
    "full_name": "ChrisTitusTech/winutil",
    "html_url": "https://github.com/ChrisTitusTech/winutil",
    "stargazers_count": 60883,
    "prs": [
        {"number": 4995, "html_url": "https://github.com/ChrisTitusTech/winutil/pull/4995"},
        {"number": 4992, "html_url": "https://github.com/ChrisTitusTech/winutil/pull/4992"},
        {"number": 4993, "html_url": "https://github.com/ChrisTitusTech/winutil/pull/4993"},
    ],
}


class TestShortDescription:
    def test_first_sentence_lowercased(self):
        assert (
            renderer.short_description("A calm desktop timer & alarm. Local-first.")
            == "a calm desktop timer & alarm."
        )

    def test_acronym_opener_keeps_casing(self):
        assert (
            renderer.short_description("ADHD-friendly task app. A small flame.")
            == "ADHD-friendly task app."
        )

    def test_single_sentence_gains_period(self):
        assert renderer.short_description("Job radar for Norway") == "job radar for Norway."

    def test_empty_and_none(self):
        assert renderer.short_description(None) == ""
        assert renderer.short_description("") == ""


class TestFormatStars:
    def test_below_thousand_verbatim(self):
        assert renderer.format_stars(999) == "999"

    def test_thousands_one_decimal(self):
        assert renderer.format_stars(60883) == "60.9k"

    def test_trailing_zero_stripped(self):
        assert renderer.format_stars(60000) == "60k"


class TestOneLineBudget:
    # The budget is the whole line as the reader sees it: name, gap, sentence.
    def test_line_at_the_budget_renders(self):
        about = "GTA VI companion: a countdown, a tracker and what is confirmed."
        repo = {"name": "rookdex", "html_url": "", "description": about + " Free, no account."}
        assert len("rookdex") + 2 + len(about) == renderer.MAX_LINE_CHARS
        assert about in renderer.render_group_row("play", [repo])

    def test_line_over_the_budget_fails_with_the_cut_to_make(self):
        about = (
            "GTA VI companion: a countdown, a tracker and a straight answer "
            "on what is actually confirmed."
        )
        repo = {"name": "rookdex", "html_url": "", "description": about}
        with pytest.raises(renderer.LineTooLongError) as caught:
            renderer.render_group_row("play", [repo])
        message = str(caught.value)
        assert "'rookdex'" in message
        assert "102 characters" in message
        assert "by 30" in message

    def test_only_the_first_sentence_counts(self):
        tail = " " + "x" * 200 + "."
        repo = {"name": "ignite", "html_url": "", "description": "ADHD-friendly task app." + tail}
        assert "ADHD-friendly task app." in renderer.render_group_row("focus", [repo])


class TestGroupRow:
    def test_exact_row_html(self):
        row = renderer.render_group_row("focus", [TIDSRO, IGNITE])
        expected = (
            "<tr>\n"
            '<td valign="top" width="30%">\n\n'
            '<img src="assets/chip-gold.svg" width="14" height="14" alt="" /> '
            "<strong>For focus</strong>\n\n"
            "<em>Calm tools, built for brains like mine.</em>\n\n"
            "</td>\n"
            '<td valign="top" width="70%">\n\n'
            '<a href="https://github.com/malinfossum/tidsro"><strong>tidsro</strong></a>'
            "&ensp;&nbsp;a calm desktop timer &amp; alarm.\n\n"
            '<a href="https://github.com/malinfossum/ignite"><strong>ignite</strong></a>'
            "&ensp;&nbsp;ADHD-friendly task app.\n\n"
            "</td>\n"
            "</tr>"
        )
        assert row == expected

    def test_love_group_has_red_chip_and_ethos(self):
        row = renderer.render_group_row("love", [TIDSRO])
        assert '<img src="assets/chip-red.svg" width="14" height="14" alt="" /> ' in row
        assert "<strong>For love</strong>" in row
        assert "<em>Small things, made with love.</em>" in row

    def test_own_repos_never_carry_a_badge(self):
        # One or two stars on my own repo is noise, not proof. Upstream rows keep theirs.
        row = renderer.render_group_row("focus", [TIDSRO])
        assert "tidsro</strong></a>&ensp;&nbsp;a calm desktop" in row
        assert "stars-" not in row


class TestContribRow:
    def test_pill_and_ascending_pr_links(self):
        row = renderer.render_contrib_row([WINUTIL], 3)
        assert (
            '<p><img src="assets/oss-merged.svg" width="250" height="48" '
            'alt="3 pull requests merged upstream" /></p>' in row
        )
        assert (
            '<a href="https://github.com/ChrisTitusTech/winutil">'
            "<strong>ChrisTitusTech/winutil</strong></a>&ensp;&nbsp;"
            '<img src="assets/stars-60.9k.svg" width="53" height="26" '
            'align="middle" alt="60.9k stars" />&ensp;&nbsp;'
            '<a href="https://github.com/ChrisTitusTech/winutil/pull/4992">#4992</a> · '
            '<a href="https://github.com/ChrisTitusTech/winutil/pull/4993">#4993</a> · '
            '<a href="https://github.com/ChrisTitusTech/winutil/pull/4995">#4995</a>' in row
        )
        assert "<strong>For everyone</strong>" in row
        assert "<em>Open source: showing up for the tools we share.</em>" in row
        # A <p> of its own: a bare <img> line is a raw HTML block with no margin.
        assert 'upstream" /></p>\n\n<a href=' in row
        assert "<br/>" not in row

    def test_group_title_sits_at_the_top_of_its_row(self):
        row = renderer.render_contrib_row([WINUTIL], 3)
        assert '<td valign="top" width="30%">' in row
        assert 'valign="middle"' not in row

    def test_every_pr_listed_in_number_order(self):
        many = dict(WINUTIL, prs=[{"number": n, "html_url": f"u{n}"} for n in [9, 5, 7, 1, 3]])
        row = renderer.render_contrib_row([many], 5)
        positions = [row.index(f"#{n}<") for n in [1, 3, 5, 7, 9]]
        assert positions == sorted(positions)


class TestStatsLine:
    def test_exact_line(self):
        line = renderer.render_stats_line(13, datetime(2026, 8, 20, tzinfo=UTC))
        expected = (
            '<p align="center"><code>Selected from 13 original projects</code> '
            '<img src="assets/dot-gold.svg" width="10" height="10" alt="·" /> '
            "<code>updated 2026-08-20</code></p>"
        )
        assert line == expected


class TestOssPill:
    def test_plural_label_and_alt(self):
        svg = renderer.render_oss_pill_svg(3)
        assert 'aria-label="3 pull requests merged upstream"' in svg
        assert ">3 PRs MERGED UPSTREAM<" in svg

    def test_singular(self):
        svg = renderer.render_oss_pill_svg(1)
        assert 'aria-label="1 pull request merged upstream"' in svg
        assert ">1 PR MERGED UPSTREAM<" in svg

    def test_transparent_space_below_the_pill(self):
        # GitHub strips CSS, so the gap above the first repo line is baked into the SVG:
        # a 36 px pill on a 48 px canvas, the bottom 12 px left empty.
        svg = renderer.render_oss_pill_svg(3)
        assert 'viewBox="0 0 250 48"' in svg
        assert 'width="250" height="48"' in svg
        assert 'height="35" rx="17.5"' in svg


class TestStarBadge:
    def test_asset_name_shares_a_file_per_count(self):
        assert renderer.star_asset_name(1) == "stars-1.svg"
        assert renderer.star_asset_name(60883) == "stars-60.9k.svg"

    def test_svg_carries_label_and_accessible_name(self):
        svg = renderer.render_star_badge_svg(60883)
        assert 'aria-label="60.9k stars"' in svg
        assert ">60.9k</text>" in svg
        assert "#c9a96e" in svg

    def test_singular_star(self):
        assert 'aria-label="1 star"' in renderer.render_star_badge_svg(1)

    def test_width_matches_the_img_tag(self):
        svg = renderer.render_star_badge_svg(60883)
        assert f'width="{renderer.star_badge_width("60.9k")}"' in svg
        assert renderer.star_badge_width("60.9k") == 53
        assert renderer.star_badge_width("1") == 31

    def test_transparent_padding_lifts_the_capsule(self):
        # align="middle" centers the image on the baseline, so the capsule is
        # lifted by half the padding. Losing this silently drops it 4px.
        assert renderer.STAR_BADGE_HEIGHT == renderer.STAR_CAPSULE_HEIGHT + 8
        svg = renderer.render_star_badge_svg(1)
        assert 'viewBox="0 0 31 26"' in svg
        assert 'height="17"' in svg  # capsule rect, inset by the 0.5 stroke
        assert '<img src="assets/stars-1.svg" width="31" height="26" align="middle"' in (
            renderer._star_badge_img(1)
        )

    def test_no_separator_glyph(self):
        row = renderer.render_contrib_row([WINUTIL], 3)
        assert renderer.GAP in row
        for dash in ("\u2014", "\u2013", ":"):
            assert f"</a>{dash}" not in row and f"/>{dash}" not in row

    def test_no_third_party_host(self):
        row = renderer.render_contrib_row([WINUTIL], 3)
        assert "shields.io" not in row
        assert 'src="assets/' in row


class TestBadgeAlignment:
    """Geometry the eye notices but the markup does not show."""

    LABELS = ["1", "2", "999", "11.1k", "60.9k"]

    @staticmethod
    def _star_ink_bounds():
        coords = [
            tuple(float(n) for n in point.split())
            for point in renderer._STAR_PATH.replace("M", "").replace("Z", "").split("L")
            if point.strip()
        ]
        ys = [y for _, y in coords]
        xs = [x for x, _ in coords]
        return min(xs), max(xs), min(ys), max(ys)

    def test_star_ink_is_centred_on_the_capsule(self):
        # Not the star's geometric center - its INK center. A five-point star
        # reaches further up than down, so centering the geometry sits it high.
        _, _, top, bottom = self._star_ink_bounds()
        assert round((top + bottom) / 2, 2) == 9.0

    def test_digits_share_the_star_centre_line(self):
        # Digit cap ascent is 7.0 at font-size 11, so the cap center is
        # baseline - 3.5. It has to land on the same y=9 as the star.
        assert renderer._TEXT_BASELINE - 7.0 / 2 == 9.0

    def test_star_to_number_gap_is_the_same_on_every_badge(self):
        _, ink_right, _, _ = self._star_ink_bounds()
        assert round(renderer._TEXT_X - ink_right, 2) == renderer._STAR_TEXT_GAP

    def test_side_padding_matches_on_both_edges(self):
        ink_left, _, _, _ = self._star_ink_bounds()
        for label in self.LABELS:
            right = renderer.star_badge_width(label) - renderer._TEXT_X
            right -= renderer._text_length(label)
            assert round(right, 2) == renderer._PAD_RIGHT, label
        assert abs(ink_left - renderer._PAD_RIGHT) < 0.05

    def test_text_length_is_pinned_so_fonts_cannot_shift_the_layout(self):
        svg = renderer.render_star_badge_svg(1)
        assert 'lengthAdjust="spacingAndGlyphs"' in svg
        assert f'textLength="{renderer._text_length("1"):g}"' in svg

    def test_narrow_and_wide_digits_do_not_share_a_width(self):
        # "1" is 3.85 wide and "0" is 6.04. A flat average is what made the
        # wide labels lopsided in the first place.
        assert renderer.star_badge_width("1") < renderer.star_badge_width("8")


class TestCompose:
    def test_structure_and_marker_wrap(self):
        block = renderer.compose(
            [("focus", [TIDSRO, IGNITE])],
            [WINUTIL],
            3,
            13,
            datetime(2026, 8, 20, tzinfo=UTC),
        )
        assert block.startswith('<table align="center">\n<tr>\n')
        assert block.count("<tr>") == 2
        assert block.rstrip().endswith("</p>")
        wrapped = renderer.wrap_with_markers(block)
        assert wrapped.startswith(renderer.MARKER_START + "\n")
        assert wrapped.endswith("\n" + renderer.MARKER_END)

    def test_no_contributions_omits_contrib_row(self):
        block = renderer.compose(
            [("focus", [TIDSRO])], [], 0, 13, datetime(2026, 8, 20, tzinfo=UTC)
        )
        assert "For everyone" not in block
        assert "oss-merged" not in block

    def test_no_rows_omits_the_table(self):
        block = renderer.compose([], [], 0, 13, datetime(2026, 8, 20, tzinfo=UTC))
        assert "<table" not in block
        assert block == renderer.render_stats_line(13, datetime(2026, 8, 20, tzinfo=UTC))
