// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oceanbase;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.Arrays;

final class RecordedNonce {
    private final byte[] block;
    private int offset;

    RecordedNonce(String seed) throws NoSuchAlgorithmException {
        MessageDigest hash = MessageDigest.getInstance("SHA-256");
        hash.update(seed.getBytes(StandardCharsets.UTF_8));
        block = hash.digest(new byte[8]);
    }

    synchronized byte[] next() {
        if (offset >= block.length) throw new AssertionError("unexpected extra random draw");
        byte[] bytes = Arrays.copyOfRange(block, offset, offset + 16);
        offset += 16;
        return bytes;
    }
}
