// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package zhihuiya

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
	credentials := Credentials{APIKey: sdkgo.NewSecretString("sk-private")}
	if strings.HasSuffix(scenario.Name, "-bad-key") {
		credentials.APIKey = sdkgo.NewSecretString("invalid-prefix")
	}
	configuration := Config{}
	if strings.HasSuffix(scenario.Name, "-oversized") {
		configuration.MaxResponseBytes = 16
	}
	client, err := New(configuration, sdkgo.StaticCredentialProvider[Credentials]{testConnection: credentials}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"getPatentValuation": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetPatentValuation(), testConnection),
	}}
}
