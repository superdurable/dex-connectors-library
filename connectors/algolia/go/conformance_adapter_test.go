// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package algolia

import (
	"net/http"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = "/1"
const conformanceFixturePathPrefix = "/1"

type conformanceAttemptContext struct {
	providerContext
	attempt int32
}

func (context *conformanceAttemptContext) Attempt() int32 { return context.attempt }

type conformanceTransportOption struct{ transport *http.Client }

func (option conformanceTransportOption) applyClientOption(client *Client) {
	client.httpClient = option.transport
}

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	client, err := New(Config{BaseURL: endpoint}, sdkgo.StaticCredentialProvider[Credentials]{
		testConnection: {ApplicationID: "TESTAPP", APIKey: sdkgo.NewSecretString("algolia-test-key")},
	}, conformanceTransportOption{transport})
	require.NoError(t, err)
	mutationContext := &conformanceAttemptContext{}
	return &conformanceMappedInvoker{t: t, scenario: scenario, before: func(attempt int) {
		mutationContext.attempt = int32(attempt)
	}, actions: map[string]conformanceOperationInvocation{
		"getObject":           newConformanceQueryInvocation(t, scenario.Input, providerContext{}, client.GetObject(), testConnection),
		"listIndices":         newConformanceQueryInvocation(t, scenario.Input, providerContext{}, client.ListIndices(), testConnection),
		"search":              newConformanceQueryInvocation(t, scenario.Input, providerContext{}, client.Search(), testConnection),
		"saveObject":          newConformanceMutationInvocation(t, scenario.Input, mutationContext, client.SaveObject(), testConnection, scenario.CallID),
		"partialUpdateObject": newConformanceMutationInvocation(t, scenario.Input, mutationContext, client.PartialUpdateObject(), testConnection, scenario.CallID),
		"deleteObject":        newConformanceMutationInvocation(t, scenario.Input, mutationContext, client.DeleteObject(), testConnection, scenario.CallID),
	}}
}
