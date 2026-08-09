# Day 9: Docker images, tagging, and Docker Hub

## Tagging strategy
Each image carries two tags: v1.0.0, a semantic version a human chooses,
and the short commit SHA, which points at exactly one commit and is never
reused. `latest` is deliberately avoided because it is mutable - two
machines pulling "latest" a week apart can run different code, and a
rollback has nothing to roll back to. Digests are recorded because a tag
can be repointed at different content while a digest cannot.

Published digests:
- order: sha256:ab45594cecd2862ac163c9a1144e8b6d44995061a87819cba8c3e98b2b223b9a
- risk:  sha256:1b3f557ac98ab60352565f638c8a0fdab55bb1a3d14a9d18da016df6da5b0e77

## Image construction
Both images run as non-root: `app` for Java, `appuser` for Python.

The Java image uses a multi-stage build. Stage one uses a Maven + JDK image
to produce the jar; stage two copies only that jar into a JRE-only base, so
the build tools never ship. Final size is 264MB for order and 229MB for risk.

The Dockerfile copies pom.xml and resolves dependencies before copying src,
so a source change does not invalidate the dependency layer. Build output
confirmed this: dependency:go-offline was CACHED while COPY src onwards
re-ran.

## Registry round trip
Built -> tagged -> pushed -> removed local tags -> pulled from Docker Hub ->
ran the full stack from the pulled images -> smoke test passed.

Caveat: the removal was not complete. `docker rmi` removed the v1.0.0 tags
but refused the SHA tags because running containers still referenced those
image IDs, so the layers were already on disk when the pull ran. The
digests matched, which confirms the registry holds the right content, but
this was not a cold pull. A genuine test would stop the stack, remove all
tags, then pull.

Related point: `docker rmi` removes a name, not an image. Both tags pointed
at image ID 34fbfc5c4771; untagging one leaves the image on disk as long as
another tag or container references it.

## Service discovery
Containers resolve each other by service name through Docker's internal DNS.
Verified from inside risk-service: order-service -> 172.18.0.5,
mongo -> 172.18.0.2. No IP address is hardcoded in application config.

## Secrets
.env is gitignored (confirmed with git check-ignore) and has never appeared
in git history (git log --all --full-history -- .env returns nothing).
Docker Hub authentication uses an access token scoped Read & Write rather
than the account password, so it can be revoked independently.

## Architecture limitation
Images are built on Apple Silicon and are arm64 only. They run on the local
kind cluster because that is also arm64, but would not start on amd64 nodes.
A production pipeline would build multi-arch images with docker buildx.
