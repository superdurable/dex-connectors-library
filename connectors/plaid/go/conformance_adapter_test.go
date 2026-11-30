// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package plaid

import (
	"net/http"
	"strings"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = "/api"
const conformanceFixturePathPrefix = "/api"

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	reference := sdkgo.ConnectionRef{Provider: "plaid", Name: "plaid"}
	configuration := Config{BaseURL: endpoint}
	if strings.HasSuffix(scenario.Name, "-over-limit") {
		configuration.MaxResponseBytes = 12
	}
	credentials := sdkgo.StaticCredentialProvider[Credentials]{
		reference: {ClientID: sdkgo.NewSecretString("sample-plaid-client-id"), Secret: sdkgo.NewSecretString("sample-plaid-secret"), AccessToken: sdkgo.NewSecretString("sample-plaid-access-token")},
	}
	if strings.HasSuffix(scenario.Name, "-missing-credentials") {
		delete(credentials, reference)
	}
	client, err := New(configuration, credentials, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"getItem":     newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetItem(), reference),
		"getAccounts": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetAccounts(), reference),
		"removeItem":  newConformanceMutationInvocation(t, scenario.Input, queryContext{}, client.RemoveItem(), reference, scenario.CallID),
	}}
}
