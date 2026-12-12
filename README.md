# Java libraries

## nestedbuilder

`nestedbuilder` is a Maven library for nested builder patterns. It requires
Java 21 or later.

To build it and run its tests, use JDK 21 or later and Maven:

```shell
mvn -f nestedbuilder/pom.xml verify
```

GitHub Actions runs this build with Java 21 and 25 on pushes to `main` and on
pull requests targeting `main`. This build does not publish a Maven package.

## Publishing nestedbuilder

The `Publish nestedbuilder` workflow publishes a release to GitHub Packages
when a tag such as `nestedbuilder-v0.2.0` is pushed. The tag must contain a
three-part numeric version matching the `nestedbuilder` POM. Both the Java 21
and 25 checks must pass before publishing. The workflow uses GitHub's
`GITHUB_TOKEN` and does not require a separate publishing secret.

To publish a release, first set the version in the POM, commit it, and push it
to `main`. Once the build passes, create and push a tag for that commit:

```shell
git tag nestedbuilder-v0.2.0
git push origin nestedbuilder-v0.2.0
```

Use a new version and matching tag for each release. Version `0.1.0` uses the
old `jbc` namespace; version `0.2.0` uses `io.github.jeremybcook` and requires
consumers to update their imports and Maven coordinates. Downloading Maven
packages from GitHub Packages requires authentication, including for public
packages.
