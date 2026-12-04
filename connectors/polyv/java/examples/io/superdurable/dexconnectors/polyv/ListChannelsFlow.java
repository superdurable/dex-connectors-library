// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.polyv;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.polyv.ChannelSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List live channel IDs available to the account. */
public final class ListChannelsFlow implements Flow<ListChannelsInput> {
    private final QueryStep<
                    ListChannelsInput, ListChannelsInput, ListChannelsOutput, ListChannelsResult>
            query;
    private final ReturnListChannelsOutput complete = new ReturnListChannelsOutput();

    /** Bind the Polyv query when the Worker registers this Flow. */
    public ListChannelsFlow(Query<ListChannelsInput, ListChannelsOutput> operation) {
        query =
                new QueryStep<
                        ListChannelsInput,
                        ListChannelsInput,
                        ListChannelsOutput,
                        ListChannelsResult>(
                        ChannelSteps.newListChannelsStep(
                                        "ListChannels",
                                        ListChannelsInput.class,
                                        new StepAnnotations(
                                                "polyv",
                                                "Polyv",
                                                "List live channel IDs available to the account."),
                                        operation,
                                        new ConnectionRef("polyv", "polyv"),
                                        input -> input)
                                .branch("listed", ReturnListChannelsOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaPolyvListChannels";
    }

    @Override
    public StepList<ListChannelsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:polyv group-label:"Polyv"
    // dex:explanation text:"Return the listChannels result."
    public static final class ReturnListChannelsOutput implements Step<ListChannelsResult> {
        @Override
        public Class<ListChannelsResult> getInputType() {
            return ListChannelsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListChannelsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
