// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jdlogistics;

import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpRequest;

import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.*;
import java.time.format.DateTimeFormatter;
import java.util.*;

final class SignedRequest {
    static ProviderHttpRequest build(
            String endpoint, Credentials account, QueryWaybillTraceInput input, Instant now)
            throws IOException {
        String timestamp =
                DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss", Locale.ROOT)
                        .withZone(ZoneOffset.ofHours(8))
                        .format(now);
        String path = "/ecap/v1/orders/trace/query";
        String body =
                "[{\"waybillCode\":"
                        + quote(input.waybillNo)
                        + ",\"orderOrigin\":1,\"customerCode\":"
                        + quote(account.customerCode)
                        + "}]";
        String secret = account.appSecret.reveal();
        String canonical =
                secret
                        + "access_token"
                        + account.accessToken.reveal()
                        + "app_key"
                        + account.appKey
                        + "method"
                        + path
                        + "param_json"
                        + body
                        + "timestamp"
                        + timestamp
                        + "v2.0"
                        + secret;
        Map<String, String> fields = new TreeMap<>();
        fields.put("access_token", account.accessToken.reveal());
        fields.put("app_key", account.appKey);
        fields.put("timestamp", timestamp);
        fields.put("sign", hex(digest(canonical)));
        fields.put("v", "2.0");
        fields.put("LOP-DN", "ECAP");
        return ProviderHttpRequest.newBuilder("POST", endpoint + path + "?" + form(fields))
                .header("Content-Type", "application/json;charset=UTF-8")
                .header("Accept", "application/json")
                .body(body.getBytes(StandardCharsets.UTF_8))
                .build();
    }

    private static String quote(String value) throws IOException {
        return JDLogisticsClient.JSON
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

    private static String hex(byte[] digest) {
        StringBuilder result = new StringBuilder();
        for (byte b : digest) result.append(String.format(Locale.ROOT, "%02X", b));
        return result.toString();
    }
}
