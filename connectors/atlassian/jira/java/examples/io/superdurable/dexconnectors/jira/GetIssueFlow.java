// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.List;

/** Read one Jira issue and return its plain-text description. */
public final class GetIssueFlow implements Flow<GetIssueFlow.Lookup> {
    private static final String CONNECTION_NAME = "jira";
    private final Query<GetIssueInput, Issue> operation;

    /** Bind this Flow to the example's static Jira connection. */
    public GetIssueFlow(Query<GetIssueInput, Issue> operation) {
        this.operation = operation;
    }

    @Override public String getFlowType() {
        return "JavaJiraGetIssue";
    }

    @Override public StepList<Lookup> getSteps() {
        return StepList.startStep(new ReadIssue(operation));
    }

    @Override public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input for the Jira lookup example. */
    public static final class Lookup {
        /** Issue key such as OPS-43 or a numeric issue ID. */
        public String issueIdOrKey;

        /** Optional field IDs returned with the standard issue fields. */
        public List<String> additionalFields;

        /** Create an input for the Dex JSON decoder. */
        public Lookup() {}
    }

    // dex:group group-id:jira-issues group-label:"Jira issues"
    // dex:explanation text:"Read one Jira issue and return its plain-text description."
    public static final class ReadIssue implements Step<Lookup> {
        private final Query<GetIssueInput, Issue> operation;

        ReadIssue(Query<GetIssueInput, Issue> operation) {
            this.operation = operation;
        }

        @Override public Class<Lookup> getInputType() { return Lookup.class; }

        @Override public StepOptions getStepOptions() {
            return JiraExampleSteps.stepOptions(operation.definition().getStepDefaults());
        }

        @Override public StepDecision execute(Context context, Lookup input) {
            Call call = Call.forStep(context, new ConnectionRef("atlassian", CONNECTION_NAME),
                    operation.definition().getOperation(), 1);
            GetIssueInput request = new GetIssueInput(input.issueIdOrKey, input.additionalFields);
            QueryResult<Issue> result = JiraExampleSteps.run(operation, call, request);
            if (!"found".equals(result.getBranch())) {
                return StepDecision.forceFail("Jira selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
