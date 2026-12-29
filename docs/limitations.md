# Limitations

- Health checks are simple presence checks for a small set of root-level files. They do not measure project quality, maintenance, security, or compliance.
- GitHub analysis requires the REST API and is subject to GitHub's rate limits. Anonymous public access works where permitted; a token can raise limits or access private repositories.
- Very large Git trees may be truncated by GitHub. Selected file contents are bounded; the report includes warnings when inventory or reads are incomplete.
- License matching covers common text signatures only. Dual licensing, custom licenses, exceptions, and ambiguous files require human review. Results are not legal advice.
- Dependency analysis reports manifest declarations and does not check registry versions, vulnerabilities, transitive dependency resolution, or lockfile consistency. Lockfiles are detected but not fully parsed.
- README templates are starting points. Review commands, project facts, license terms, and links before publishing.
- No local project code or dependency install script is run. Unsupported manifest formats are listed only when detected in the supported filename set.
- The project is new and has no verified adoption, downloads, release, or dependent-project metrics yet.
