// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package kuaidibird

import (
	"net/http"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = ""
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	credentials := Credentials{BusinessID: sdkgo.NewSecretString(testBusinessID), APIKey: sdkgo.NewSecretString(testAPIKey)}
	if scenario.Name == "queryTracking-badCredentials" {
		credentials = Credentials{}
	}
	config := Config{BaseURL: endpoint}
	if scenario.Name == "queryTracking-oversized" {
		config.MaxResponseBytes = 16
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{testConnection: credentials}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"queryTracking": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.QueryTracking(), testConnection),
	}}
}
