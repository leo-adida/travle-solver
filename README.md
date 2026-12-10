# Country data

## `country_borders.json`

The graph is keyed by ISO 3166-1 alpha-3 codes. `countries` maps the 195 graph
codes to display names, and `adjacency` maps each code to its land-border
neighbors. The graph was converted from `neighbors_of_countries.json` in
[DataOmbudsman's Country Contiguity Graph](https://github.com/DataOmbudsman/country-graph).
Its underlying border list was scraped from Wikipedia and carries forward the
source project's MIT license and the Wikipedia CC BY-SA 3.0 attribution terms;
see [`country_graph_license.md`](country_graph_license.md). The source is an
older snapshot and includes a few non-land or disputed connections. Check the
graph against Travle before treating it as an exact game answer key.

## `country_aliases.json`

Each of the 249 records contains ISO alpha-2, alpha-3 and UN M49 codes, an
English canonical name, and exact-match aliases. The records and aliases are
derived from [Plotly's country-iso-search data](https://github.com/plotly/country-iso-search),
licensed under MIT. Its third-party data attribution terms are included in
[`alias_data_notice.txt`](alias_data_notice.txt), with the MIT license in
[`alias_data_license.txt`](alias_data_license.txt). Border graph labels were
also added as aliases where they map to one of these records.

To resolve input, normalize case, diacritics, punctuation and whitespace, then
match the canonical name or any alias exactly. Use the ISO alpha-3 code to join
the alias record to the border graph. Do not use fuzzy matching to choose a
route silently; suggest likely names and ask the player to choose instead.
