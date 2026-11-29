// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.greenhouse;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.cfg.*;
import com.fasterxml.jackson.databind.type.LogicalType;

import java.io.IOException;
import java.net.URLDecoder;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class CandidateQueries {
    private static final ObjectMapper WIRE =
            GreenhouseClient.JSON
                    .copy()
                    .enable(MapperFeature.ACCEPT_CASE_INSENSITIVE_PROPERTIES)
                    .disable(
                            DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES,
                            DeserializationFeature.ACCEPT_FLOAT_AS_INT);

    static {
        WIRE.coercionConfigFor(LogicalType.Integer)
                .setCoercion(CoercionInputShape.String, CoercionAction.Fail);
        MutableCoercionConfig strings = WIRE.coercionConfigFor(LogicalType.Textual);
        for (CoercionInputShape shape :
                Arrays.asList(
                        CoercionInputShape.Integer,
                        CoercionInputShape.Float,
                        CoercionInputShape.Boolean))
            strings.setCoercion(shape, CoercionAction.Fail);
    }

    private CandidateQueries() {}

    static final class Get
            extends GreenhouseClient.CandidateQuery<GetCandidateInput, CandidateProfile> {
        Get(GreenhouseClient client) {
            super(client, "getCandidate", new CandidateProfile(0, "", ""));
        }

        String successBranch() {
            return "found";
        }

        String suffix(GetCandidateInput input) {
            if (input == null || input.candidateId <= 0)
                throw new IllegalArgumentException("Invalid candidate ID");
            return "/candidates?fields=id%2Cfirst_name%2Clast_name&ids="
                    + input.candidateId
                    + "&per_page=1";
        }

        CandidateProfile decode(byte[] body, String link, GetCandidateInput input)
                throws IOException {
            List<CandidateProfile> profiles = profiles(body, 1);
            if (profiles.isEmpty()) return null;
            CandidateProfile profile = profiles.get(0);
            if (profile.id != input.candidateId
                    || (blank(profile.firstName) && blank(profile.lastName)))
                throw new IOException("Invalid candidate");
            return profile;
        }
    }

    static final class ListPage
            extends GreenhouseClient.CandidateQuery<ListCandidatesInput, CandidateProfilesPage> {
        ListPage(GreenhouseClient client) {
            super(client, "listCandidates", new CandidateProfilesPage(Collections.emptyList(), ""));
        }

        String successBranch() {
            return "listed";
        }

        String suffix(ListCandidatesInput input) throws IOException {
            if (input == null || input.pageSize < 0 || input.pageSize > 500)
                throw new IllegalArgumentException("Invalid page size");
            if (input.cursor.isEmpty())
                return "/candidates?fields=id%2Cfirst_name%2Clast_name"
                        + (input.pageSize == 0 ? "" : "&per_page=" + input.pageSize);
            if (input.pageSize != 0
                    || blank(input.cursor)
                    || input.cursor.getBytes(StandardCharsets.UTF_8).length > 4096)
                throw new IllegalArgumentException("Invalid cursor");
            return "/candidates?cursor=" + URLEncoder.encode(input.cursor, "UTF-8");
        }

        CandidateProfilesPage decode(byte[] body, String link, ListCandidatesInput input)
                throws IOException {
            return new CandidateProfilesPage(profiles(body, 500), nextCursor(link, client.baseUrl));
        }
    }

    private static boolean blank(String value) {
        return value.codePoints()
                .allMatch(c -> c == 0x85 || Character.isSpaceChar(c) || (c >= 9 && c <= 13));
    }

    static boolean linkContainsToken(String link, String token) throws IOException {
        if (link.contains(token)) return true;
        if (link.indexOf('%') < 0) return false;
        for (String field : link.split("[,;&]")) {
            try {
                if (URLDecoder.decode(field, "UTF-8").contains(token)) return true;
            } catch (IllegalArgumentException malformed) {
                /* An unrelated link can contain an invalid escape. */
            }
        }
        return false;
    }

    private static String nextCursor(String link, String base) throws IOException {
        for (String entry : link.split(",")) {
            String[] parts = entry.trim().split(";", -1);
            if (parts.length != 2 || !parts[1].trim().equals("rel=\"next\"")) continue;
            String target = parts[0].trim(), prefix = "<" + base + "/candidates?";
            if (!target.startsWith(prefix) || !target.endsWith(">"))
                throw new IOException("Invalid Harvest next link");
            String query = target.substring(prefix.length(), target.length() - 1).split("#", 2)[0];
            String cursor = null;
            for (String pair : query.split("&")) {
                if (pair.isEmpty()) continue;
                String[] field = pair.split("=", 2);
                if (!URLDecoder.decode(field[0], "UTF-8").equals("cursor"))
                    throw new IOException("Invalid Harvest cursor");
                String value = field.length == 2 ? URLDecoder.decode(field[1], "UTF-8") : "";
                if (cursor == null) cursor = value;
            }
            if (cursor == null || cursor.isEmpty()) throw new IOException("Missing Harvest cursor");
            return cursor;
        }
        return "";
    }

    private static List<CandidateProfile> profiles(byte[] body, int limit) throws IOException {
        WireProfile[] rows =
                WIRE.readValue(new String(body, StandardCharsets.UTF_8), WireProfile[].class);
        if (rows == null || rows.length > limit) throw new IOException("Invalid candidate list");
        List<CandidateProfile> profiles = new ArrayList<>(rows.length);
        for (WireProfile row : rows) {
            if (row == null || row.id <= 0) throw new IOException("Invalid candidate ID");
            profiles.add(
                    new CandidateProfile(
                            row.id,
                            row.first_name == null ? "" : row.first_name,
                            row.last_name == null ? "" : row.last_name));
        }
        return profiles;
    }

    private static class WireProfile {
        public long id;
        public String first_name, last_name;
    }
}
