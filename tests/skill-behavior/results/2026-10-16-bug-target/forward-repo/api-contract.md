# Notes API contract r1
POST /notes accepts a JSON object with a string title. Trim surrounding whitespace, preserve internal whitespace verbatim. Respond with the persisted id/title. Existing valid titles and persistence behavior must continue to work. The Python adapter is save_note(payload, storage); storage is the in-memory adapter for this isolated repo.
