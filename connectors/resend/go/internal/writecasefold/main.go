// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

// Command writecasefold writes the Go provider's Unicode simple-fold classes as JSON.
package main

import (
	"encoding/json"
	"log"
	"os"
	"unicode"
)

func main() {
	var classes []string
	for character := rune(0); character <= unicode.MaxRune; character++ {
		next := unicode.SimpleFold(character)
		if next <= character {
			continue
		}
		class := []rune{character}
		for next > character {
			class = append(class, next)
			next = unicode.SimpleFold(next)
		}
		if next == character {
			classes = append(classes, string(class))
		}
	}
	encoder := json.NewEncoder(os.Stdout)
	encoder.SetIndent("", "  ")
	if err := encoder.Encode(classes); err != nil {
		log.Fatal(err)
	}
}
