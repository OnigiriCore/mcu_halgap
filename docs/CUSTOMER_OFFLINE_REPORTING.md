# Customer offline reporting

Run entirely on the customer PC:

```bash
python3 tools/migration_accelerator.py customer-report /path/to/project --out report
```

No network access or source upload is used. The customer report excludes
source paths and project names. Review artifacts before sharing: technical
metadata and fingerprints remain. Performance equivalence and board HIL
require separate engineering validation.
