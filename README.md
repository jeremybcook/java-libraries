# Java libraries

## nestedbuilder

`nestedbuilder` is a Maven library for nested builder patterns. It requires
Java 21 or later.

To build it and run its tests, use JDK 21 or later and Maven:

```shell
mvn -f nestedbuilder/pom.xml verify
```

GitHub Actions runs this build with Java 21 and 25 on pushes to `main` and on
pull requests targeting `main`. Pull requests do not publish packages.

## Publishing nestedbuilder

To publish a release, set a new three-part numeric version in the POM, commit
it, and push to `main`. After both Java checks pass, GitHub Actions publishes
the package and creates a matching tag such as `nestedbuilder-v0.2.0`. The
workflow uses `GITHUB_TOKEN`; no separate publishing secret is required.

An existing tag and package are not republished. If publishing or tagging
fails partway through, or the tag or package is missing or incomplete, the
workflow fails rather than overwriting anything. Inspect the package and tag
before resolving the inconsistency and rerunning the job.

For example, if the package was published but the tag push failed, verify the
published artifacts and the release commit, then create the missing tag for
that exact commit. Do not retry publication over an existing package version.

Version `0.1.0` uses the old `jbc` namespace; version `0.2.0` uses
`io.github.jeremybcook` and requires consumers to update their imports and
Maven coordinates. Downloading Maven packages from GitHub Packages requires
authentication, including for public packages.
