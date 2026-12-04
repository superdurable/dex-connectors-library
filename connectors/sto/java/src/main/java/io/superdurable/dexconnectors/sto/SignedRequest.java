// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sto;

import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpRequest;

import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.*;
import java.util.*;

final class SignedRequest {
    static ProviderHttpRequest build(
            String endpoint, Credentials account, QueryWaybillTraceInput input) throws IOException {
        String content = "{\"waybillNoList\":[" + quote(input.waybillNo) + "]}";
        Map<String, String> fields = new TreeMap<>();
        fields.put("api_name", "STO_TRACE_QUERY_COMMON");
        fields.put("content", content);
        fields.put(
                "data_digest",
                Base64.getEncoder().encodeToString(digest(content + account.appSecret.reveal())));
        fields.put("from_appkey", account.appKey);
        fields.put("from_code", account.fromCode);
        fields.put("to_code", "sto_trace_query");
        fields.put("to_appkey", "sto_trace_query");
        return ProviderHttpRequest.newBuilder("POST", endpoint)
                .header("Content-Type", "application/x-www-form-urlencoded")
                .header("Accept", "application/json")
                .body(form(fields).getBytes(StandardCharsets.UTF_8))
                .build();
    }

    private static String quote(String value) throws IOException {
        return STOClient.JSON
                .writeValueAsString(value)
                .replace("&", "\\u0026")
                .replace("<", "\\u003c")
                .replace(">", "\\u003e");
    }

    private static byte[] digest(String value) {
        try {
            return MessageDigest.getInstance("MD5").digest(value.getBytes(StandardCharsets.UTF_8));
        } catch (NoSuchAlgorithmException unavailable) {
            throw new IllegalStateException("MD5 signing unavailable", unavailable);
        }
    }

    private static String form(Map<String, String> fields) throws IOException {
        StringJoiner encoded = new StringJoiner("&");
        for (Map.Entry<String, String> entry : fields.entrySet())
            encoded.add(
                    URLEncoder.encode(entry.getKey(), "UTF-8")
                            + "="
                            + URLEncoder.encode(entry.getValue(), "UTF-8"));
        return encoded.toString();
    }
}
