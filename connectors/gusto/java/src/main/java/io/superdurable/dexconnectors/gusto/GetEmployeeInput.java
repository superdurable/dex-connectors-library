// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gusto;

import com.fasterxml.jackson.annotation.*;

/** Identifies one employee in the authorized company. */
public final class GetEmployeeInput {
    /** Employee UUID from the employee list or webhook. */
    public final String employeeId;

    /** Construct a GetEmployeeInput value for a Dex Flow. */
    @JsonCreator
    public GetEmployeeInput(@JsonProperty("employeeId") String employeeId) {
        this.employeeId = employeeId;
    }
}
