// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import com.fasterxml.jackson.databind.JsonNode;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

final class DocumentTextRenderer {
  private static final Pattern BLOCK_START =
      Pattern.compile(
          "^(?:#{1,6}(?:\\s|$)|[-+*](?:\\s|$)|>|\\x60{3}|~~~|(?:-\\s*){3,}$|(?:\\*\\s*){3,}$|(?:_\\s*){3,}$|=+\\s*$)");
  private static final Pattern ORDERED_START = Pattern.compile("^(\\d{1,9})([.)])(?:\\s|$)");
  private static final Set<String> ORDERED_GLYPHS =
      new HashSet<>(
          Arrays.asList("DECIMAL", "ZERO_DECIMAL", "UPPER_ALPHA", "ALPHA", "UPPER_ROMAN", "ROMAN"));
  private final boolean isMarkdown;
  private final JsonNode lists;
  private final Map<String, int[]> counters = new HashMap<>();

  private DocumentTextRenderer(boolean isMarkdown, JsonNode lists) {
    this.isMarkdown = isMarkdown;
    this.lists = lists;
  }

  static String render(JsonNode documentTab, boolean isMarkdown) {
    return new DocumentTextRenderer(isMarkdown, documentTab.path("lists"))
        .renderBody(documentTab.path("body").path("content"));
  }

  private String renderBody(JsonNode content) {
    StringBuilder output = new StringBuilder();
    boolean hasBlock = false;
    boolean previousWasListItem = false;
    for (JsonNode element : content) {
      String block;
      JsonNode paragraph = element.path("paragraph");
      boolean isListItem = paragraph.hasNonNull("bullet");
      if (paragraph.isObject()) block = renderParagraph(paragraph);
      else if (element.hasNonNull("table")) block = renderTable(element.path("table"));
      else continue;
      if (block == null) continue;
      if (hasBlock)
        output.append(isMarkdown && !(isListItem && previousWasListItem) ? "\n\n" : "\n");
      output.append(block);
      hasBlock = true;
      previousWasListItem = isListItem;
    }
    return output.toString().replaceAll("^\\n+|\\n+\\z", "");
  }

  private String renderParagraph(JsonNode paragraph) {
    String text = inlineText(paragraph);
    if (paragraph.hasNonNull("bullet"))
      return listPrefix(paragraph.path("bullet")) + text.replace('\n', ' ');
    if (isBlank(text)) {
      if (!isMarkdown) return "";
      for (JsonNode element : paragraph.path("elements"))
        if (element.hasNonNull("horizontalRule")) return "---";
      return null;
    }
    String style = paragraph.path("paragraphStyle").path("namedStyleType").asText("");
    int level =
        "TITLE".equals(style)
            ? 1
            : "SUBTITLE".equals(style)
                ? 2
                : style.matches("HEADING_[1-6]") ? style.charAt(8) - '0' : 0;
    if (level > 0)
      return (isMarkdown ? "######".substring(0, level) + " " : "") + text.replace('\n', ' ');
    if (!isMarkdown) return text;
    String[] lines = text.split("\n", -1);
    for (int index = 0; index < lines.length; index++) {
      String line = lines[index];
      Matcher ordered = ORDERED_START.matcher(line);
      if (ordered.find())
        lines[index] = line.substring(0, ordered.end(1)) + "\\" + line.substring(ordered.end(1));
      else if (BLOCK_START.matcher(line).find()) lines[index] = "\\" + line;
    }
    return String.join("\n", lines);
  }

  private String listPrefix(JsonNode bullet) {
    String listId = bullet.path("listId").asText("");
    int level = Math.max(0, Math.min(8, bullet.path("nestingLevel").asInt()));
    String marker = "- ";
    if (ORDERED_GLYPHS.contains(
        lists
            .path(listId)
            .path("listProperties")
            .path("nestingLevels")
            .path(level)
            .path("glyphType")
            .asText(""))) {
      int[] counts = counters.computeIfAbsent(listId, unused -> new int[9]);
      marker = (++counts[level]) + ". ";
      Arrays.fill(counts, level + 1, counts.length, 0);
    }
    return String.join("", Collections.nCopies(level, isMarkdown ? "    " : "  ")) + marker;
  }

  private String inlineText(JsonNode paragraph) {
    StringBuilder text = new StringBuilder();
    for (JsonNode element : paragraph.path("elements")) {
      if (element.hasNonNull("textRun"))
        text.append(
            element
                .path("textRun")
                .path("content")
                .asText("")
                .replace("\ue907", "")
                .replace('\u000b', '\n'));
      else if (element.hasNonNull("person")) {
        JsonNode person = element.path("person").path("personProperties");
        text.append(firstNonempty(person, "name", "email"));
      } else if (element.hasNonNull("richLink")) {
        JsonNode link = element.path("richLink").path("richLinkProperties");
        String label = firstNonempty(link, "title", "uri");
        String uri = link.path("uri").asText("");
        if (isMarkdown && !uri.isEmpty())
          text.append("[")
              .append(label.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]"))
              .append("](")
              .append(
                  uri.replace(" ", "%20")
                      .replace("(", "%28")
                      .replace(")", "%29")
                      .replace("<", "%3C")
                      .replace(">", "%3E"))
              .append(")");
        else text.append(label);
      } else if (element.hasNonNull("dateElement"))
        text.append(
            element
                .path("dateElement")
                .path("dateElementProperties")
                .path("displayText")
                .asText(""));
      else if (element.hasNonNull("footnoteReference"))
        text.append(isMarkdown ? "[^" : "[")
            .append(element.path("footnoteReference").path("footnoteNumber").asText(""))
            .append("]");
    }
    if (text.length() > 0 && text.charAt(text.length() - 1) == '\n')
      text.setLength(text.length() - 1);
    return text.toString();
  }

  private String renderTable(JsonNode table) {
    List<List<String>> rows = new ArrayList<>();
    int columns = 0;
    for (JsonNode row : table.path("tableRows")) {
      List<String> cells = new ArrayList<>();
      for (JsonNode cell : row.path("tableCells")) cells.add(cellText(cell.path("content"), 1));
      rows.add(cells);
      columns = Math.max(columns, cells.size());
    }
    if (columns == 0) return null;
    List<String> lines = new ArrayList<>();
    for (List<String> cells : rows) {
      cells.addAll(Collections.nCopies(columns - cells.size(), ""));
      lines.add(isMarkdown ? "| " + String.join(" | ", cells) + " |" : String.join("\t", cells));
      if (isMarkdown && lines.size() == 1)
        lines.add("|" + String.join("", Collections.nCopies(columns, " --- |")));
    }
    return String.join("\n", lines);
  }

  private String cellText(JsonNode content, int depth) {
    if (depth > 16) throw new IllegalArgumentException("document tables are nested too deeply");
    List<String> parts = new ArrayList<>();
    for (JsonNode element : content) {
      if (element.hasNonNull("paragraph")) {
        String text = inlineText(element.path("paragraph"));
        if (!isBlank(text)) parts.add(text);
      } else
        for (JsonNode row : element.path("table").path("tableRows"))
          for (JsonNode cell : row.path("tableCells")) {
            String nested = cellText(cell.path("content"), depth + 1);
            if (!nested.isEmpty()) parts.add(nested);
          }
    }
    String text = String.join(" ", parts).replace('\n', ' ');
    return isMarkdown ? text.replace("|", "\\|") : text.replace('\t', ' ');
  }

  private static boolean isBlank(String text) {
    return text.codePoints()
        .allMatch(c -> (c >= 9 && c <= 13) || c == 0x85 || Character.isSpaceChar(c));
  }

  private static String firstNonempty(JsonNode object, String preferred, String fallback) {
    String value = object.path(preferred).asText("");
    return value.isEmpty() ? object.path(fallback).asText("") : value;
  }
}
