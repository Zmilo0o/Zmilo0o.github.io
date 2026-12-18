# The Vinted profile the shop mirrors.
VINTED_HOST ?= www.vinted.sk
VINTED_USER ?= 102890073

PRODUCTS    := static/products.json
PORT        ?= 8000

.DEFAULT_GOAL := help
.PHONY: help sync check serve

help: ## List the available targets
	@awk 'BEGIN {FS = ":.*## "} /^[a-z]+:.*## / {printf "  %-6s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

sync: ## Update the items from Vinted, through your browser
	@python3 scripts/sync.py $(VINTED_HOST) $(VINTED_USER) $(PRODUCTS)
	@$(MAKE) --no-print-directory check

check: ## Validate the items (CI runs this before deploying)
	@jq -e 'length > 0 and all(.[]; .name and .imageUrl and .link and (.isAvailable | type == "boolean"))' $(PRODUCTS) > /dev/null \
		&& echo "$(PRODUCTS) is valid" || { echo "$(PRODUCTS) is invalid" >&2; exit 1; }

serve: ## Preview the site at http://localhost:8000 (override with PORT=)
	python3 -m http.server $(PORT)
