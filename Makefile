PYTHON=${PYTHON:-python3}

.PHONY: ingest index sync-all

ingest:
	${PYTHON} main.py ingest-folder "$(shell dirname $(pwd))" --output "$(pwd)/../deloitte_agent_data"

index:
	${PYTHON} main.py build-index "$(pwd)/../deloitte_agent_data" --index-path "$(pwd)/../deloitte_agent_data/document_index.json"

sync-all: ingest index
