// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gusto;

import com.fasterxml.jackson.annotation.*;

/** Selected identity and contact fields for one employee. */
public final class Employee {
    /** Employee UUID with the casing supplied by Gusto. */
    public final String employeeId;

    /** Given name as supplied by Gusto. */
    public final String firstName;

    /** Family name as supplied by Gusto. */
    public final String lastName;

    /** Personal email, or an empty string when absent. */
    public final String email;

    /** UUID of the employing company. */
    public final String companyId;

    /** Construct a Employee value for a Dex Flow. */
    @JsonCreator
    public Employee(
            @JsonProperty("employeeId") String employeeId,
            @JsonProperty("firstName") String firstName,
            @JsonProperty("lastName") String lastName,
            @JsonProperty("email") String email,
            @JsonProperty("companyId") String companyId) {
        this.employeeId = employeeId;
        this.firstName = firstName;
        this.lastName = lastName;
        this.email = email;
        this.companyId = companyId;
    }
}
