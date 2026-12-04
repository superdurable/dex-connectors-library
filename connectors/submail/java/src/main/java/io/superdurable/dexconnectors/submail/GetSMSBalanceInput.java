// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.submail;

/** The public SMS balance lookup takes an empty object. */
@com.fasterxml.jackson.databind.annotation.JsonSerialize
public final class GetSMSBalanceInput {
    /** Create the empty input for an SMS balance lookup. */
    public GetSMSBalanceInput() {}
}
