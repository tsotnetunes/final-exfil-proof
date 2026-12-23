# Sealed before the answer

[Final Exfil](https://finalexfil.com) follows rumors about Anthropic, the maker of Claude. Every evening it writes down
how likely it thinks each open rumor is, and publishes a fingerprint of that list on
[finalexfil.com/proof](https://finalexfil.com/proof). The list stays private. The fingerprint shows later that nobody
changed it.

This repository keeps a copy of every day, so that the proof does not depend on the site.

## What is in a day

| File | What it is |
|---|---|
| `line.json` | The sealed line: the day, how many rumors were open, a fingerprint of the list, and the fingerprint of the day before |
| `bitcoin.ots` | The way of the fingerprint into the Bitcoin chain, from [OpenTimestamps](https://opentimestamps.org) |
| `digicert.tsr` | The time, signed by DigiCert |
| `freetsa.tsr` | The time, signed by [FreeTSA](https://freetsa.org) |

The fingerprint of a day is the SHA-256 of its `line.json`. [`days.csv`](days.csv) lists them all.

## Check a day yourself

```sh
cd days/2026-12-23
sha256sum line.json
ots verify bitcoin.ots -f line.json
openssl ts -verify -data line.json -in digicert.tsr -CApath /etc/ssl/certs
```

Without a command line: drop `line.json` and `bitcoin.ots` on [opentimestamps.org](https://opentimestamps.org).

## Who makes the copy

[A workflow](.github/workflows/copy.yml) of this repository fetches the days three times a day. It works every
fingerprint out again. When a day that is already here looks different on the site, or is missing there, it stops with
an error and changes nothing. Its commits are signed and dated by GitHub.

## What it proves

- **It proves** that the list existed at that time, and that nobody has changed it since.
- **It does not prove** that the numbers in it are good. For that, look at the lines that are opened after the answer,
  the wrong ones too.

Final Exfil writes with Claude, which Anthropic makes, and may own shares of Anthropic. Nothing here is advice about a
stock.
