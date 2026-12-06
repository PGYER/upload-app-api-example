# Build result polling regressions

These checks use shared simulated API responses. They never request upload credentials, upload a file, or call PGYER/COS.
The PHP check replaces the transport throughout upload; Java/C# inject the response provider into the production polling loop; Shell replaces curl and sleep.

They cover immediate success, both processing codes (1246/1247), terminal errors (including unknown codes and Unicode messages), processing followed by failure, missing messages, invalid responses, and transport failures. Shell retains its pre-existing retries on transport failures. Each case checks the exact request count, so fetching again after a terminal response fails the regression.

Run from the repository root with PHP 7.4+, Python 3, Bash, JDK 8+/Maven, and .NET SDK 8:

```sh
php regression/php/polling.php regression/build-info-cases.json
python3 regression/shell/polling.py regression/build-info-cases.json

mvn -q -f java-demo/pom.xml package dependency:build-classpath -Dmdep.outputFile=/tmp/pgyer-poll-java-cp
mkdir -p /tmp/pgyer-poll-java-classes
javac -encoding UTF-8 -cp "java-demo/target/classes:$(cat /tmp/pgyer-poll-java-cp)" -d /tmp/pgyer-poll-java-classes regression/java/PollingRegression.java
java -cp "/tmp/pgyer-poll-java-classes:java-demo/target/classes:$(cat /tmp/pgyer-poll-java-cp)" com.pgyer.uploader.PollingRegression regression/build-info-cases.json

dotnet run --project regression/csharp/PollingRegression.csproj -- regression/build-info-cases.json
```

The production poll cap remains 60 attempts. This change does not introduce an overall wall-clock deadline or change upload retry policies. Shell waits 1 second between its first 20 attempts and 5 seconds after that; the shell runner also checks those delays.

## Shell JSON fallback regressions

Run with Python 3, Bash, and sed:

```sh
python3 regression/shell/json-fallback.py
```

The runner puts only the installed sed on the test shell's PATH, forcing the real
`extractJsonDataField` function to use its fallback even when Python or jq is
installed. It checks escaped and plain endpoint URLs, ordinary strings, escaped
slashes in an app name, missing fields, and empty fields. No network requests are
made, and the host's installed tools are unchanged.

## Shell upload-token error regressions

Run with Python 3, Bash, sed and head:

```sh
python3 regression/shell/token-error.py
```

The runner replaces curl in the real `getUploadToken` function and checks that a
failed request shows PGYER's error code and message (or says the response was
unexpected), first with the host's JSON tools and then with only sed and head on
PATH. No network requests are made.
