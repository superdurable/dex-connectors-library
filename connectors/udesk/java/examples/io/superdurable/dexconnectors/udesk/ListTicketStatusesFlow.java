// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.udesk;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.udesk.UdeskSteps.*;

/** Read the ticket status list. */
public final class ListTicketStatusesFlow implements Flow<ListTicketStatusesFlow.StatusFilter> {
    /** Optional enabled-state filter supplied when starting the Flow. */
    public static final class StatusFilter {
        private java.util.Optional<Boolean> enabledOnly = java.util.Optional.empty();

        /** Return the selected state, or null for both states. */
        public Boolean getEnabledOnly() {
            return enabledOnly.orElse(null);
        }

        /** Read the optional enabled-state field from the Flow input. */
        public void setEnabledOnly(Boolean value) {
            enabledOnly = java.util.Optional.ofNullable(value);
        }
    }

    private final QueryStep<
                    StatusFilter,
                    ListTicketStatusesInput,
                    ListTicketStatusesOutput,
                    ListTicketStatusesResult>
            query;
    private final ReturnStatuses complete = new ReturnStatuses();

    /** Bind the Udesk query when the Worker registers this Flow. */
    public ListTicketStatusesFlow(
            Query<ListTicketStatusesInput, ListTicketStatusesOutput> operation) {
        query =
                new QueryStep<
                        StatusFilter,
                        ListTicketStatusesInput,
                        ListTicketStatusesOutput,
                        ListTicketStatusesResult>(
                        UdeskSteps.newListTicketStatusesStep(
                                        "ListTicketStatuses",
                                        StatusFilter.class,
                                        new StepAnnotations(
                                                "udesk", "Udesk", "Read the ticket status list."),
                                        operation,
                                        new ConnectionRef("udesk", "udesk"),
                                        input ->
                                                new ListTicketStatusesInput(input.getEnabledOnly()))
                                .branch("listed", ReturnStatuses.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaUdeskListTicketStatuses";
    }

    @Override
    public StepList<StatusFilter> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:udesk group-label:"Udesk"
    // dex:explanation text:"Return the ticket status list."
    public static final class ReturnStatuses implements Step<ListTicketStatusesResult> {
        @Override
        public Class<ListTicketStatusesResult> getInputType() {
            return ListTicketStatusesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListTicketStatusesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
