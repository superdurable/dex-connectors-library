// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package shoplazza

import (
	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"net/http"
	"strings"
	"testing"
)

const conformanceEndpointPath = ""
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	token := "test-shoplazza-token"
	if scenario.Name == "getShop-defect" {
		token = ""
	}
	credentials := Credentials{AccessToken: sdkgo.NewSecretString(token)}
	config := Config{ShopDomain: "sample.myshoplaza.com"}
	if strings.Contains(scenario.Name, "smallLimit") {
		config.MaxResponseBytes = 16
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{testConnection: credentials}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"getShop": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetShop(), testConnection),
	}}
}
