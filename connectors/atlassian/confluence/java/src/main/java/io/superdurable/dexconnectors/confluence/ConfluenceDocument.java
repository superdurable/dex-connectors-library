// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Pattern;
import org.jsoup.nodes.Element;
import org.jsoup.nodes.Node;
import org.jsoup.nodes.TextNode;
import org.jsoup.parser.Parser;

final class ConfluenceDocument {
    static final int MAX_DEPTH = 64;
    private static final int STRONG = 1;
    private static final int EMPHASIS = 2;
    private static final int CODE = 4;
    private static final int STRIKE = 8;
    private static final Set<String> BLOCKS = new HashSet<>(Arrays.asList(
            "p", "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "blockquote", "pre", "hr",
            "table", "div", "section", "article", "ac:layout", "ac:layout-section", "ac:layout-cell",
            "ac:task-list", "ac:structured-macro", "ac:macro", "ac:adf-extension"));
    private static final Pattern SPACE = Pattern.compile("[ \\t\\r\\n\\u00a0]+");
    private static final Pattern LINE_START = Pattern.compile("^( *| *[0-9]+)(?=[#>+=|.-]|\\))");

    private final boolean markdown;
    private final boolean storage;

    private ConfluenceDocument(boolean markdown, boolean storage) {
        this.markdown = markdown;
        this.storage = storage;
    }

    static String read(String value, String representation, boolean markdown) {
        boolean storage = "storage".equals(representation);
        Element root = storage ? Parser.xmlParser().setMaxDepth(MAX_DEPTH * 2).parseInput(value, "")
                : AtlasDocument.read(value);
        return new ConfluenceDocument(markdown, storage).blocks(root, 0).trim();
    }

    private String blocks(Element parent, int depth) {
        if (depth > MAX_DEPTH) return "";
        List<String> parts = new ArrayList<>();
        List<Span> paragraph = new ArrayList<>();
        for (Node child : parent.childNodes()) {
            if (child instanceof Element && isBlock((Element) child)) {
                add(parts, renderParagraph(paragraph, true));
                paragraph.clear();
                add(parts, block((Element) child, depth + 1));
            } else {
                inline(paragraph, child, 0, "", depth + 1);
            }
        }
        add(parts, renderParagraph(paragraph, true));
        return String.join("\n\n", parts);
    }

    private String block(Element node, int depth) {
        String name = node.normalName();
        switch (name) {
            case "p": return renderParagraph(spans(node, depth), true);
            case "h1": case "h2": case "h3": case "h4": case "h5": case "h6":
                String heading = renderParagraph(spans(node, depth), false).replace('\n', ' ');
                return markdown ? repeat("#", name.charAt(1) - '0') + " " + heading : heading;
            case "ul": case "ol": case "ac:task-list":
                return list(node, depth);
            case "blockquote": return quote(blocks(node, depth));
            case "pre": return code(rawText(node, depth), node.attr("data-code-language"), storage);
            case "hr": return "---";
            case "table": return table(node, depth);
            case "ac:structured-macro": case "ac:macro": return macro(node, depth);
            case "ac:adf-extension":
                Element fallback = direct(node, "ac:adf-fallback");
                return fallback == null ? "" : blocks(fallback, depth);
            default: return blocks(node, depth);
        }
    }

    private String list(Element parent, int depth) {
        String name = parent.normalName();
        List<String> items = new ArrayList<>();
        long start = Math.max(1, number(parent.attr("start")));
        for (Element child : parent.children()) {
            String marker;
            String text;
            if ("ac:task-list".equals(name)) {
                if (!"ac:task".equals(child.normalName())) continue;
                Element body = direct(child, "ac:task-body");
                Element status = direct(child, "ac:task-status");
                boolean isDone = status != null && "complete".equals(rawText(status, depth).trim());
                marker = isDone ? "- [x] " : "- [ ] ";
                text = body == null ? "" : blocks(body, depth + 1);
            } else {
                if (!"li".equals(child.normalName())) continue;
                marker = "ol".equals(name) ? start++ + ". " : "- ";
                text = blocks(child, depth + 1);
            }
            String[] lines = text.split("\n", -1);
            for (int index = 1; index < lines.length; index++) {
                if (!lines[index].isEmpty()) lines[index] = repeat(" ", marker.length()) + lines[index];
            }
            items.add(marker + String.join("\n", lines));
        }
        return String.join("\n", items);
    }

    private String table(Element table, int depth) {
        List<Element> rows = new ArrayList<>();
        for (Element child : table.children()) {
            if ("tr".equals(child.normalName())) rows.add(child);
            else if (Arrays.asList("thead", "tbody", "tfoot").contains(child.normalName())) {
                for (Element row : child.children()) if ("tr".equals(row.normalName())) rows.add(row);
            }
        }
        List<String> lines = new ArrayList<>();
        for (Element row : rows) {
            List<String> cells = new ArrayList<>();
            for (Element cell : row.children()) {
                if (!"th".equals(cell.normalName()) && !"td".equals(cell.normalName())) continue;
                List<Span> spans = spans(cell, depth + 1);
                String text = renderParagraph(spans, false).replaceAll("\\n+", " ");
                cells.add(markdown ? text.replace("|", "\\|") : text);
            }
            if (cells.isEmpty()) continue;
            String joined = String.join(" | ", cells);
            if (markdown) {
                boolean first = lines.isEmpty();
                lines.add("| " + joined + " |");
                if (first) lines.add("| " + String.join(" | ", Collections.nCopies(cells.size(), "---")) + " |");
            } else {
                lines.add(joined);
            }
        }
        return String.join("\n", lines);
    }

    private String macro(Element node, int depth) {
        String name = node.attr("ac:name");
        Element plain = direct(node, "ac:plain-text-body");
        if ("code".equals(name) || "noformat".equals(name)) {
            return code(plain == null ? "" : rawText(plain, depth), parameter(node, "language", depth), true);
        }
        Element rich = direct(node, "ac:rich-text-body");
        if (rich != null) {
            String content = blocks(rich, depth);
            return Arrays.asList("info", "note", "warning", "tip", "panel").contains(name) ? quote(content) : content;
        }
        if (plain == null) return "";
        List<Span> spans = new ArrayList<>();
        append(spans, rawText(plain, depth), 0, "");
        return renderParagraph(spans, true);
    }

    private String quote(String text) {
        if (!markdown || text.isEmpty()) return text;
        List<String> lines = new ArrayList<>();
        for (String line : text.split("\n", -1)) lines.add(line.isEmpty() ? ">" : "> " + line);
        return String.join("\n", lines);
    }

    private String code(String text, String language, boolean trimNewlines) {
        if (trimNewlines) text = text.replaceAll("^\\n+|\\n+$", "");
        if (!markdown) return text;
        String sanitized = language.trim().toLowerCase(Locale.ROOT);
        if (!sanitized.matches("[a-z0-9+#_.-]{0,32}")) sanitized = "";
        String delimiter = fence(text, 3);
        return delimiter + sanitized + "\n" + text + "\n" + delimiter;
    }

    private List<Span> spans(Element parent, int depth) {
        List<Span> spans = new ArrayList<>();
        for (Node child : parent.childNodes()) inline(spans, child, 0, "", depth + 1);
        return spans;
    }

    private void inline(List<Span> spans, Node node, int style, String href, int depth) {
        if (depth > MAX_DEPTH) return;
        if (node instanceof TextNode) {
            String text = ((TextNode) node).getWholeText();
            append(spans, storage ? SPACE.matcher(text).replaceAll(" ") : text, style, href);
            return;
        }
        if (!(node instanceof Element)) return;
        Element element = (Element) node;
        switch (element.normalName()) {
            case "br": lineBreak(spans); return;
            case "strong": case "b": style |= STRONG; break;
            case "em": case "i": style |= EMPHASIS; break;
            case "code": case "tt": style |= CODE; break;
            case "s": case "del": case "strike": style |= STRIKE; break;
            case "span":
                if (element.attr("style").toLowerCase(Locale.ROOT).contains("line-through")) style |= STRIKE;
                break;
            case "a": href = safeHref(element.attr("href")); break;
            case "ac:link": link(spans, element, style, href, depth); return;
            case "ac:emoticon": append(spans, element.attr("ac:emoji-fallback"), style, href); return;
            case "time": append(spans, element.attr("datetime"), style, href); return;
            case "ac:structured-macro":
                if ("status".equals(element.attr("ac:name")))
                    append(spans, parameter(element, "title", depth), style, href);
                return;
            case "ac:image": case "ac:placeholder": case "ac:parameter": case "ac:adf-attribute":
            case "ri:user": case "ri:attachment": case "ri:page":
            case "script": case "style":
                return;
            case "p": case "div": case "li": case "h1": case "h2": case "h3": case "h4":
            case "h5": case "h6": case "tr": case "blockquote": case "pre":
                if (!spans.isEmpty()) lineBreak(spans);
                break;
            default: break;
        }
        for (Node child : node.childNodes()) inline(spans, child, style, href, depth + 1);
    }

    private void link(List<Span> spans, Element node, int style, String href, int depth) {
        Element rich = null;
        String fallback = "";
        for (Element child : node.children()) {
            switch (child.normalName()) {
                case "ac:link-body": rich = child; break;
                case "ac:plain-text-link-body": fallback = rawText(child, depth).trim(); break;
                case "ri:page": if (fallback.isEmpty()) fallback = child.attr("ri:content-title"); break;
                case "ri:attachment": if (fallback.isEmpty()) fallback = child.attr("ri:filename"); break;
                case "ri:url":
                    String url = child.attr("ri:value");
                    href = safeHref(url);
                    if (fallback.isEmpty()) fallback = url;
                    break;
                default: break;
            }
        }
        if (rich == null) append(spans, fallback, style, href);
        else for (Node child : rich.childNodes()) inline(spans, child, style, href, depth + 1);
    }

    private String renderParagraph(List<Span> spans, boolean escapeStart) {
        StringBuilder output = new StringBuilder();
        for (Span span : spans) {
            String text = span.text.toString();
            String core = text.trim();
            if (!markdown || span.isBreak || core.isEmpty()) {
                output.append(text);
                continue;
            }
            int left = text.indexOf(core);
            output.append(text, 0, left);
            String formatted = (span.style & CODE) == 0 ? escape(core) : fence(core, 1) + core + fence(core, 1);
            if ((span.style & STRIKE) != 0) formatted = "~~" + formatted + "~~";
            if ((span.style & EMPHASIS) != 0) formatted = "*" + formatted + "*";
            if ((span.style & STRONG) != 0) formatted = "**" + formatted + "**";
            if (!span.href.isEmpty())
                formatted = "[" + formatted + "](" + span.href.replace("(", "%28").replace(")", "%29") + ")";
            output.append(formatted).append(text.substring(left + core.length()));
        }
        String text = output.toString().trim();
        if (!markdown || !escapeStart) return text;
        List<String> lines = new ArrayList<>();
        for (String line : text.split("\n", -1)) {
            java.util.regex.Matcher prefix = LINE_START.matcher(line);
            if (prefix.find()) {
                int offset = prefix.end();
                char marker = line.charAt(offset);
                if ("#>+=|-".indexOf(marker) >= 0 || (offset > 0 && Character.isDigit(line.charAt(offset - 1))))
                    line = line.substring(0, offset) + "\\" + line.substring(offset);
            }
            lines.add(line);
        }
        return String.join("\n", lines);
    }

    private static String escape(String value) {
        StringBuilder text = new StringBuilder(value.length());
        for (int index = 0; index < value.length(); index++) {
            char character = value.charAt(index);
            boolean isWordUnderscore = character == '_' && index > 0 && index + 1 < value.length()
                    && Character.isLetterOrDigit(value.charAt(index - 1))
                    && Character.isLetterOrDigit(value.charAt(index + 1));
            if ("\\`*[]~".indexOf(character) >= 0 || (character == '_' && !isWordUnderscore)) text.append('\\');
            text.append(character);
        }
        return text.toString();
    }

    static String safeHref(String raw) {
        String href = raw.trim();
        String lower = href.toLowerCase(Locale.ROOT);
        if (href.length() > 2048 || href.chars().anyMatch(character ->
                character <= ' ' || character == 127 || "<>\"".indexOf(character) >= 0)) return "";
        return lower.startsWith("https://") || lower.startsWith("http://") || lower.startsWith("mailto:") ? href : "";
    }

    private static String fence(String text, int minimum) {
        int longest = 0;
        int run = 0;
        for (int index = 0; index < text.length(); index++) {
            run = text.charAt(index) == '`' ? run + 1 : 0;
            longest = Math.max(run, longest);
        }
        return repeat("`", Math.max(minimum, longest + 1));
    }

    private static boolean isBlock(Element node) {
        return BLOCKS.contains(node.normalName()) && !"status".equals(node.attr("ac:name"));
    }

    private static String rawText(Node node, int depth) {
        if (depth > MAX_DEPTH) return "";
        if (node instanceof TextNode) return ((TextNode) node).getWholeText();
        StringBuilder text = new StringBuilder();
        for (Node child : node.childNodes()) text.append(rawText(child, depth + 1));
        return text.toString();
    }

    private static String parameter(Element parent, String name, int depth) {
        for (Element node : parent.children())
            if ("ac:parameter".equals(node.normalName()) && name.equals(node.attr("ac:name")))
                return rawText(node, depth).trim();
        return "";
    }

    private static Element direct(Element parent, String name) {
        for (Element child : parent.children()) if (name.equals(child.normalName())) return child;
        return null;
    }

    private static long number(String text) {
        try {
            return Long.parseLong(text);
        } catch (NumberFormatException invalid) {
            return 0;
        }
    }

    private static void append(List<Span> spans, String text, int style, String href) {
        if (text.isEmpty()) return;
        Span last = spans.isEmpty() ? null : spans.get(spans.size() - 1);
        if (last != null && !last.isBreak && last.style == style && last.href.equals(href)) last.text.append(text);
        else spans.add(new Span(text, style, href, false));
    }

    private static void lineBreak(List<Span> spans) {
        spans.add(new Span("\n", 0, "", true));
    }

    private static void add(List<String> parts, String text) {
        if (!text.trim().isEmpty()) parts.add(text);
    }

    private static String repeat(String text, int count) {
        return String.join("", Collections.nCopies(count, text));
    }

    private static final class Span {
        final StringBuilder text;
        final int style;
        final String href;
        final boolean isBreak;

        Span(String text, int style, String href, boolean isBreak) {
            this.text = new StringBuilder(text);
            this.style = style;
            this.href = href;
            this.isBreak = isBreak;
        }
    }
}
