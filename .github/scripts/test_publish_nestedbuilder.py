import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import publish_nestedbuilder as release


POM = """\
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <groupId>io.github.jeremybcook</groupId>
  <artifactId>nestedbuilder</artifactId>
  <version>1.2.3</version>
  <distributionManagement>
    <repository>
      <id>github</id>
      <url>https://maven.pkg.github.com/jeremybcook/java-libraries</url>
    </repository>
  </distributionManagement>
</project>
"""


class ProjectVersionTest(unittest.TestCase):
    def test_reads_version_and_rejects_non_release_versions(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pom.xml"
            path.write_text(POM, encoding="utf-8")
            self.assertEqual(release.project_version(path), "1.2.3")
            path.write_text(POM.replace("<version>1.2.3</version>",
                                        "<version>1.2.3-SNAPSHOT</version>"),
                            encoding="utf-8")
            with self.assertRaises(release.ReleaseError):
                release.project_version(path)

    def test_rejects_unexpected_coordinates(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pom.xml"
            path.write_text(POM.replace("<artifactId>nestedbuilder</artifactId>",
                                        "<artifactId>other</artifactId>"),
                            encoding="utf-8")
            with self.assertRaises(release.ReleaseError):
                release.project_version(path)

    def test_rejects_unexpected_publish_destination(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pom.xml"
            path.write_text(POM.replace(release.REPOSITORY, "https://example.com"),
                            encoding="utf-8")
            with self.assertRaises(release.ReleaseError):
                release.project_version(path)


class PublicationTest(unittest.TestCase):
    def test_only_main_push_can_publish(self):
        for event, ref in [("pull_request", "refs/heads/main"),
                           ("push", "refs/heads/other")]:
            with self.subTest(event=event, ref=ref), \
                 patch.dict(os.environ, {"GITHUB_EVENT_NAME": event,
                                         "GITHUB_REF": ref}, clear=True), \
                 patch.object(release, "publish") as publish:
                with self.assertRaises(release.ReleaseError):
                    release.main()
                publish.assert_not_called()

    def test_remote_tag_check_distinguishes_absent_and_failed(self):
        for code, expected in [(0, True), (2, False)]:
            result = subprocess.CompletedProcess("git", code, stdout="", stderr="")
            with self.subTest(code=code), \
                 patch.object(release.subprocess, "run", return_value=result):
                self.assertEqual(release.tag_exists("nestedbuilder-v1.2.3"), expected)
        result = subprocess.CompletedProcess("git", 128, stdout="", stderr="network error")
        with patch.object(release.subprocess, "run", return_value=result):
            with self.assertRaises(release.ReleaseError):
                release.tag_exists("nestedbuilder-v1.2.3")

    def test_new_release_deploys_then_creates_tag(self):
        with patch.object(release, "tag_exists", return_value=False), \
             patch.object(release, "artifact_exists", return_value=False), \
             patch.object(release.subprocess, "run") as run:
            release.publish("0.2.0", "commit-sha", "actor", "token")
        self.assertEqual(run.call_count, 2)
        self.assertEqual(run.call_args_list[0].args[0][-1], "deploy")
        self.assertEqual(run.call_args_list[1].args[0],
                         ["git", "push", "origin",
                          "commit-sha:refs/tags/nestedbuilder-v0.2.0"])

    def test_existing_release_is_not_republished(self):
        with patch.object(release, "tag_exists", return_value=True), \
             patch.object(release, "artifact_exists", return_value=True), \
             patch.object(release.subprocess, "run") as run:
            release.publish("0.2.0", "commit-sha", "actor", "token")
        run.assert_not_called()

    def test_partial_or_untagged_release_fails_without_writing(self):
        for tagged, pom, jar in [(True, False, False), (False, True, True),
                                 (False, True, False), (True, True, False),
                                 (False, False, True), (True, False, True)]:
            with self.subTest(tagged=tagged, pom=pom, jar=jar), \
                 patch.object(release, "tag_exists", return_value=tagged), \
                 patch.object(release, "artifact_exists", side_effect=[pom, jar]), \
                 patch.object(release.subprocess, "run") as run:
                with self.assertRaises(release.ReleaseError):
                    release.publish("0.2.0", "commit-sha", "actor", "token")
                run.assert_not_called()

    def test_failed_deploy_does_not_create_tag(self):
        with patch.object(release, "tag_exists", return_value=False), \
             patch.object(release, "artifact_exists", return_value=False), \
             patch.object(release.subprocess, "run",
                          side_effect=subprocess.CalledProcessError(1, "mvn")) as run:
            with self.assertRaises(subprocess.CalledProcessError):
                release.publish("0.2.0", "commit-sha", "actor", "token")
        self.assertEqual(run.call_count, 1)

    def test_registry_failures_are_not_treated_as_missing(self):
        for status in ("401", "403", "429", "500"):
            result = subprocess.CompletedProcess("curl", 0, stdout=status, stderr="")
            with self.subTest(status=status), \
                 patch.object(release.subprocess, "run", return_value=result):
                with self.assertRaises(release.ReleaseError):
                    release.artifact_exists("0.2.0", "pom", "actor", "token")

    def test_registry_connection_failure_is_not_treated_as_missing(self):
        result = subprocess.CompletedProcess("curl", 7, stdout="", stderr="connection failed")
        with patch.object(release.subprocess, "run", return_value=result):
            with self.assertRaises(release.ReleaseError):
                release.artifact_exists("0.2.0", "pom", "actor", "token")

    def test_package_exists_only_on_http_200(self):
        for status, expected in (("200", True), ("404", False)):
            result = subprocess.CompletedProcess("curl", 0, stdout=status, stderr="")
            with self.subTest(status=status), \
                 patch.object(release.subprocess, "run", return_value=result) as run:
                self.assertEqual(
                    release.artifact_exists("0.2.0", "jar", "actor", "token"), expected
                )
                self.assertNotIn("token", " ".join(run.call_args.args[0]))


if __name__ == "__main__":
    unittest.main()
