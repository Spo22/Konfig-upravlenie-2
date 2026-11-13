from io import BytesIO
from unittest import TestCase
from unittest.mock import patch

from src.maven import MavenRepository

POM = b"""
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <properties><dep.version>2.1</dep.version></properties>
  <dependencyManagement><dependencies><dependency>
    <groupId>demo</groupId><artifactId>managed</artifactId>
    <version>${dep.version}</version>
  </dependency></dependencies></dependencyManagement>
  <dependencies>
    <dependency>
      <groupId>demo</groupId><artifactId>managed</artifactId>
    </dependency>
    <dependency>
      <groupId>demo</groupId><artifactId>tests</artifactId>
      <version>1</version><scope>test</scope>
    </dependency>
  </dependencies>
</project>
"""


class MavenTests(TestCase):
    def test_pom_extraction_and_cache(self):
        url = "https://repo.example.invalid"
        repository = MavenRepository(url)
        with patch("src.maven.urlopen", return_value=BytesIO(POM)) as fetch:
            self.assertEqual(
                repository.dependencies("org.example:root:1"),
                ["demo:managed:2.1"],
            )
            repository.dependencies("org.example:root:1")
            expected_url = f"{url}/org/example/root/1/root-1.pom"
            fetch.assert_called_once()
            self.assertEqual(fetch.call_args.args, (expected_url,))
