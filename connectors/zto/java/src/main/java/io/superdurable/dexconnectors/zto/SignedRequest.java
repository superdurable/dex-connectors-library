// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zto;

import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpRequest;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.*;
import java.util.*;

final class SignedRequest {
    static ProviderHttpRequest build(
            String endpoint, Credentials account, QueryWaybillTraceInput input) throws IOException {
        String body = "{\"billCode\":" + quote(input.billCode) + "}";
        return ProviderHttpRequest.newBuilder(
                        "POST", endpoint + "/zto.merchant.waybill.track.query")
                .header("Content-Type", "application/json")
                .header("Accept", "application/json")
                .header("X-Appkey", account.appKey)
                .header(
                        "X-Datadigest",
                        Base64.getEncoder()
                                .encodeToString(digest(body + account.appSecret.reveal())))
                .body(body.getBytes(StandardCharsets.UTF_8))
                .build();
    }

    private static String quote(String value) throws IOException {
        return ZTOClient.JSON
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
}
