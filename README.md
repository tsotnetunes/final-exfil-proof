# Nobody can change our numbers later

[Final Exfil](https://finalexfil.com) says how likely it thinks each open rumor about Anthropic is, the maker of Claude.
Every evening it locks the list of all these numbers, before anybody knows the answers, and publishes the list and its
fingerprint on [finalexfil.com/proof](https://finalexfil.com/proof).

This repository keeps a copy of every evening, so that the proof does not depend on the site.

## What is in an evening

| File | What it is |
|---|---|
| `list.json` | The list: every open rumor with our number, in the exact words that were locked, and a random salt for each line |
| `line.json` | The sealed line: the day, how many rumors were open, the root of the list, and the fingerprint of the evening before |
| `bitcoin.ots` | The way of the fingerprint into the Bitcoin chain, from [OpenTimestamps](https://opentimestamps.org) |
| `digicert.tsr` | The time, signed by DigiCert |
| `freetsa.tsr` | The time, signed by [FreeTSA](https://freetsa.org) |

The fingerprint of an evening is the SHA-256 of its `line.json`. [`days.csv`](days.csv) lists them all.

## Check an evening yourself

```sh
cd days/2026-12-23
python3 ../../check.py list.json line.json   # from every number to the fingerprint
sha256sum line.json                          # the fingerprint, without our program
ots verify bitcoin.ots -f line.json
openssl ts -verify -data line.json -in digicert.tsr -CApath /etc/ssl/certs
```

[`check.py`](check.py) is 60 short lines and needs only Python. Change a single number in `list.json`, and it says so.
Without a command line: drop `line.json` and `bitcoin.ots` on [opentimestamps.org](https://opentimestamps.org).

## Who makes the copy

[A workflow](.github/workflows/copy.yml) of this repository fetches the evenings three times a day. It works every
fingerprint out again. When an evening that is already here looks different on the site, or is missing there, it stops
with an error and changes nothing. Its commits are signed and dated by GitHub.

## What it proves

- **It proves** that these numbers existed at that time, and that nobody has changed them since.
- **It does not prove** that the numbers are good. For that, wait for the answers. They stand on
  [the front page](https://finalexfil.com), the wrong ones too.

How we arrive at a number stays closed. `line.json` holds a fingerprint of that part as well (`annex`), so that it can be
shown later.

Final Exfil is independent. It works with Claude, which Anthropic makes, and may own shares of Anthropic. Nothing here is
advice about a stock.
