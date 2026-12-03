//go:build integration

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package projectitems

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/connectors/github/go"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"github.com/superdurable/dex/blob-cache-go/blobcache"
	"github.com/superdurable/dex/sdk-go/dex"
)

const (
	integrationToken = "github-integration-token"
	fakeProjectID    = "PVT_fakeProject"
	issueURL         = "https://github.com/octocat/hello-world/issues/42"
)

// TestProjectItemsExampleAddsSetsAndReadsBackTheItemWithRealDex adds an issue to a project that already
// holds 60 items, sets four fields, and finds the item's values on the second page. A second run with the
// same issue gets the same item.
func TestProjectItemsExampleAddsSetsAndReadsBackTheItemWithRealDex(t *testing.T) {
	provider := newProjectProvider(t)
	provider.addItems(60)
	flow, harness := newProjectItemsHarness(t, provider.URL, github.ProjectsAuthMethodID)
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Minute)
	defer cancel()
	flowID := "github-project-items-set-" + strconv.FormatInt(time.Now().UnixNano(), 10)
	notes, estimate := "Needs a design review", 3.5
	input := Input{Owner: "octo-org", ProjectNumber: 7, ContentURL: issueURL, FieldUpdates: []FieldUpdate{
		{FieldName: "Status", SingleSelectOptionName: "In progress"},
		{FieldName: "Estimate", Number: &estimate},
		{FieldName: "Target date", Date: "2026-04-30"},
		{FieldName: "Notes", Text: &notes},
	}}

	_, err := harness.client.StartFlow(ctx, flow, flowID, input, dex.StartFlowOptions{})
	require.NoError(t, err)
	report := completedReport(t, ctx, harness.client, flowID)
	require.Equal(t, StatusCompleted, report.Status)
	require.Equal(t, "PVTI_item61", report.AddedItem.ItemID)
	require.Len(t, report.UpdatedFields, 4)
	require.Equal(t, "47fc9ee4", report.UpdatedFields[0].SingleSelectOptionID)
	require.Equal(t, 2, report.ItemPagesRead, "the new item is the 61st, on the second page of 50")
	require.Equal(t, issueURL, report.Item.URL)
	require.Equal(t, []github.ProjectItemFieldValue{
		{FieldID: "PVTF_title", FieldName: "Title", Kind: github.ProjectFieldKindText, Text: "Crash when saving an empty draft"},
		{FieldID: "PVTSSF_status", FieldName: "Status", Kind: github.ProjectFieldKindSingleSelect, SingleSelectOptionName: "In progress", SingleSelectOptionID: "47fc9ee4"},
		{FieldID: "PVTF_estimate", FieldName: "Estimate", Kind: github.ProjectFieldKindNumber, Number: &estimate},
		{FieldID: "PVTF_target", FieldName: "Target date", Kind: github.ProjectFieldKindDate, Date: "2026-04-30"},
		{FieldID: "PVTF_notes", FieldName: "Notes", Kind: github.ProjectFieldKindText, Text: notes},
	}, report.Item.FieldValues)

	repeatedFlowID := flowID + "-repeat"
	input.FieldUpdates = nil
	_, err = harness.client.StartFlow(ctx, flow, repeatedFlowID, input, dex.StartFlowOptions{})
	require.NoError(t, err)
	repeated := completedReport(t, ctx, harness.client, repeatedFlowID)
	require.Equal(t, "PVTI_item61", repeated.AddedItem.ItemID, "adding the same issue again returns its item")
	require.Equal(t, 61, provider.itemCount())
	encoded, err := json.Marshal(report)
	require.NoError(t, err)
	require.NotContains(t, string(encoded), integrationToken)
}

// TestProjectItemsExampleSendsTheSameValueAgainAfterA502WithRealDex applies the first field update but
// answers 502, so Dex retries the Step and sends the same value again.
func TestProjectItemsExampleSendsTheSameValueAgainAfterA502WithRealDex(t *testing.T) {
	provider := newProjectProvider(t)
	provider.applyThenFailFieldUpdates(1)
	flow, harness := newProjectItemsHarness(t, provider.URL, github.ProjectsAuthMethodID)
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Minute)
	defer cancel()
	flowID := "github-project-items-retry-" + strconv.FormatInt(time.Now().UnixNano(), 10)
	input := Input{Owner: "octo-org", ProjectNumber: 7, ContentURL: issueURL, FieldUpdates: []FieldUpdate{{FieldName: "Status", SingleSelectOptionName: "Done"}}}

	_, err := harness.client.StartFlow(ctx, flow, flowID, input, dex.StartFlowOptions{})
	require.NoError(t, err)
	report := completedReport(t, ctx, harness.client, flowID)
	require.Equal(t, StatusCompleted, report.Status)
	require.Equal(t, []string{`{"singleSelectOptionId":"98236657"}`, `{"singleSelectOptionId":"98236657"}`}, provider.sentFieldValues(),
		"the retry repeats the absolute value")
	require.Equal(t, "Done", report.Item.FieldValues[1].SingleSelectOptionName)
}

// TestProjectItemsExampleFailsOnAnUnknownFieldWithoutWritingWithRealDex shows the unwired optional
// fieldNotFound branch failing the Flow before any field write.
func TestProjectItemsExampleFailsOnAnUnknownFieldWithoutWritingWithRealDex(t *testing.T) {
	provider := newProjectProvider(t)
	flow, harness := newProjectItemsHarness(t, provider.URL, github.ProjectsAuthMethodID)
	ctx, cancel := context.WithTimeout(context.Background(), time.Minute)
	defer cancel()
	flowID := "github-project-items-unknown-field-" + strconv.FormatInt(time.Now().UnixNano(), 10)
	input := Input{Owner: "octo-org", ProjectNumber: 7, ContentURL: issueURL, FieldUpdates: []FieldUpdate{{FieldName: "Stage", Clear: true}}}

	_, err := harness.client.StartFlow(ctx, flow, flowID, input, dex.StartFlowOptions{})
	require.NoError(t, err)
	result := waitForTerminalFlow(t, ctx, harness.client, flowID)
	require.Equal(t, dex.FlowFailed, result.Status)
	require.Contains(t, result.ErrorMessage, "fieldNotFound")
	require.Empty(t, provider.sentFieldValues())
	require.Zero(t, provider.count("clearProjectV2ItemFieldValue"))
}

// TestProjectItemsExampleFailsOnARepositoryConnectionWithoutCallingGitHubWithRealDex shows the unwired
// optional insufficientScope branch failing the Flow before any request.
func TestProjectItemsExampleFailsOnARepositoryConnectionWithoutCallingGitHubWithRealDex(t *testing.T) {
	provider := newProjectProvider(t)
	flow, harness := newProjectItemsHarness(t, provider.URL, github.RepositoryAuthMethodID)
	ctx, cancel := context.WithTimeout(context.Background(), time.Minute)
	defer cancel()
	flowID := "github-project-items-repository-method-" + strconv.FormatInt(time.Now().UnixNano(), 10)

	_, err := harness.client.StartFlow(ctx, flow, flowID, Input{Owner: "octo-org", ProjectNumber: 7, ContentURL: issueURL}, dex.StartFlowOptions{})
	require.NoError(t, err)
	result := waitForTerminalFlow(t, ctx, harness.client, flowID)
	require.Equal(t, dex.FlowFailed, result.Status)
	require.Contains(t, result.ErrorMessage, "insufficientScope")
	require.NotContains(t, result.ErrorMessage, integrationToken)
	require.Zero(t, provider.requestCount())
}

func completedReport(t *testing.T, ctx context.Context, client *dex.Client, flowID string) Report {
	t.Helper()
	result := waitForTerminalFlow(t, ctx, client, flowID)
	require.Equal(t, dex.FlowCompleted, result.Status, result.ErrorMessage)
	var report Report
	require.NoError(t, result.DecodeSingleOutput(&report))
	return report
}

func waitForTerminalFlow(t *testing.T, ctx context.Context, client *dex.Client, flowID string) dex.FlowResult {
	t.Helper()
	for {
		result, err := client.WaitForFlow(ctx, flowID, dex.WaitForFlowOptions{NeedsResults: true})
		var longPollTimeout *dex.LongPollTimeoutError
		if errors.As(err, &longPollTimeout) {
			continue
		}
		require.NoError(t, err, "Flow %s did not reach a terminal status", flowID)
		return result
	}
}

// fakeProjectItem is one item of the fake project with its field values by field ID.
type fakeProjectItem struct {
	id        string
	contentID string
	values    map[string]map[string]any
}

// projectProvider is a local fake of GitHub's GraphQL endpoint for one project with fixed fields.
type projectProvider struct {
	*httptest.Server
	t                  *testing.T
	mutex              sync.Mutex
	items              []*fakeProjectItem
	failedFieldUpdates int
	fieldValues        []string
	documentCounts     map[string]int
	requests           int
}

func newProjectProvider(t *testing.T) *projectProvider {
	t.Helper()
	provider := &projectProvider{t: t, documentCounts: map[string]int{}}
	provider.Server = httptest.NewServer(http.HandlerFunc(provider.serveHTTP))
	t.Cleanup(provider.Close)
	return provider
}

func (provider *projectProvider) serveHTTP(response http.ResponseWriter, request *http.Request) {
	require.Equal(provider.t, "/graphql", request.URL.Path)
	require.Equal(provider.t, "Bearer "+integrationToken, request.Header.Get("Authorization"))
	var body struct {
		Query     string                     `json:"query"`
		Variables map[string]json.RawMessage `json:"variables"`
	}
	require.NoError(provider.t, json.NewDecoder(request.Body).Decode(&body))
	provider.mutex.Lock()
	defer provider.mutex.Unlock()
	provider.requests++
	response.Header().Set("X-OAuth-Scopes", "project, repo")
	switch {
	case strings.Contains(body.Query, "addProjectV2ItemById"):
		provider.documentCounts["addProjectV2ItemById"]++
		var contentID string
		require.NoError(provider.t, json.Unmarshal(body.Variables["contentId"], &contentID))
		writeData(response, map[string]any{"addProjectV2ItemById": map[string]any{"item": map[string]any{"id": provider.addItemLocked(contentID).id}}})
	case strings.Contains(body.Query, "resource(url: $url)"):
		writeData(response, map[string]any{"repositoryOwner": map[string]any{"projectV2": map[string]any{"id": fakeProjectID}},
			"resource": map[string]any{"__typename": "Issue", "id": "I_issue42"}})
	case strings.Contains(body.Query, "fields(first: 100)"):
		var itemID string
		require.NoError(provider.t, json.Unmarshal(body.Variables["itemId"], &itemID))
		node := map[string]any{}
		if provider.itemLocked(itemID) != nil {
			node = map[string]any{"id": itemID, "project": map[string]any{"id": fakeProjectID}}
		}
		writeData(response, map[string]any{"repositoryOwner": map[string]any{"projectV2": map[string]any{"id": fakeProjectID,
			"fields": map[string]any{"nodes": fakeFields()}}}, "node": node})
	case strings.Contains(body.Query, "updateProjectV2ItemFieldValue"), strings.Contains(body.Query, "clearProjectV2ItemFieldValue"):
		provider.updateFieldLocked(response, body.Query, body.Variables)
	case strings.Contains(body.Query, "items(first: $first"):
		provider.serveItemsLocked(response, body.Variables)
	default:
		provider.t.Errorf("unexpected GraphQL document %q", body.Query)
		response.WriteHeader(http.StatusBadRequest)
	}
}

func (provider *projectProvider) updateFieldLocked(response http.ResponseWriter, query string, variables map[string]json.RawMessage) {
	var itemID, fieldID string
	require.NoError(provider.t, json.Unmarshal(variables["itemId"], &itemID))
	require.NoError(provider.t, json.Unmarshal(variables["fieldId"], &fieldID))
	item := provider.itemLocked(itemID)
	require.NotNil(provider.t, item)
	mutation := "updateProjectV2ItemFieldValue"
	if strings.Contains(query, "clearProjectV2ItemFieldValue") {
		mutation = "clearProjectV2ItemFieldValue"
		delete(item.values, fieldID)
	} else {
		provider.fieldValues = append(provider.fieldValues, string(variables["value"]))
		var value map[string]any
		require.NoError(provider.t, json.Unmarshal(variables["value"], &value))
		item.values[fieldID] = fakeFieldValue(fieldID, value)
	}
	provider.documentCounts[mutation]++
	if provider.failedFieldUpdates > 0 {
		provider.failedFieldUpdates--
		response.WriteHeader(http.StatusBadGateway)
		return
	}
	writeData(response, map[string]any{mutation: map[string]any{"projectV2Item": map[string]any{"id": itemID}}})
}

func (provider *projectProvider) serveItemsLocked(response http.ResponseWriter, variables map[string]json.RawMessage) {
	var first int
	require.NoError(provider.t, json.Unmarshal(variables["first"], &first))
	start := 0
	if raw, hasCursor := variables["after"]; hasCursor {
		var cursor string
		require.NoError(provider.t, json.Unmarshal(raw, &cursor))
		var err error
		start, err = strconv.Atoi(strings.TrimPrefix(cursor, "cursor-"))
		require.NoError(provider.t, err)
	}
	end := min(start+first, len(provider.items))
	nodes := make([]any, 0, end-start)
	for _, item := range provider.items[start:end] {
		values := []any{map[string]any{"__typename": "ProjectV2ItemFieldTextValue", "text": "Crash when saving an empty draft",
			"field": map[string]any{"id": "PVTF_title", "name": "Title"}}}
		for _, field := range fakeFields() {
			if value, hasValue := item.values[field["id"].(string)]; hasValue {
				values = append(values, value)
			}
		}
		nodes = append(nodes, map[string]any{"id": item.id, "type": "ISSUE", "isArchived": false, "updatedAt": "2026-03-06T11:30:00Z",
			"content": map[string]any{"__typename": "Issue", "id": item.contentID, "number": 42, "url": issueURL, "title": "Crash when saving an empty draft",
				"state": "OPEN", "repository": map[string]any{"nameWithOwner": "octocat/hello-world"}},
			"fieldValues": map[string]any{"pageInfo": map[string]any{"hasNextPage": false}, "nodes": values}})
	}
	writeData(response, map[string]any{"repositoryOwner": map[string]any{"projectV2": map[string]any{"id": fakeProjectID, "items": map[string]any{
		"pageInfo": map[string]any{"hasNextPage": end < len(provider.items), "endCursor": fmt.Sprintf("cursor-%d", end)}, "nodes": nodes}}}})
}

// addItemLocked returns the content's existing item, as GitHub does, or appends a new one.
func (provider *projectProvider) addItemLocked(contentID string) *fakeProjectItem {
	for _, item := range provider.items {
		if item.contentID == contentID {
			return item
		}
	}
	item := &fakeProjectItem{id: fmt.Sprintf("PVTI_item%d", len(provider.items)+1), contentID: contentID, values: map[string]map[string]any{}}
	provider.items = append(provider.items, item)
	return item
}

func (provider *projectProvider) itemLocked(itemID string) *fakeProjectItem {
	for _, item := range provider.items {
		if item.id == itemID {
			return item
		}
	}
	return nil
}

func (provider *projectProvider) addItems(count int) {
	provider.mutex.Lock()
	defer provider.mutex.Unlock()
	for index := range count {
		provider.addItemLocked(fmt.Sprintf("I_existing%d", index))
	}
}

func (provider *projectProvider) applyThenFailFieldUpdates(count int) {
	provider.mutex.Lock()
	defer provider.mutex.Unlock()
	provider.failedFieldUpdates = count
}

func (provider *projectProvider) sentFieldValues() []string {
	provider.mutex.Lock()
	defer provider.mutex.Unlock()
	return append([]string(nil), provider.fieldValues...)
}

func (provider *projectProvider) count(document string) int {
	provider.mutex.Lock()
	defer provider.mutex.Unlock()
	return provider.documentCounts[document]
}

func (provider *projectProvider) itemCount() int {
	provider.mutex.Lock()
	defer provider.mutex.Unlock()
	return len(provider.items)
}

func (provider *projectProvider) requestCount() int {
	provider.mutex.Lock()
	defer provider.mutex.Unlock()
	return provider.requests
}

func fakeFields() []map[string]any {
	return []map[string]any{
		{"id": "PVTF_title", "name": "Title", "dataType": "TITLE"},
		{"id": "PVTSSF_status", "name": "Status", "dataType": "SINGLE_SELECT", "options": []any{
			map[string]any{"id": "f75ad846", "name": "Todo"}, map[string]any{"id": "47fc9ee4", "name": "In progress"}, map[string]any{"id": "98236657", "name": "Done"},
		}},
		{"id": "PVTF_estimate", "name": "Estimate", "dataType": "NUMBER"},
		{"id": "PVTF_target", "name": "Target date", "dataType": "DATE"},
		{"id": "PVTF_notes", "name": "Notes", "dataType": "TEXT"},
	}
}

// fakeFieldValue renders a stored value as GitHub lists it on an item.
func fakeFieldValue(fieldID string, value map[string]any) map[string]any {
	for _, field := range fakeFields() {
		if field["id"] != fieldID {
			continue
		}
		reference := map[string]any{"id": fieldID, "name": field["name"]}
		switch {
		case value["singleSelectOptionId"] != nil:
			for _, option := range field["options"].([]any) {
				if option.(map[string]any)["id"] == value["singleSelectOptionId"] {
					return map[string]any{"__typename": "ProjectV2ItemFieldSingleSelectValue", "name": option.(map[string]any)["name"],
						"optionId": value["singleSelectOptionId"], "field": reference}
				}
			}
		case value["number"] != nil:
			return map[string]any{"__typename": "ProjectV2ItemFieldNumberValue", "number": value["number"], "field": reference}
		case value["date"] != nil:
			return map[string]any{"__typename": "ProjectV2ItemFieldDateValue", "date": value["date"], "field": reference}
		case value["text"] != nil:
			return map[string]any{"__typename": "ProjectV2ItemFieldTextValue", "text": value["text"], "field": reference}
		}
	}
	return nil
}

func writeData(response http.ResponseWriter, data map[string]any) {
	response.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(response).Encode(map[string]any{"data": data})
}

type projectItemsHarness struct {
	registry *dex.Registry
	cache    *blobcache.Cache
	worker   *dex.Worker
	client   *dex.Client
	result   chan error
}

func newProjectItemsHarness(t *testing.T, baseURL string, authMethodID string) (*Flow, *projectItemsHarness) {
	t.Helper()
	reference := sdkgo.ConnectionRef{Provider: "github", Name: ConnectionName}
	providerClient, err := github.New(github.Config{BaseURL: baseURL}, sdkgo.StaticCredentialProvider[github.Credentials]{
		reference: {AuthMethodID: authMethodID, AccessToken: sdkgo.NewSecretString(integrationToken)},
	})
	require.NoError(t, err)
	connection, err := github.NewConnection(providerClient, reference)
	require.NoError(t, err)
	return newProjectItemsHarnessWithConnection(t, connection)
}

// newProjectItemsHarnessWithConnection runs the Flow with one GitHub Connection on a new Worker.
func newProjectItemsHarnessWithConnection(t *testing.T, connection github.Connection) (*Flow, *projectItemsHarness) {
	t.Helper()
	flow := NewFlow(connection)
	registry, err := dex.NewRegistry([]dex.Flow{flow})
	require.NoError(t, err)
	cache, err := blobcache.New(&blobcache.Config{Dir: filepath.Join(t.TempDir(), "blobs"), MaxBytes: 64 << 20})
	require.NoError(t, err)
	serverAddress := environmentOr("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801")
	harness := &projectItemsHarness{registry: registry, cache: cache, result: make(chan error, 1)}
	harness.worker, err = dex.NewWorker(registry, cache, dex.WorkerOptions{FlowServiceAddress: serverAddress})
	require.NoError(t, err)
	harness.client, err = dex.NewClient(registry, cache, dex.ClientOptions{FlowServiceAddress: serverAddress})
	require.NoError(t, err)
	go func() { harness.result <- harness.worker.Start() }()
	t.Cleanup(func() {
		ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
		defer cancel()
		require.NoError(t, errors.Join(harness.worker.Stop(ctx), <-harness.result, harness.client.Close(), harness.cache.Close()))
	})
	registrationContext, cancelRegistration := context.WithTimeout(t.Context(), 30*time.Second)
	defer cancelRegistration()
	require.NoError(t, harness.worker.WaitPullRegistered(registrationContext))
	return flow, harness
}

func environmentOr(name string, fallback string) string {
	if value := os.Getenv(name); value != "" {
		return value
	}
	return fallback
}
