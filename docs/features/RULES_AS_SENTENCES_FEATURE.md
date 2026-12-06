# Rules as sentences: the Rules page

Author, 2026-11-26: "rules as natural language, using the entity, model and attributes provided by the
structure". 2026-11-29: "I need to be able to try building rules with natural language". Design:
`docs/design/AI Assistant Design.md`. Status: built 2026-11-29, **not yet built on a Mac** (its Cocoa page is C in
`Rules Page.incl`; the first Build Log will tell).

## What it does

**Project > Customize > Business Rules** (⌘4), in every edition, with the developer's own Anthropic API key:

1. The developer writes a rule as a sentence in the model's names; the model's names are offered as they type.
2. **Translate** sends the prompt, the model as text, the rules already approved and the sentence to Claude
   (`claude-opus-5-5`, effort high, the answer's format a JSON schema, server-side fallbacks `default`).
3. The answer is one of three:
   - **rules**: checked against the model (`RulesCheckRule`). When the check finds something, the AI is told
     what, and asked again (twice at most). Then the developer sees each rule (title, plain terms, its FB) and
     approves or discards. Approved rules go into `<project>/Rules.json` with their sentence, origin `ai` and the day.
   - **question**: asked in a small dialog; the answer goes back with the sentence.
   - **cannot**: said on the page, with what would work instead.
4. The page lists the project's rules: on or off, the entity, the kind, the sentence; Switch Off / On, Remove Rule.
5. **Generate App** writes `FBapp/Studio Rules.incl` from `Rules.json` (no longer an empty placeholder): the helpers,
   a function per rule, `DeclareStudioRules`. Every rule is checked against the model first; one that fails is
   written switched off with the reason (the app still builds) and the developer is told.

Generating the app never calls the AI; only Translate does.

## Where

| File | What |
|---|---|
| `src/AppBuilder/AI Connector.incl` | the key in the Keychain (`AIKey`, `AIKeySave`, `AIKeyRemove`, `AIKeyEnding`); the request (`AIRequestBody`, `AIURLRequest`, `AISession`: 300-second timeout); the answer (`AIReadAnswer`, `gAIProblem`) |
| `src/AppBuilder/Rules Model.incl` | the model as text, the user message, the answer's rules, the check, `Rules.json`, `Studio Rules.incl` (`RulesFBSource`, `RulesHelpersSource`) |
| `src/AppBuilder/Rules Page.incl` | the page (Cocoa, in C), the approval and question dialogs; the FB flow (`RulesShow`, `RulesTranslate`, `RulesAnswered`) |
| `src/AppBuilder/Rules Bridge.incl` | `RulesGenerateStudioRules` (Generate App), now from `Rules.json` |
| `src/Templates/AI/Rules Prompt.md` | the system prompt: the engine, the rule kinds, the FB a rule may use, the helpers, the answer |
| `src/Templates/AI/Rules Answer Schema.json` | the answer's JSON schema (structured output): `outcome`, `question`, `explanation`, `rules` (every field present; unused ones empty) |
| `tools/rules_ai_reference.py` | the reference and its tests (recorded answers, no network); `--request` prints the request, `--live` sends one with `ANTHROPIC_API_KEY` |
| `tools/rules_bridge.py` | `generate` gained rule bodies and the helpers (`STUDIO_HELPERS`) |
| `samples/*/Rule Sentences.md` | every rule of Telecom (39), Customs (93) and Flight Planner (104) as a sentence, with the rule expected |

The prompt and schema are templates: they are copied into the workspace with the others (`Templates/AI`), so the
author can tune the prompt there without rebuilding. When the workspace's templates predate them, the page copies them
in itself (from the repository, or from a released app's own copy).

## Decisions

- **FB in the rule, for now.** The AI writes the rule's FB (`where`, `expression`, `condition`, and `body`:
  statements before the result). The neutral expression language (the design's step 2) replaces this later; the
  FB bodies keep working until then, as the design says.
- **Bodies.** A formula or constraint may have statements before its result (`body`): real rules need locals and
  early exits (the samples' do). `rules_bridge.generate` and `RulesFBSource` write them between the function's header
  and its `end fn =`; `dependsOn` is read from the body too.
- **Helpers in every Studio Rules.incl**: `StudioDays`, `StudioDayNumber`, `StudioOnOrAfter`, `StudioRound`,
  `StudioRoundUp` (from the Telecom sample's date code). `Studio Rules.incl` is built before `Rules.incl`, so a rule
  cannot call the app's own functions; the helpers cover dates and rounding.
- **The check before the developer reads**: names (entities, attributes, roles, child lists; a `where` is read
  against the child), one-line expressions, and what a rule's FB may not do (declare functions, include, C, files,
  the network). The page shows the FB; the check stops the obvious.
- **What leaves the Mac**: the sentence, the model's names and declared types, the rules already approved. Never data,
  never the database, never the key in a log.
- **No function pointers across files**: the page owns the network's completion handler; `ALS App.incl`'s pattern
  (handlers kept in globals, set when the page opens) breaks the cycle Translate -> answer -> ask again.
- **The FB port is held to the reference**: `rules_ai_reference.py --test` checks that `Rules Model.incl` carries
  the reference's helpers line for line and its patterns character for character.

## Verification

- Here: `tools/run_tests.sh` (`rules_ai_reference.py --test`: 40 checks; `rules_bridge.py --test`: 23), fblint on
  the Studio (35 files, 0 problems), a define-before-use check of the new files against `data.fbproj`.
- On the Mac: `docs/TEST_SCENARIOS.md` E-02 to E-05.

## Not yet

- Editing a rule on the page (today: approve, switch off, remove; write the sentence again to change one).
- The neutral expression language; `declare_logic.py` from the same rules with the sentences as comments (Professional).
- Suggest Rules, Suggest Controls; the evaluation on the three samples (their `Rule Sentences.md` are the input).
