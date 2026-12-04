// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import java.net.InetAddress;
import java.net.URI;
import java.net.UnknownHostException;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.regex.Pattern;

final class MessageRequests {
    private static final Set<String> WELL_KNOWN_FOLDERS = Collections.unmodifiableSet(new HashSet<>(Arrays.asList(
            "archive", "clutter", "conflicts", "conversationhistory", "deleteditems", "drafts", "inbox",
            "junkemail", "localfailures", "msgfolderroot", "outbox", "recoverableitemsdeletions", "scheduled",
            "searchfolders", "sentitems", "serverfailures", "syncissues")));
    private static final Pattern GRAPH_ID = Pattern.compile("[A-Za-z0-9=+_-]{1,1024}");
    private static final String ADDRESS_ATOM = "[A-Za-z0-9!#$%&'*+/=?^_`{|}~\\-\\x{80}-\\x{10FFFF}]+";
    private static final Pattern ADDRESS_PART = Pattern.compile(ADDRESS_ATOM + "(?:\\." + ADDRESS_ATOM + ")*");
    private static final Pattern IPV4_COMPONENT = Pattern.compile("0|[1-9][0-9]{0,2}");
    private static final Pattern IPV6_LITERAL = Pattern.compile("[0-9A-Fa-f:.]+");
    private static final Instant EARLIEST_RECEIVED = Instant.parse("1900-01-01T00:00:00Z");
    private static final String SUMMARY_PROPERTIES =
            "id,conversationId,internetMessageId,parentFolderId,subject,from,sender,replyTo,toRecipients,"
                    + "ccRecipients,receivedDateTime,sentDateTime,isRead,isDraft,flag,categories,importance,"
                    + "hasAttachments,bodyPreview";

    private MessageRequests() {}

    static Search search(SearchMessagesInput input) {
        String folder = resolveFolder(input.folder);
        if (!input.pageCursor.isEmpty()) {
            return new Search(folder, "", Collections.emptyMap(), nextPage(input.pageCursor));
        }
        int limit = input.limit == 0 ? 10 : input.limit;
        if (limit < 1 || limit > 50) throw new IllegalArgumentException("limit must be between 1 and 50");
        Map<String, String> query = new LinkedHashMap<>();
        query.put("$filter", messageFilter(input));
        query.put("$orderby", "receivedDateTime desc");
        query.put("$top", Integer.toString(limit));
        query.put("$select", SUMMARY_PROPERTIES);
        return new Search(folder, "/mailFolders/" + folder + "/messages",
                Collections.unmodifiableMap(query), null);
    }

    static String messageId(String value) {
        String id = strip(value);
        if (!isGraphId(id)) throw new IllegalArgumentException("messageId must be a Microsoft Graph message ID");
        return id;
    }

    static Map<String, String> messageProperties() {
        return Collections.singletonMap("$select", SUMMARY_PROPERTIES + ",bccRecipients,body,webLink");
    }

    static Map<String, String> attachmentProperties() {
        return Collections.singletonMap("$select", "id,name,contentType,size,isInline");
    }

    static URI nextPage(String link) {
        if (link.isEmpty() || link.getBytes(StandardCharsets.UTF_8).length > 4096) {
            throw new IllegalArgumentException("Microsoft Graph page cursor is missing or too long");
        }
        URI uri;
        try {
            uri = URI.create(link);
        } catch (IllegalArgumentException malformed) {
            throw new IllegalArgumentException("Microsoft Graph page cursor is malformed");
        }
        String path = uri.getPath();
        if (!"https".equals(uri.getScheme()) || !"graph.microsoft.com".equals(uri.getRawAuthority())
                || uri.getRawFragment() != null || path == null || !path.startsWith("/v1.0/")
                || !path.toLowerCase(Locale.ROOT).endsWith("/messages") || path.contains("..")) {
            throw new IllegalArgumentException("Microsoft Graph page cursor must target a v1.0 messages collection");
        }
        return uri;
    }

    static boolean isGraphId(String value) {
        return GRAPH_ID.matcher(value).matches();
    }

    static String strip(String value) {
        int start = 0;
        int end = value.length();
        while (start < end && isSpace(value.charAt(start))) start++;
        while (start < end && isSpace(value.charAt(end - 1))) end--;
        return value.substring(start, end);
    }

    private static boolean isSpace(char value) {
        return Character.isSpaceChar(value) || value >= '\t' && value <= '\r' || value == 0x85;
    }

    private static String resolveFolder(String folder) {
        String name = strip(folder);
        return name.isEmpty() ? "inbox" : checkedFolderName(name);
    }

    static String requiredFolder(String folder) {
        return checkedFolderName(strip(folder));
    }

    private static String checkedFolderName(String name) {
        String lower = name.toLowerCase(Locale.ROOT);
        if (WELL_KNOWN_FOLDERS.contains(lower)) return lower;
        if (!isGraphId(name)) throw new IllegalArgumentException("folder must be a Microsoft Graph folder ID or name");
        return name;
    }

    private static String messageFilter(SearchMessagesInput input) {
        Instant after = input.receivedAfter == null ? EARLIEST_RECEIVED : filterTime(input.receivedAfter);
        List<String> clauses = new ArrayList<>();
        clauses.add("receivedDateTime ge " + after);
        if (input.receivedBefore != null) {
            Instant before = filterTime(input.receivedBefore);
            if (!before.isAfter(after)) throw new IllegalArgumentException("receivedBefore must be later than receivedAfter");
            clauses.add("receivedDateTime lt " + before);
        }
        String sender = strip(input.from);
        if (!sender.isEmpty()) {
            if (!isBareAddress(sender)) throw new IllegalArgumentException("from must be a bare email address");
            clauses.add("from/emailAddress/address eq " + quote(sender));
        }
        if (input.isUnread) clauses.add("isRead eq false");
        String subject = strip(input.subjectContains);
        if (!subject.isEmpty()) {
            if (subject.codePointCount(0, subject.length()) > 255
                    || subject.codePoints().anyMatch(character -> character < 32 || character == 127)) {
                throw new IllegalArgumentException("subjectContains must be one line of at most 255 characters");
            }
            clauses.add("contains(subject," + quote(subject) + ")");
        }
        return String.join(" and ", clauses);
    }

    private static Instant filterTime(String value) {
        try {
            return OffsetDateTime.parse(value).toInstant().truncatedTo(ChronoUnit.SECONDS);
        } catch (java.time.DateTimeException malformed) {
            throw new IllegalArgumentException("message time filters must use RFC 3339");
        }
    }

    static boolean isBareAddress(String value) {
        int separator = value.indexOf('@');
        if (separator <= 0 || !ADDRESS_PART.matcher(value.substring(0, separator)).matches()) return false;
        String domain = value.substring(separator + 1);
        if (ADDRESS_PART.matcher(domain).matches()) return true;
        if (!domain.startsWith("[") || !domain.endsWith("]")) return false;
        String literal = domain.substring(1, domain.length() - 1);
        if (literal.indexOf(':') >= 0 && IPV6_LITERAL.matcher(literal).matches()) {
            try {
                // A colon and numeric characters force the JDK's literal address parser.
                InetAddress.getByName(literal);
                return true;
            } catch (UnknownHostException malformedAddress) {
                return false;
            }
        }
        String[] components = literal.split("\\.", -1);
        return components.length == 4 && Arrays.stream(components).allMatch(component ->
                IPV4_COMPONENT.matcher(component).matches() && Integer.parseInt(component) <= 255);
    }

    private static String quote(String value) {
        return "'" + value.replace("'", "''") + "'";
    }

    static final class Search {
        final String folder;
        final String path;
        final Map<String, String> query;
        final URI cursor;

        Search(String folder, String path, Map<String, String> query, URI cursor) {
            this.folder = folder;
            this.path = path;
            this.query = query;
            this.cursor = cursor;
        }
    }
}
