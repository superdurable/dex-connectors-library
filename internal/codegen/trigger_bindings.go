// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package codegen

import (
	"bytes"
	"embed"
	"encoding/json"
	"fmt"
	"text/template"

	"github.com/superdurable/dex-connectors-library/schema"
)

// NativeTriggerBinding pairs a manifest Trigger with its package descriptor's advertised factory name.
type NativeTriggerBinding struct {
	schema.Trigger
	FactoryName string
}

//go:embed templates/triggerbindings/*.tmpl
var triggerBindingSources embed.FS

var triggerBindingTemplates = template.Must(template.New("bindings").Funcs(template.FuncMap{
	"javaLiteral": func(value string) (string, error) {
		encoded, err := json.Marshal(value)
		return string(encoded), err
	},
	"rustLiteral": rustLiteral,
}).ParseFS(triggerBindingSources, "templates/triggerbindings/*.tmpl"))

// GenerateTriggerBindings renders the Java or Rust static wiring selected for this language package.
func GenerateTriggerBindings(manifest schema.Manifest, language string, bindings []NativeTriggerBinding) ([]byte, error) {
	factories := make(map[string]string, len(bindings))
	for _, binding := range bindings {
		if previous, exists := factories[binding.FactoryName]; exists {
			return nil, fmt.Errorf("%s Triggers %s and %s map to the same factory %s", language, previous, binding.Name, binding.FactoryName)
		}
		factories[binding.FactoryName] = binding.Name
	}
	var source bytes.Buffer
	err := triggerBindingTemplates.ExecuteTemplate(&source, language+".tmpl", struct {
		Package     string
		ConnectorID string
		Bindings    []NativeTriggerBinding
	}{manifest.Spec.Codegen.Go.Package, manifest.Metadata.Name, bindings})
	return source.Bytes(), err
}
