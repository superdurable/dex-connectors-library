// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tiankechat;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.tiankechat.TiankeChatSteps.*;

/** Read the knowledge entry metadata. */
public final class ListKnowledgeEntriesFlow implements Flow<ListKnowledgeEntriesInput> {
    private final QueryStep<
                    ListKnowledgeEntriesInput,
                    ListKnowledgeEntriesInput,
                    ListKnowledgeEntriesOutput,
                    KnowledgePageResult>
            query;
    private final ReturnKnowledgeEntries complete = new ReturnKnowledgeEntries();

    /** Bind the TiankeChat query when the Worker registers this Flow. */
    public ListKnowledgeEntriesFlow(
            Query<ListKnowledgeEntriesInput, ListKnowledgeEntriesOutput> operation) {
        query =
                new QueryStep<
                        ListKnowledgeEntriesInput,
                        ListKnowledgeEntriesInput,
                        ListKnowledgeEntriesOutput,
                        KnowledgePageResult>(
                        TiankeChatSteps.newListKnowledgeEntriesStep(
                                        "ListKnowledgeEntries",
                                        ListKnowledgeEntriesInput.class,
                                        new StepAnnotations(
                                                "tiankechat",
                                                "TiankeChat",
                                                "Read the knowledge entry metadata."),
                                        operation,
                                        new ConnectionRef("tiankechat", "tiankechat"),
                                        input -> input)
                                .branch("listed", ReturnKnowledgeEntries.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaTiankeChatListKnowledgeEntries";
    }

    @Override
    public StepList<ListKnowledgeEntriesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:tiankechat group-label:"TiankeChat"
    // dex:explanation text:"Return the knowledge entry metadata."
    public static final class ReturnKnowledgeEntries implements Step<KnowledgePageResult> {
        @Override
        public Class<KnowledgePageResult> getInputType() {
            return KnowledgePageResult.class;
        }

        @Override
        public StepDecision execute(Context context, KnowledgePageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
