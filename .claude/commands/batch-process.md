Process all unprocessed screenshots in the `screenshots/` folder.

## Instructions

1. List all image files in `screenshots/` (png, jpg, jpeg, webp).
2. List all existing files in `extracted/` to determine which screenshots have already been processed (match by filename slug).
3. For each unprocessed screenshot, run the full `/process-job` pipeline.
4. After all jobs are processed, display a batch summary:

```
═══════════════════════════════════════════
 BATCH PROCESSING COMPLETE
═══════════════════════════════════════════
 Total screenshots:    {count}
 Already processed:    {count}
 Processed this run:   {count}
───────────────────────────────────────────
 APPLY:  {count} jobs
 MAYBE:  {count} jobs
 SKIP:   {count} jobs
═══════════════════════════════════════════
```

5. If `screenshots/` is empty, report: "No screenshots found in screenshots/. Add job screenshots to process."
