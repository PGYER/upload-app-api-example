# PGYER API Upload App Code Examples

## Languages

- [English](README_EN.md)
- [简体中文](README.md)

## Introduction

[PGYER](https://www.pgyer.com) is a beta app hosting and distribution platform for mobile app packages. It supports:

- iOS packages: `.ipa`
- Android packages: `.apk`
- HarmonyOS packages: `.hap`

This repository demonstrates how to upload iOS, Android, and HarmonyOS app packages with the PGYER new upload API, then retrieve the build result and download URL.

The new upload API uses a three-step flow: get an upload credential, upload the app package, and query the build result. It is faster than the legacy v1 and v2 upload APIs. The legacy APIs are still available, but new integrations should use the new upload API.

## Quick Start

If you only want to upload and manage apps from the command line, use the official [`pgyer-cli`](https://github.com/PGYER/pgyer-cli):

```bash
npm install -g @pgyer/cli
pgyer auth login
pgyer upload <your-ipa-or-apk-or-hap-file-path>
```

`pgyer-cli` requires Node.js 18 or later and also supports listing, inspecting, and deleting apps.

## Examples

Each language directory includes a runnable demo, parameter reference, and response example:

| Language | Directory | Notes |
| --- | --- | --- |
| Shell | [shell-demo](shell-demo) | Best for learning the upload flow or integrating with existing Shell/CI scripts |
| Java | [java-demo](java-demo) | Maven project example |
| Node.js | [nodejs-demo](nodejs-demo) | Supports both Promise and Callback styles |
| PHP | [php-demo](php-demo) | PHP 7.4+ example |
| Python | [python-demo](python-demo) | Python 3 script example |
| C# | [csharp-demo](csharp-demo) | .NET example |

## API Flow

The new upload API follows this flow:

1. Request an upload credential from PGYER.
2. Upload the `.ipa`, `.apk`, or `.hap` file with the credential.
3. Poll the build result to retrieve the app name, version, shortcut URL, QR code, and related build metadata.

The examples in this repository wrap these steps for you. In most cases, you only need to provide your API Key, app package path, and optional release parameters.

## Build result polling

The Java, C#, PHP, and Shell examples continue polling `buildInfo` only for processing codes `1246` and `1247`. Other nonzero business codes stop polling immediately and retain the original error code and message. Code `0` indicates success. Terminal errors such as `1249` require addressing the reported issue, not additional polling.

The limit remains 60 attempts. Request time is additional to the delays, so this is not a strict deadline. Java, C#, and PHP wait one second between attempts. Shell waits one second for the first 20 attempts and five seconds after that (about 3.5 minutes in total); when it gives up it prints the build key and asks you to check the app's builds on PGYER before uploading again. PHP retains its existing `false` return when all attempts remain pending.

See [offline polling regressions](regression/README.md) for verification commands.

## Common Parameters

| Parameter | Required | Description |
| --- | --- | --- |
| API Key | Yes | Available in your PGYER account settings |
| File path | Yes | Path to the `.ipa`, `.apk`, or `.hap` package |
| Install type | No | `1` public, `2` password protected, `3` invitation only |
| Install password | No | Used when the install type is password protected |
| Update description | No | Release notes for this upload |
| Channel shortcut | No | Shortcut of the channel to update |

For the full parameter list, see the README in each language directory or the [PGYER API upload documentation](https://www.pgyer.com/doc/view/api#fastUploadApp).

## Resources

- [Official PGYER command-line tool: pgyer-cli](https://github.com/PGYER/pgyer-cli)
- [Upload app with a single Shell command](shell-demo)
- [Postman API call template](https://www.postman.com/pgyerdevs/workspace/pgyer-api)
- [GitHub Actions workflow](https://github.com/PGYER/pgyer-upload-app-action)
- [Fastlane plugin](https://github.com/shishirui/fastlane-plugin-pgyer)
- [MCP server](https://github.com/PGYER/pgyer-mcp-server)
- [Agent Skill](https://github.com/PGYER/pgyer-skill)

## Links

- [PGYER official website](https://www.pgyer.com)
- [Get your PGYER API Key](https://www.pgyer.com/account/api)
- [PGYER API upload documentation](https://www.pgyer.com/doc/view/api#fastUploadApp)

## Contributing

Contributions for new language examples, fixes, and documentation improvements are welcome. When adding a new language example, please include:

- A runnable demo
- Dependency installation instructions
- API parameter reference
- Successful response example
- Common error handling notes
