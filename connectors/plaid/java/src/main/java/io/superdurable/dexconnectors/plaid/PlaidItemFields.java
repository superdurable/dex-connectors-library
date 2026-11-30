// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.plaid;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.MissingNode;

import java.util.*;

final class PlaidItemFields {
    private PlaidItemFields() {}

    static boolean validId(String id) {
        return id != null && id.matches("[A-Za-z0-9_-]{1,128}");
    }

    static JsonNode field(JsonNode object, String name) {
        Iterator<Map.Entry<String, JsonNode>> fields = object.fields();
        JsonNode result = MissingNode.getInstance();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> member = fields.next();
            if (name.equalsIgnoreCase(member.getKey())) result = member.getValue();
        }
        return result;
    }

    private static String optionalString(JsonNode object, String key) {
        JsonNode value = field(object, key);
        return value.isMissingNode() || value.isNull() ? "" : value.textValue();
    }

    static ItemSummary item(JsonNode fields) {
        JsonNode item = field(fields, "item"), products = field(item, "products");
        String id = field(item, "item_id").textValue(),
                institution = optionalString(item, "institution_id");
        if (!validId(id) || institution == null || !products.isArray()) return null;
        List<String> enabled = new ArrayList<>();
        for (JsonNode product : products) {
            if (!product.isTextual() || product.textValue().isEmpty()) return null;
            enabled.add(product.textValue());
        }
        return new ItemSummary(id, institution, enabled);
    }

    static AccountsSnapshot accounts(GetAccountsInput input, JsonNode fields) {
        JsonNode entries = field(fields, "accounts");
        if (!input.itemId.equals(field(field(fields, "item"), "item_id").textValue())
                || !entries.isArray()) return null;
        List<AccountSummary> accounts = new ArrayList<>();
        for (JsonNode entry : entries) {
            String id = field(entry, "account_id").textValue(),
                    type = field(entry, "type").textValue(),
                    subtype = optionalString(entry, "subtype");
            if (blank(id) || blank(type) || subtype == null) return null;
            accounts.add(new AccountSummary(id, type, subtype));
        }
        return new AccountsSnapshot(input.itemId, accounts);
    }

    private static boolean blank(String value) {
        return value == null
                || value.codePoints()
                        .allMatch(
                                c ->
                                        Character.isWhitespace(c)
                                                || Character.isSpaceChar(c)
                                                || c == 0x85);
    }
}
