# Java libraries

## nestedbuilder

`nestedbuilder` is a Maven library for nested builder patterns. It requires
Java 21 or later.

To build it and run its tests, use JDK 21 or later and Maven:

```shell
mvn -f nestedbuilder/pom.xml verify
```

GitHub Actions runs this build with Java 21 and 25 on pushes to `main` and on
pull requests targeting `main`. The workflow builds and tests the library; it
does not publish a Maven package.
