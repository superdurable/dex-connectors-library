// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package seventeentrack

import (
	"net/http"
	"strings"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = ""
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	credentials := Credentials{APIKey: sdkgo.NewSecretString("secretTestKey")}
	if scenario.Name == "listTrackedShipments-invalidKey" {
		credentials.APIKey = sdkgo.NewSecretString("invalid key")
	}
	config := Config{BaseURL: endpoint}
	if strings.HasSuffix(scenario.Name, "-smallLimit") {
		config.MaxResponseBytes = 16
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{testConnection: credentials}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"listTrackedShipments": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListTrackedShipments(), testConnection),
	}}
}
