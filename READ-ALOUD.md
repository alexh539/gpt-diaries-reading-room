# Read aloud update

The shared reader now initializes on all 83 HTML pages. Read this page aloud includes document text, notes, tables and collapsed disclosures. Reading controls appear once per page; no buttons are inserted into document passages. Read selected text reads only the highlighted selection; Read from selected line continues to the end of the document. Read the notes includes every aside.

Microsoft Andrew Online (Natural), US English, is the preferred available browser voice, with Andrew Multilingual next. Default speed is 1.08. Existing explicit voice and speed choices remain saved. Voice selection, preview, pause/resume and stop are retained. Resuming restarts the current short passage. If Andrew is absent, the interface names the fallback voice; Microsoft voices are supplied by the browser and are not included in this repository.

For an existing deployment, replace these three files together:
- dist/voice.mjs
- dist/journal.js
- dist/journal.css

The root voice.mjs, journal.js and extra.css are the corresponding source files. No HTML article, image, tokenizer, or download was changed. Host the dist directory with an HTTP server; opening HTML directly from disk does not reliably support ES modules.

Validation: node voice-test.mjs passed. reader-test.html originally passed 101 browser checks: all 83 page fixtures plus voice preference, delayed voice loading, full-text coverage, exact selection, read-from-selection, notes, queue order, pause/resume/stop, saved preferences, missing Andrew feedback and duplicate initialization.

To repeat the browser checks locally, temporarily copy reader-test.html into dist, open /reader-test.html on your local site server, and remove the copied file afterward. It uses a mocked speech engine and does not verify the audible quality or availability of Microsoft's service. The deployed reader was also inspected in a browser with its real voice list; Andrew was unavailable there.
