Show the current state of all processed jobs.

## Instructions

1. Read all files in `scoring/` to get the score and decision for each processed job.
2. Read all files in `proposals/` to check which jobs have proposals generated.
3. Check `logs/skipped_jobs.log` for skipped jobs.
4. Display a status table sorted by score (highest first):

```
═══════════════════════════════════════════
 JOB QUEUE STATUS
═══════════════════════════════════════════
 #  Job Title              Score  Decision  Proposal
 1  {title}                85     APPLY     ✓
 2  {title}                62     MAYBE     ✓ [DRAFT]
 3  {title}                38     SKIP      —
═══════════════════════════════════════════
 Unprocessed screenshots: {count in screenshots/ without matching extracted/ file}
```

5. If there are MAYBE jobs with draft proposals, ask: "Would you like to review any of the MAYBE drafts?"
6. If there are unprocessed screenshots, note: "{count} screenshots waiting — run /process-job or /batch-process."
