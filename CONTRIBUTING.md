# Contributing

Corrections are the most useful contribution: a wrong service time, a church
that has closed or moved, a missing church.

## Reporting a correction

Open an issue with the **Data correction** template. Include the charity number
(or parish `id`), what is wrong, and a link that shows the right value (the
church's own website, the Charity Commission register, a diocesan directory).

## Sending a fix

1. Edit `data/churches.json` or `data/catholic_parishes.json`. Keep the source
   link fields (`founded_src`, `subt_src`, `source_url`) pointing at where the
   new value came from.
2. Run `python3 scripts/build.py`, then `python3 scripts/validate.py`.
3. Open a pull request. The checks must pass.

By contributing you agree that your contribution is released under the
repository's licences: CC BY 4.0 for data, MIT for code.
