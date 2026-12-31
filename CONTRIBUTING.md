# Contributing to OCS

Use a public issue to describe an interoperability problem, a proposed change, a concrete example and compatibility impact. Separate editorial corrections from proposed format changes. A proposal is not an accepted specification until maintainers review it and record a decision.

For implementation changes, include positive and negative conformance fixtures. Run `python -m unittest discover -s tests -v` and validate all example documents. Keep the 1.0 schema compatible; do not silently redefine existing category keys or remove fields. Do not commit credentials, private release notes, private vulnerability details or new third-party materials without appropriate rights.

For sensitive security reports about the validator or reference implementation, contact bot@changelogs.org privately. Do not open public issues containing secrets or unpatched exploit details.

Contributions to this repository are offered under CC0 1.0. Participation does not imply endorsement or adoption by an organization. The maintainers will review issues and record decisions in public where appropriate.
