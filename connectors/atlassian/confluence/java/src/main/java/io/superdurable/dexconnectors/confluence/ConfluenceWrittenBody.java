// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import java.util.Arrays;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.commonmark.ext.gfm.strikethrough.Strikethrough;
import org.commonmark.ext.gfm.strikethrough.StrikethroughExtension;
import org.commonmark.ext.gfm.tables.*;
import org.commonmark.node.*;
import org.commonmark.parser.Parser;

final class ConfluenceWrittenBody {
    private static final Parser MARKDOWN = Parser.builder()
            .extensions(Arrays.asList(StrikethroughExtension.create(), TablesExtension.create())).build();
    private static final Pattern TASK = Pattern.compile("^\\[([ xX])]\\s+");
    private static final Pattern WHITESPACE = Pattern.compile("[\\p{javaWhitespace}\\p{Zs}]+");

    private final StringBuilder storage = new StringBuilder();

    private ConfluenceWrittenBody() {}

    static String convert(String body, String format) {
        if (body.trim().isEmpty()) throw new IllegalArgumentException("body is required");
        if (PageSearchFilter.length(body) > 262144)
            throw new IllegalArgumentException("body cannot exceed 262144 characters");
        if (body.chars().anyMatch(character -> character == 127
                || (character < 32 && character != '\n' && character != '\r' && character != '\t')))
            throw new IllegalArgumentException("body cannot contain control characters");
        String text = body.replace("\r\n", "\n").replace('\r', '\n');
        if (format.isEmpty() || "markdown".equals(format)) {
            ConfluenceWrittenBody writer = new ConfluenceWrittenBody();
            writer.children(MARKDOWN.parse(text), 0);
            return writer.storage.toString();
        }
        if (!"plainText".equals(format)) throw new IllegalArgumentException("bodyFormat must be markdown or plainText");
        StringBuilder rendered = new StringBuilder();
        for (String paragraph : text.replaceAll("^\\n+|\\n+$", "").split("\\n[ \\t]*\\n+")) {
            String trimmed = paragraph.trim();
            if (!trimmed.isEmpty()) rendered.append("<p>").append(escape(trimmed).replace("\n", "<br />")).append("</p>");
        }
        return rendered.toString();
    }

    static String comparison(String storage) {
        return WHITESPACE.matcher(ConfluenceDocument.read(storage, "storage", false)).replaceAll("");
    }

    private void children(Node parent, int depth) {
        for (Node child = parent.getFirstChild(); child != null; child = child.getNext()) node(child, depth + 1);
    }

    private void node(Node node, int depth) {
        if (depth > ConfluenceDocument.MAX_DEPTH) return;
        if (node instanceof Text) storage.append(escape(((Text) node).getLiteral()));
        else if (node instanceof Paragraph) element("p", node, depth);
        else if (node instanceof Heading) element("h" + ((Heading) node).getLevel(), node, depth);
        else if (node instanceof StrongEmphasis) element("strong", node, depth);
        else if (node instanceof Emphasis) element("em", node, depth);
        else if (node instanceof Strikethrough) {
            storage.append("<span style=\"text-decoration: line-through;\">");
            children(node, depth);
            storage.append("</span>");
        } else if (node instanceof Code) storage.append("<code>").append(escape(((Code) node).getLiteral())).append("</code>");
        else if (node instanceof Link) link((Link) node, depth);
        else if (node instanceof SoftLineBreak || node instanceof HardLineBreak) storage.append("<br />");
        else if (node instanceof ThematicBreak) storage.append("<hr />");
        else if (node instanceof BlockQuote) element("blockquote", node, depth);
        else if (node instanceof ListBlock) list((ListBlock) node, depth);
        else if (node instanceof FencedCodeBlock) code(((FencedCodeBlock) node).getLiteral());
        else if (node instanceof IndentedCodeBlock) code(((IndentedCodeBlock) node).getLiteral());
        else if (node instanceof HtmlInline) storage.append(escape(((HtmlInline) node).getLiteral()));
        else if (node instanceof HtmlBlock) {
            storage.append("<p>").append(escape(withoutFinalNewline(((HtmlBlock) node).getLiteral())).replace("\n", "<br />")).append("</p>");
        } else if (node instanceof TableBlock) element("table", node, depth);
        else if (node instanceof TableHead || node instanceof TableBody) {
            if (node instanceof TableHead) storage.append("<tbody>");
            children(node, depth);
            if (node instanceof TableBody || node.getNext() == null) storage.append("</tbody>");
        } else if (node instanceof TableRow) element("tr", node, depth);
        else if (node instanceof TableCell) element(((TableCell) node).isHeader() ? "th" : "td", node, depth);
        else children(node, depth);
    }

    private void element(String tag, Node node, int depth) {
        storage.append('<').append(tag).append('>');
        children(node, depth);
        storage.append("</").append(tag).append('>');
    }

    private void link(Link link, int depth) {
        String url = ConfluenceDocument.safeHref(link.getDestination());
        if (url.isEmpty()) {
            children(link, depth);
            return;
        }
        storage.append("<a href=\"").append(escape(url).replace("\"", "&quot;").replace("'", "&#39;")).append("\">");
        children(link, depth);
        storage.append("</a>");
    }

    private void list(ListBlock list, int depth) {
        boolean ordered = list instanceof OrderedList;
        boolean tasks = !ordered && list.getFirstChild() != null;
        for (Node item = list.getFirstChild(); item != null && tasks; item = item.getNext())
            tasks = taskMarker(item) != null;
        String tag = tasks ? "ac:task-list" : ordered ? "ol" : "ul";
        storage.append('<').append(tag);
        if (ordered && ((OrderedList) list).getStartNumber() > 1)
            storage.append(" start=\"").append(((OrderedList) list).getStartNumber()).append('"');
        storage.append('>');
        for (Node item = list.getFirstChild(); item != null; item = item.getNext()) {
            if (tasks) {
                Matcher marker = taskMarker(item);
                storage.append("<ac:task><ac:task-status>")
                        .append(" ".equals(marker.group(1)) ? "incomplete" : "complete")
                        .append("</ac:task-status><ac:task-body>");
                Text text = (Text) item.getFirstChild().getFirstChild();
                text.setLiteral(text.getLiteral().substring(marker.end()));
                item(item, depth);
                storage.append("</ac:task-body></ac:task>");
            } else {
                storage.append("<li>");
                item(item, depth);
                storage.append("</li>");
            }
        }
        storage.append("</").append(tag).append('>');
    }

    private void item(Node item, int depth) {
        boolean first = true;
        for (Node block = item.getFirstChild(); block != null; block = block.getNext()) {
            if (first && block instanceof Paragraph) children(block, depth + 1);
            else node(block, depth + 1);
            first = false;
        }
    }

    private static Matcher taskMarker(Node item) {
        Node paragraph = item.getFirstChild();
        if (!(paragraph instanceof Paragraph) || !(paragraph.getFirstChild() instanceof Text)) return null;
        Matcher marker = TASK.matcher(((Text) paragraph.getFirstChild()).getLiteral());
        return marker.find() ? marker : null;
    }

    private void code(String text) {
        storage.append("<pre>").append(escape(withoutFinalNewline(text))).append("</pre>");
    }

    private static String withoutFinalNewline(String text) {
        return text.endsWith("\n") ? text.substring(0, text.length() - 1) : text;
    }

    private static String escape(String text) {
        return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;");
    }
}
