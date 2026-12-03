//go:build integration

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package projectitems

import (
	"context"
	"strconv"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/connectors/github/go"
	"github.com/superdurable/dex-connectors-library/connectors/github/go/githubmock"
	"github.com/superdurable/dex/sdk-go/dex"
)

// TestProjectItemsExampleRunsOnTheGitHubMockWithRealDex runs the example Flow on a real Worker with the
// generated githubmock connection, whose project item listing default serves three pages.
func TestProjectItemsExampleRunsOnTheGitHubMockWithRealDex(t *testing.T) {
	mock := githubmock.New(t, ConnectionName)
	flow, harness := newProjectItemsHarnessWithConnection(t, mock.Connection())
	ctx, cancel := context.WithTimeout(context.Background(), time.Minute)
	defer cancel()
	testRunID := strconv.FormatInt(time.Now().UnixNano(), 10)

	completedFlowID := "github-project-items-mock-completed-" + testRunID
	input := Input{Owner: "octo-org", ProjectNumber: 7, ContentURL: "https://github.com/octocat/hello-world/issues/42",
		FieldUpdates: []FieldUpdate{{FieldName: "Status", SingleSelectOptionName: "In progress"}}}
	_, err := harness.client.StartFlow(ctx, flow, completedFlowID, input, dex.StartFlowOptions{})
	require.NoError(t, err)
	report := completedReport(t, ctx, harness.client, completedFlowID)
	require.Equal(t, StatusCompleted, report.Status)
	require.Equal(t, 1, report.ItemPagesRead, "the default added item is on the first page")
	require.Len(t, report.UpdatedFields, 1)
	require.Equal(t, "Status", report.Item.FieldValues[1].FieldName)

	notListedFlowID := "github-project-items-mock-not-listed-" + testRunID
	mock.AddProjectItem().ForFlow(notListedFlowID).Respond(githubmock.AddProjectItemAdded(github.AddedProjectItem{
		ProjectID: "PVT_kwDOAbCdEs4AAAAB", ItemID: "PVTI_missing", ContentNodeID: "I_kwDOAbCdEs6rdmCq",
	}, nil))
	input.FieldUpdates = nil
	_, err = harness.client.StartFlow(ctx, flow, notListedFlowID, input, dex.StartFlowOptions{})
	require.NoError(t, err)
	report = completedReport(t, ctx, harness.client, notListedFlowID)
	require.Equal(t, StatusItemNotListed, report.Status)
	require.Equal(t, 3, report.ItemPagesRead, "the example follows nextCursor through every mock page")

	unknownFieldFlowID := "github-project-items-mock-unknown-field-" + testRunID
	mock.SetProjectItemField().ForFlow(unknownFieldFlowID).Respond(githubmock.SetProjectItemFieldFieldNotFoundFailure())
	input.FieldUpdates = []FieldUpdate{{FieldName: "Stage", Clear: true}}
	_, err = harness.client.StartFlow(ctx, flow, unknownFieldFlowID, input, dex.StartFlowOptions{})
	require.NoError(t, err)
	result := waitForTerminalFlow(t, ctx, harness.client, unknownFieldFlowID)
	require.Equal(t, dex.FlowFailed, result.Status, "an unwired fieldNotFound branch fails the Flow")

	calls := 0
	for _, call := range mock.SetProjectItemField().Calls() {
		if call.FlowID == completedFlowID {
			calls++
			require.Equal(t, "PVTI_lADOAbCdEs4AAAABzgAAAAE", call.Input.ItemID)
		}
	}
	require.Equal(t, 1, calls)
}
