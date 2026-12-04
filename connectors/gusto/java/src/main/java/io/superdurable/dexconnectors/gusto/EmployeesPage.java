// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gusto;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** Employees from one page in provider order. */
public final class EmployeesPage {
    /** Employees on this page, possibly empty. */
    public final List<Employee> employees;

    /** Construct a EmployeesPage value for a Dex Flow. */
    @JsonCreator
    public EmployeesPage(@JsonProperty("employees") List<Employee> employees) {
        this.employees = employees;
    }
}
