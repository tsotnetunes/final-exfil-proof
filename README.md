# Nobody can change our numbers later

[Final Exfil](https://finalexfil.com) says how likely it thinks each open rumor about Anthropic is, the maker of Claude.
Every evening it locks the list of all these numbers, before anybody knows the answers, and publishes the list and its
fingerprint on [finalexfil.com/proof](https://finalexfil.com/proof). From the evening of 24 December 2026 on, the list also says how
far Anthropic's stock may move on each of the next 63 trading days.

This repository keeps a copy of every evening, so that the proof does not depend on the site.

**The quick way:** open [finalexfil.com/projections](https://finalexfil.com/projections#check) and press "Check everything
now". Your own browser does six checks. Two of them ask others: this repository and a Bitcoin explorer.

## What is in an evening

| File | What it is |
|---|---|
| `list.json` | The list: every open rumor with our number, in the exact words that were locked, and a random salt for each line. The first line holds the share of old rumors that came true. From 24 December 2026 on it also holds the stock's ranges (on trading days) and the fingerprint of the test in [`tests`](tests) |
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

[`check.py`](check.py) is 80 short lines and needs only Python. Change a single number in `list.json`, and it says so.
Without a command line: drop `line.json` and `bitcoin.ots` on [opentimestamps.org](https://opentimestamps.org).

## The test on old rumors

[`tests/2026-12-24.json`](tests/2026-12-24.json) is a test of our math on 231 rumors that have their answer by now. Each
entry holds the rumor, what the math would have said one day after the first report (in percent), and what came: 1 is
true, 0.8 mostly true, 0.5 half true, 0 not true. The SHA-256 of the file stands in every list from 24 December 2026 on,
so nobody can swap the test later. Read each rumor, with the page that proves its answer, on
[finalexfil.com/projections](https://finalexfil.com/projections#old).

```sh
sha256sum tests/2026-12-24.json
```

This test looks back. It is weaker than the numbers that were locked before the answer.

## What X says

[`posts.json`](posts.json) is a copy of [finalexfil.com/posts](https://finalexfil.com/posts): what people say about
Anthropic on X, told in our own words, with a link to each post. When a post is deleted on X, our words about it stay
there and here. They are no proof of a number, so nothing is locked about them; the history of the file shows every change.

## Who makes the copy

[A workflow](.github/workflows/copy.yml) of this repository fetches the evenings and the posts three times a day. It works every
fingerprint out again. When an evening that is already here looks different on the site, or is missing there, it stops
with an error and changes nothing. Its commits are signed and dated by GitHub.

## What it proves

- **It proves** that these numbers existed at that time, and that nobody has changed them since.
- **It does not prove** that the numbers are good. For that, wait for the answers. They stand on
  [the front page](https://finalexfil.com), the wrong ones too, and each range of the stock stands next to what the stock
  really did on [finalexfil.com/projections](https://finalexfil.com/projections#real).

How we arrive at a number stays closed. `line.json` holds a fingerprint of that part as well (`annex`), so that it can be
shown later.

Final Exfil is independent. It works with Claude, which Anthropic makes, and may own shares of Anthropic. Nothing here is
advice about a stock.
