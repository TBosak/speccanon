# Distribution

Run python3 tools/package.py. Four deterministic archives are written to dist/: native skill, portable Agent Plugins, Claude-compatible plugin, and generic chat bootstrap plus references/assets. The package generator includes only canonical skill resources; no corpus data, credentials or model-specific methodology copies.

Install the skill folder in a host-supported project or user skills directory (Codex .agents/skills, Claude Code .claude/skills, or equivalent). Use the portable plugin archive for supported ChatGPT/Codex import; Claude Code plugin hosts can use the generated Claude compatibility archive. Claude Web skill upload and Gemini Gems may use the skill/archive or generic bootstrap and knowledge references as the host allows. Exact availability depends on account and host; native install/activation not tested by the package unit tests.

See https://agentskills.io/specification and https://developers.openai.com/plugins/build/plugins for packaging standards. Import/public submission is separate from repository creation. Do not claim publication from the existence of a plugin manifest.
