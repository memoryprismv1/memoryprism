# Two-AI Memory Prism experiments

Two separate Ollama experiments. Neither uses the Peer Review skill. Scenario A is scoring only; Scenario B is reconstruction plus continuation.

## Files
- fixtures/: supplied MP response schema v1.3, example export and audit/verification note.
- queries.json: independent case batches for A and B.
- schemas/scenario-a-score.schema.json: AI B scoring-response log.
- schemas/handshake.schema.json: separate handoff contract. Handshake data is not injected into MP records because schema v1.3 rejects undeclared fields.
- run_experiments.py: local Ollama runner for both experiments.

The supplied README was intentionally excluded.

## Requirements
GitHub Actions installs Ollama on an Ubuntu runner. For manual runs, open Actions → Two-AI Memory Prism Ollama experiments → Run workflow. Choose the AI A and AI B model tags. Defaults are `qwen2.5:3b` and `llama3.2:3b`.
\`\`\`bash
python -m pip install -r requirements.txt
ollama pull MODEL_A
ollama pull MODEL_B
export OLLAMA_HOST=http://127.0.0.1:11434
export OLLAMA_MODEL_A=MODEL_A
export OLLAMA_MODEL_B=MODEL_B
ollama list
\`\`\`
Use exact model tags from \`ollama list\`.

## Scenario A — AI B scores
\`\`\`bash
python run_experiments.py scenario-a
\`\`\`
AI A processes the case batch using MP. The runner validates and exports AI A's MP records. AI B receives each original case and corresponding AI A record, scores six dimensions (0–2), cites record locators, and exports its scoring response. AI B does not continue the inquiry.

Outputs: \`outputs/scenario-a/ai-a-records.json\`, \`ai-b-scores.json\`, \`export.json\`, \`run-manifest.json\`, and raw model responses under \`raw/\`.

## Scenario B — AI B continues
\`\`\`bash
python run_experiments.py scenario-b
\`\`\`
This is a separate experiment and creates its own AI A source records. The runner creates a separate handshake for each query, carrying forward active decisions and source-backed claims and listing known gaps/checkable assumptions. AI B receives the original case, AI A record and handshake; it must independently reconstruct the MP structure, compare it with AI A's record, and then perform the assigned next task.

Outputs: \`outputs/scenario-b/ai-a-source-records.json\`, \`handshakes.json\`, \`ai-b-continuations.json\`, \`export.json\`, \`run-manifest.json\`, and raw responses under \`raw/\`.

## Integrity
- Both scenarios run locally through Ollama with web access disabled and no tools.
- AI B does not see its own previous answer. Scenario A and B use separate query sets and run IDs.
- The runner stamps identity, stage, parent and run metadata; it does not fill missing MP concepts or repair substantive reasoning.
- Invalid MP records get up to two schema-correction attempts; raw responses are retained. A remaining validation error stops the batch.
- Schema validity is not factual verification. Scenario A scores are model judgements, not ground truth. Scenario B schema validity does not prove its reconstruction is correct.
- Record exact Ollama version, model tags, quantisation and hardware when comparing runs. The manifest records model tags, endpoint, timestamps, conditions and export hash.
- The runner is invoked by GitHub Actions; it can also be run manually on a machine hosting Ollama.
