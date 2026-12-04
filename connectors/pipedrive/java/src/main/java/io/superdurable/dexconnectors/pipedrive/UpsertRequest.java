// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import java.io.IOException;
import java.net.InetAddress;
import java.net.UnknownHostException;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.Pattern;

final class UpsertRequest {
    private static final Pattern EDGE_WHITESPACE = Pattern.compile("(?U)^\\s+|\\s+$");
    private static final String MAIL_SPECIALS = "()<>[]:;@\\,\"";
    final String objectType;
    final SearchObjectsInput searchInput;
    final String searchPath;
    final byte[] createBody;
    final byte[] updateBody;

    private UpsertRequest(UpsertObjectInput input, byte[] createBody, byte[] updateBody) {
        this.objectType = input.objectType;
        this.searchInput =
                new SearchObjectsInput(
                        input.objectType,
                        input.idValue,
                        Collections.singletonList(input.idProperty),
                        true,
                        "",
                        "",
                        null,
                        50,
                        "");
        this.searchPath = ReadRequest.search(searchInput);
        this.createBody = createBody;
        this.updateBody = updateBody;
    }

    static UpsertRequest build(UpsertObjectInput input) throws IOException {
        if (input == null) throw invalid();
        ObjectNode body = WriteFields.body(input.fields, input.customFields);
        byte[] update = body.isEmpty() ? null : PipedriveClient.JSON.writeValueAsBytes(body);
        if ("persons".equals(input.objectType) && "email".equals(input.idProperty)) {
            JsonNode name = body.path("name");
            if (!validEmail(input.idValue)
                    || input.fields.containsKey("emails")
                    || !name.isTextual()
                    || trim(name.textValue()).isEmpty()) throw invalid();
            body.putArray("emails")
                    .addObject()
                    .put("value", input.idValue)
                    .put("primary", true)
                    .put("label", "work");
        } else if ("organizations".equals(input.objectType) && "name".equals(input.idProperty)) {
            if (input.idValue.isEmpty()
                    || !input.idValue.equals(trim(input.idValue))
                    || input.idValue.codePointCount(0, input.idValue.length()) > 255
                    || input.fields.containsKey("name")) throw invalid();
            body.put("name", input.idValue);
        } else {
            throw invalid();
        }
        return new UpsertRequest(input, PipedriveClient.JSON.writeValueAsBytes(body), update);
    }

    boolean isIdentityOf(CRMObject object) {
        if ("organizations".equals(objectType)) return sameIdentity(object.name);
        return object.emails.stream().anyMatch(this::sameIdentity);
    }

    private boolean sameIdentity(String value) {
        String candidate = trim(value);
        String identity = searchInput.term;
        int[] left = candidate.codePoints().toArray();
        int[] right = identity.codePoints().toArray();
        if (left.length != right.length) return false;
        for (int index = 0; index < left.length; index++) {
            if (fold(left[index]) != fold(right[index])) return false;
        }
        return true;
    }

    private static int fold(int ch) {
        if (ch == 0x130 || ch == 0x131) return ch;
        return Character.toLowerCase(Character.toUpperCase(ch));
    }

    private static String trim(String text) {
        return EDGE_WHITESPACE.matcher(text).replaceAll("");
    }

    private static boolean validEmail(String value) {
        if (value.getBytes(StandardCharsets.UTF_8).length > 254
                || !StandardCharsets.UTF_8.newEncoder().canEncode(value)) return false;
        int separator = value.indexOf('@');
        if (separator <= 0 || separator != value.lastIndexOf('@')) return false;
        String localPart = value.substring(0, separator);
        String domain = value.substring(separator + 1);
        if (!validDotAtom(localPart)) return false;
        if (domain.startsWith("[") && domain.endsWith("]"))
            return numericDomain(domain.substring(1, domain.length() - 1));
        return validDotAtom(domain);
    }

    private static boolean validDotAtom(String value) {
        return !value.isEmpty()
                && !value.startsWith(".")
                && !value.endsWith(".")
                && !value.contains("..")
                && value.codePoints()
                        .allMatch(
                                ch ->
                                        ch >= 0x80
                                                || (ch >= 0x21
                                                        && ch <= 0x7e
                                                        && MAIL_SPECIALS.indexOf(ch) < 0));
    }

    private static boolean numericDomain(String value) {
        if (value.matches("[0-9A-Fa-f:.]+") && value.indexOf(':') >= 0) {
            try {
                InetAddress.getByName(value);
                return true;
            } catch (UnknownHostException invalid) {
                return false;
            }
        }
        String[] octets = value.split("\\.", -1);
        if (octets.length != 4) return false;
        for (String octet : octets) {
            if (!octet.matches("0|[1-9][0-9]{0,2}") || Integer.parseInt(octet) > 255) return false;
        }
        return true;
    }

    private static IllegalArgumentException invalid() {
        return new IllegalArgumentException("Invalid Pipedrive upsert identity or field values");
    }
}
