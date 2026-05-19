# Security documentation

Client-facing security documents and the responses to security reviews.

This directory holds **completed, engagement-specific** security write-ups and
the templates that produce them. The reusable patterns and controls themselves
live in the top-level `/security/` directory; this is where they get turned
into a document a client's security team reads.

## Contents

- `security-review-response-template.md` — a pre-built answer to the standard
  AI security review questionnaire.

## How a security review goes well

The engineer who walks into the review with the threat model already written,
the egress policy already defined, and the audit-logging design already
documented closes the review in one meeting. The one improvising answers does
not. Everything in `/security/` exists to make you the former.

Fill the review-response template from the `/security/` templates *before* the
client asks — discovery is when you learn the compliance regime, so the
security documentation can be drafted in parallel with the build.
