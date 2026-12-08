"""Contributed prose is inert HTML, including after browser parsing."""

from pathlib import Path
import unittest

from scripts.prose_html import validate_fragment


ROOT = Path(__file__).resolve().parents[1]


class ProseHTMLTests(unittest.TestCase):
    def test_current_chapters_remain_valid_without_rewriting(self):
        chapters = list((ROOT / "chapters").glob("*.fragment.html"))
        self.assertTrue(chapters)
        for path in chapters:
            with self.subTest(chapter=path.name):
                original = path.read_bytes()
                validate_fragment(original.decode("utf-8"))
                self.assertEqual(path.read_bytes(), original)

    def test_mathematical_prose_tables_and_accessibility_are_allowed(self):
        validate_fragment('''
<h1>abc over a field</h1>
<section aria-labelledby="height-bound">
  <h2 id="height-bound">A height bound</h2>
  <p class="math-block" aria-label="K is two raised to two raised to n">
    K = 2<sup>2<sup><var>n</var></sup></sup> and ε<sub>n</sub> &gt; 0.<br />
    <a class="source-ref" href="../source/AbcInequalityFields.html#L17">Source</a>
  </p>
  <ol><li><strong>Assumption:</strong> <em>n</em> is natural.</li></ol>
  <table><caption>Constants</caption><thead><tr><th scope="col">Name</th></tr></thead>
    <tbody><tr><th scope="row">K</th></tr><tr><td>2<sup>n</sup></td></tr></tbody></table>
  <pre><code>&lt;script&gt; is displayed as code, not executed.</code></pre>
  <p><a href="#height-bound">Return to the bound</a></p>
</section>''')

    def test_https_citations_preserve_safe_escaping(self):
        urls = [
            "https://example.org/paper.pdf#page=2",
            "HTTPS://example.org/paper",
            "https://example.org/a%20paper.pdf",
            "https://example.org/100%25.pdf",
            "https://example.org/search?a=1&amp;b=2",
        ]
        for url in urls:
            with self.subTest(url=url):
                validate_fragment('<p><a href="' + url + '">Reference</a></p>')

    def test_active_elements_and_regex_bypasses_are_rejected(self):
        fragments = [
            '<svg/onload=alert(1)>',
            '<SCRIPT>alert(1)</SCRIPT>',
            '<object data="https://example.org/active"></object>',
            '<embed src="https://example.org/active">',
            '<meta http-equiv="refresh" content="0;url=https://example.org">',
            '<base href="https://example.org/">',
            '<img src="https://example.org/tracker">',
            '<link rel="stylesheet" href="https://example.org/remote.css">',
            '<iframe src="https://example.org/"></iframe>',
            '<style>body{display:none}</style>',
            '<math><mtext>foreign content</mtext></math>',
            '<form action="https://example.org/"></form>',
        ]
        for fragment in fragments:
            with self.subTest(fragment=fragment):
                with self.assertRaises(ValueError):
                    validate_fragment(fragment)

    def test_attributes_cannot_execute_code_or_impersonate_site_chrome(self):
        fragments = [
            '<p onclick="alert(1)">Click</p>',
            '<p style="position:fixed">Overlay</p>',
            '<p class="site-header">Fake header</p>',
            '<p hidden="hidden">Hidden text</p>',
            '<a href="https://example.org" ping="https://example.org/track">Link</a>',
            '<a href="https://example.org" target="_blank">Link</a>',
            '<section aria-labelledby="not-present"><h2 id="present">Title</h2></section>',
            '<h2 id="main-content">Reserved generated page id</h2>',
            '<h2 id="same">First</h2><h2 id="same">Second</h2>',
        ]
        for fragment in fragments:
            with self.subTest(fragment=fragment):
                with self.assertRaises(ValueError):
                    validate_fragment(fragment)

    def test_links_reject_execution_encodings_and_path_escape(self):
        urls = [
            'javascript:alert(1)',
            'JaVaScRiPt:alert(1)',
            'jav&#x61;script:alert(1)',
            'java&#10;script:alert(1)',
            'data:text/html,active',
            'blob:https://example.org/object',
            'file:///etc/passwd',
            '//example.org/relative-scheme',
            'http://example.org/insecure',
            '../source/../../outside.html#L1',
            '../source/%2e%2e/outside.html#L1',
            '../source/Example.html#L0',
            'https://user:password@example.org/',
            'https://user@example.org/',
            'https:////example.org/',
            'https://example.org:invalid/',
            'https://example.org/%0Ainjected',
            'https://example.org/%250Ainjected',
            'https://example.org/%5cpath',
            'https://example.org/%255cpath',
            'https://example.org/\\path',
            'https://example.org/%ZZ',
            'https://example.org/\u200bhidden',
        ]
        for url in urls:
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    validate_fragment('<p><a href="' + url + '">Reference</a></p>')

    def test_duplicate_attributes_are_rejected_before_they_can_disagree(self):
        for fragment in [
            '<p class="math-block" CLASS="chapter-lead">Duplicate</p>',
            '<a href="https://example.org" href="javascript:alert(1)">Link</a>',
            '<a href="javascript:alert(1)" href="https://example.org">Link</a>',
        ]:
            with self.subTest(fragment=fragment):
                with self.assertRaises(ValueError):
                    validate_fragment(fragment)

    def test_malformed_nesting_and_browser_repair_are_rejected(self):
        fragments = [
            '<p><p>Nested paragraph</p></p>',
            '<p><table><tbody><tr><td>Moved by browser</td></tr></tbody></table></p>',
            '<ul><p>Not a list item</p></ul>',
            '<table>Fostered text<tbody><tr><td>Cell</td></tr></tbody></table>',
            '<table><tr><td>Implicit tbody is not in this subset</td></tr></table>',
            '<a href="#heading"><em><a href="#heading">Nested</a></em></a><h2 id="heading">H</h2>',
            '<p/>After a self-closing nonvoid tag',
            '<p>Unclosed',
            '</p>',
            '<p>Wrong close</section>',
            '<p>Closing attributes</p extra>',
            '<p class=math-block>Unquoted</p>',
            '<p/class="math-block">Slash-separated attribute</p>',
            '<p class="math-block"aria-label="label">No separator</p>',
            '<p>x < y</p>',
            '<!-- Hidden comment -->',
            '<!doctype html>',
            '<?xml version="1.0"?>',
            '<![CDATA[foreign content]]>',
        ]
        for fragment in fragments:
            with self.subTest(fragment=fragment):
                with self.assertRaises(ValueError):
                    validate_fragment(fragment)

    def test_character_references_are_text_not_a_second_html_parse(self):
        validate_fragment('<p>&lt;svg/onload=alert(1)&gt; &#x3C;script&#x3E; &amp; &quot;</p>')
        for fragment in ['<p>&unknown;</p>', '<p>&#0;</p>', '<p>&#xD800;</p>', '<p>\x00</p>']:
            with self.subTest(fragment=fragment):
                with self.assertRaises(ValueError):
                    validate_fragment(fragment)


if __name__ == "__main__":
    unittest.main()
