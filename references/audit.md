# Offline fidelity audit

Use Python 3.9+ and the bundled script. No network, Word library or API key required. Create UTF-8 JSON in the private project workspace. Derive source IDs from the original before translating and English IDs independently from actual output. Retain all units even if untranslated. Sample input

    {
      "source": {"01":"足垫温度升高2℃[3]。","02":"未见变化。"},
      "english": {"01":"Footpad temperature rose by 2 °C [3].","02":"No change was detected."},
      "terms": {"足垫":["footpad","footpads"]},
      "units": ["mmHg"],
      "locked": {"02":"No change was detected."}
    }

Run from the skill folder with the absolute path to your JSON.

    python3 scripts/audit.py /path/to/pairs.json

Exit 0 means no flags, 1 with JSON means review flagged IDs. Treat exceptions as failed runs. The last three fields are optional. Enter locked strings from the previous approved English. Never overwrite the original to clear a flag.

Compare source and English counts, missing IDs, numeric values with recognized adjacent units, bracketed numeric citations and approved term forms. Add field-specific units in the JSON. Review mismatches directly, including spelled numbers, unit conversions, word order, model identifiers and translated time units. Record a short resolution per ID. Re-run after fixes. A clean result cannot establish semantic completeness. Check negation, swapped values, dose context, symbols, unfamiliar units, superscript references, formulas and figure labels manually. For Word compare the clean text against each aligned English segment in order, then check non-body elements and verify the rendered output. The script reads JSON only.

Report actual checks and unresolved issues separately. Internal repetition is distinct from database similarity. Never provide an AIGC or plagiarism percentage without the corresponding external result. Do not submit a manuscript to third-party services without authorization.

## Check exported Word files

For paired Word documents with one numbered Chinese paragraph followed immediately by its English translation, run from the skill directory

    python3 scripts/check_exports.py pairs.json clean.docx aligned.docx

Use the approved JSON from before export, in source order, with IDs such as 01 and 02. The script checks main-body paragraphs against that independent record. Number source paragraphs with the exact ID and spaces. Include only paired entries in this check. Inspect unnumbered headings, captions, reference lists, notes, tables, equations, text boxes and tracked changes separately. Clean English is checked for ordered occurrence and extra copies, with whitespace collapsed. Locked bilingual text is checked verbatim. Additional unrelated prose outside the selected segments requires separate review. Input files are read only. Exit 1 with a flags list means inspect discrepancies. An exception means validation did not finish.

English cardinal numbers from one through ninety-nine before hour(s), minute(s) or second(s) are normalized for comparison only. This includes hyphenated compounds and spelled durations. Check compound ranges and alternative spellings manually. Normalization never rewrites either Word file.
