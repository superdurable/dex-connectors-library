// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaidi100;

import io.superdurable.dexconnectors.sdk.SecretString;

/** Account credentials resolved before each tracking request. */
public final class Credentials {
    /**
     * Secret customer authorization code from
     * https://api.kuaidi100.com/manager/v2/myinfo/enterprise > 我的信息 (My Information) > 企业信息
     * (Enterprise Information).
     */
    public final SecretString customer;

    /**
     * Secret key paired with customer from https://api.kuaidi100.com/manager/v2/myinfo/enterprise >
     * 我的信息 (My Information) > 企业信息 (Enterprise Information).
     */
    public final SecretString key;

    /** Bind the paired credentials supplied by the provider. */
    public Credentials(SecretString customer, SecretString key) {
        this.customer = customer;
        this.key = key;
    }
}
