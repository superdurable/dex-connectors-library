// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package ip138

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
	credentials := Credentials{Token: sdkgo.NewSecretString("test-secret")}
	if scenario.Name == "getTokenUsage-defect" {
		credentials = Credentials{}
	}
	config := Config{}
	if scenario.Name == "getTokenUsage-oversized" || strings.HasSuffix(scenario.Name, "-smallLimit") {
		config.MaxResponseBytes = 16
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{testConnection: credentials}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"getTokenUsage": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetTokenUsage(), testConnection),
	}}
}
