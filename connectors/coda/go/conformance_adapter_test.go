// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package coda

import (
	"net/http"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = "/apis/v1"
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	connection := sdkgo.ConnectionRef{Provider: "coda", Name: "coda"}
	config := Config{BaseURL: endpoint}
	token := "test-token"
	if scenario.Name == "getDoc-missing-token" {
		token = ""
	}
	if scenario.Name == "listColumns-oversized" {
		config.MaxResponseBytes = 16
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{
		connection: {APIToken: sdkgo.NewSecretString(token)},
	}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"listRows":    newConformanceQueryInvocation(t, scenario.Input, testContext{}, client.ListRows(), connection),
		"getRow":      newConformanceQueryInvocation(t, scenario.Input, testContext{}, client.GetRow(), connection),
		"listDocs":    newConformanceQueryInvocation(t, scenario.Input, testContext{}, client.ListDocs(), connection),
		"getDoc":      newConformanceQueryInvocation(t, scenario.Input, testContext{}, client.GetDoc(), connection),
		"listTables":  newConformanceQueryInvocation(t, scenario.Input, testContext{}, client.ListTables(), connection),
		"getTable":    newConformanceQueryInvocation(t, scenario.Input, testContext{}, client.GetTable(), connection),
		"listColumns": newConformanceQueryInvocation(t, scenario.Input, testContext{}, client.ListColumns(), connection),
	}}
}
