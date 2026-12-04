// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.node.ObjectNode;
import org.junit.jupiter.api.Test;

class ConfluenceDocumentTest {
    @Test void convertsStorageMacrosListsTablesAndSafeLinks() {
        String storage = "<h2>Scope&nbsp;and   intent</h2>"
                + "<p>Applies to <strong>all</strong> staff.<br/>See <a href=\"https://example.com/x\">policy</a> and "
                + "<ac:link><ri:page ri:content-title=\"Leave policy\" /><ac:plain-text-link-body><![CDATA[leave]]></ac:plain-text-link-body></ac:link>.</p>"
                + "<ac:structured-macro ac:name=\"info\"><ac:rich-text-body><p>Reviewed yearly.</p></ac:rich-text-body></ac:structured-macro>"
                + "<ac:structured-macro ac:name=\"code\"><ac:parameter ac:name=\"language\">go</ac:parameter>"
                + "<ac:plain-text-body><![CDATA[if a < b {\n}]]></ac:plain-text-body></ac:structured-macro>"
                + "<ul><li><p>First</p><ol><li>nested</li></ol></li><li>Second <ac:structured-macro ac:name=\"status\">"
                + "<ac:parameter ac:name=\"title\">DONE</ac:parameter></ac:structured-macro></li></ul>"
                + "<ac:task-list><ac:task><ac:task-status>complete</ac:task-status><ac:task-body>Sign</ac:task-body></ac:task></ac:task-list>"
                + "<table><tbody><tr><th>Role</th><th>Days</th></tr><tr><td><p>Staff | team</p></td><td>2</td></tr></tbody></table>"
                + "<p>1. not a list, <a href=\"javascript:alert(1)\">unsafe URL</a></p>";
        assertEquals(String.join("\n",
                "## Scope and intent", "", "Applies to **all** staff.", "See [policy](https://example.com/x) and leave.",
                "", "> Reviewed yearly.", "", "```go", "if a < b {", "}", "```", "", "- First", "",
                "  1. nested", "- Second DONE", "", "- [x] Sign", "", "| Role | Days |",
                "| --- | --- |", "| Staff \\| team | 2 |", "", "1\\. not a list, unsafe URL"),
                ConfluenceDocument.read(storage, "storage", true));
    }

    @Test void writesConfluenceStorageForMarkdownAndPlainText() {
        String markdown = String.join("\n",
                "# Remote work", "", "Use **VPN** and ~~fax~~.", "See [policy](https://example.com/a?x=1&y=2).",
                "", "- Ask your manager", "  - in writing", "- Notify HR", "",
                "3. third", "4. fourth", "", "- [x] signed", "- [ ] filed", "",
                "> Approved by HR", "", "```bash", "echo '<b>' && exit", "", "```", "",
                "| Role | Days |", "| --- | ---: |", "| Staff | 2 |", "", "---", "",
                "Plain <script>alert(1)</script> and [unsafe](javascript:alert(1)).");
        String expected = "<h1>Remote work</h1>"
                + "<p>Use <strong>VPN</strong> and <span style=\"text-decoration: line-through;\">fax</span>.<br />"
                + "See <a href=\"https://example.com/a?x=1&amp;y=2\">policy</a>.</p>"
                + "<ul><li>Ask your manager<ul><li>in writing</li></ul></li><li>Notify HR</li></ul>"
                + "<ol start=\"3\"><li>third</li><li>fourth</li></ol>"
                + "<ac:task-list><ac:task><ac:task-status>complete</ac:task-status><ac:task-body>signed</ac:task-body></ac:task>"
                + "<ac:task><ac:task-status>incomplete</ac:task-status><ac:task-body>filed</ac:task-body></ac:task></ac:task-list>"
                + "<blockquote><p>Approved by HR</p></blockquote><pre>echo '&lt;b&gt;' &amp;&amp; exit\n</pre>"
                + "<table><tbody><tr><th>Role</th><th>Days</th></tr><tr><td>Staff</td><td>2</td></tr></tbody></table>"
                + "<hr /><p>Plain &lt;script&gt;alert(1)&lt;/script&gt; and unsafe.</p>";
        assertEquals(expected, ConfluenceWrittenBody.convert(markdown, ""));
        assertEquals("<p>&lt;b&gt;<br />**literal**</p><p>Next</p>",
                ConfluenceWrittenBody.convert("\r\n<b>\r\n**literal**\n \nNext", "plainText"));
        assertEquals("Approved", ConfluenceWrittenBody.comparison("<p><strong>App</strong> roved</p>"));
        assertThrows(IllegalArgumentException.class, () -> ConfluenceWrittenBody.convert(" ", ""));
        assertThrows(IllegalArgumentException.class, () -> ConfluenceWrittenBody.convert("hello\u0007", ""));
        assertThrows(IllegalArgumentException.class, () -> ConfluenceWrittenBody.convert("hello", "html"));
    }

    @Test void convertsAtlasDocFormatAndTruncatesByUnicodeCodePoint() {
        String adf = "{\"type\":\"doc\",\"content\":["
                + "{\"type\":\"heading\",\"attrs\":{\"level\":3},\"content\":[{\"type\":\"text\",\"text\":\"Impact\"}]},"
                + "{\"type\":\"paragraph\",\"content\":[{\"type\":\"text\",\"text\":\"Bold\",\"marks\":[{\"type\":\"strong\"}]},"
                + "{\"type\":\"hardBreak\"},{\"type\":\"mention\",\"attrs\":{\"text\":\"@Ada\"}}]},"
                + "{\"type\":\"taskList\",\"content\":[{\"type\":\"taskItem\",\"attrs\":{\"state\":\"DONE\"},"
                + "\"content\":[{\"type\":\"text\",\"text\":\"done\"}]}]}]}";
        assertEquals("### Impact\n\n**Bold**\n@Ada\n\n- [x] done", ConfluenceDocument.read(adf, "atlas_doc_format", true));
        assertThrows(IllegalArgumentException.class,
                () -> ConfluenceDocument.read("{\"type\":\"paragraph\"}", "atlas_doc_format", true));
        ObjectNode page = ConfluenceClient.JSON.createObjectNode().put("id", "1").put("spaceId", "2").put("title", "Title");
        page.putObject("version").put("number", 1);
        page.putObject("body").putObject("storage").put("value", "<p>A🪴B</p>");
        Page result = ConfluencePages.readPage(page, "storage", "plainText", 2);
        assertEquals("A🪴", result.body);
        assertTrue(result.isBodyTruncated);
    }
}
