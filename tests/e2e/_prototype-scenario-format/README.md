# PROTOTYPE: scenario format (ticket #17). Throwaway, lives on branch `prototype/scenario-format`, never merged to main.

Question: which format do we write end-to-end scenarios in? Candidates: (1) YAML + JSON Schema, (2) JSON + the same schema, (3) plain C# fluent steps.
Both reference scenarios use `shares ... with ...` instead of the old `invites`: invite links were dropped from the plans (#11). Items and sharing are beyond the walking skeleton and are only here to show scale.

## Run it
- YAML and JSON candidates (needs Python with `pyyaml` and `jsonschema`): `python3 run.py "scenarios/yaml/*.yaml" "scenarios/json/*.json" "scenarios/broken/*.yaml"` (`py` on Windows)`. The "broken" ones are expected to print `INVALID`.
- C# candidate (built and fixed by the owner on net11.0): `python3 serve_stub.py` in one terminal and leave it running (it must be up first), then `cd csharp && dotnet run` in another. The address is 127.0.0.1, not `localhost`, which can resolve to IPv6 on Windows.

## Try this in your IDE (the real comparison)
Open each file, then:
1. `scenarios/broken/1-typo-in-key` and `2-wrong-type` (YAML and JSON copies): does the editor underline the problem, and what does the message say? (the runner's message, for reference, is "is not valid under any of the given schemas": the schema's `oneOf` hides which step shape was meant).
2. In `scenarios/yaml/partner-marks-items-purchased.yaml`: add a new line after `actor: Dana,` and press Ctrl+Space: do verbs and their keys complete? Hover a verb: is the description shown?
3. Same in the `.json` copies (the `$schema` key at the top points at the schema).
4. `broken/3-undeclared-actor.yaml` and `4-list-not-created.yaml` pass the schema. Does the editor say anything? (Only the runner's cross-reference check catches them, and only when run.)
5. `csharp/CompileProbes.cs`: uncomment the `#define` line and compare with the four broken YAML files (typo, wrong type, undeclared actor, list used before it exists). The two runtime probes at the end of `Program.cs` print `expected FAIL`.
6. In `csharp/Program.cs`: type a new step on `dana.` and look at completion, hover and error messages. Rename a step method and see how far the compiler follows.
7. Skim the two reference scenarios as a diff reviewer would. Which one would you rather review when 40 lines change?

## Observed here (verified by running)
- The two YAML and two JSON scenarios pass against the stub API; the four broken ones are rejected; a scenario with a wrong expectation fails with a readable message.
- A JSON Schema alone cannot express "actor declared" or "list exists before use". The runner does it before executing; the check is about 20 lines.
- Schema errors for step typos are vague (`oneOf`). Likely improvable (a discriminating key per step, or `if/then` per verb), not tried.

## Not verified here (reasoning only, no .NET SDK in the sandbox)
- The C# candidate compiles and runs.
- "Schema generated from C# step definitions": plausible with reflection plus attributes on step methods, not prototyped.
- How coding agents do with each format: my expectation is that all three are easy, with the compiler as the strongest repair loop for C# and the schema plus runner for YAML/JSON, but this is a guess, not a measurement.

## Comparison sheet (fill in after trying)
| | YAML + schema | JSON + schema | C# fluent |
|---|---|---|---|
| Editor: live validation | | | |
| Editor: completion and hover docs | | | |
| Error message quality | | | |
| Diff readability for a large change | | | |
| Effort to add a step | schema entry + runner branch | same | one method |
| Cross-reference checks | runner | runner | compiler for names; runner for flow |
| Single source of truth for steps | no (schema and driver) unless generated | same | yes |
