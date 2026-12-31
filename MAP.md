# Updating the reunion response map

The map is a manually maintained snapshot of people who replied to the reunion form. It never requests form data. It does not represent the whole graduating class.

The initial snapshot has 19 responses across eight cities, including one in Chicago, Illinois. This is a historical check for the initial release. Future totals come from the counts file.

## Change the counts

1. Edit **respondents.json** in the repository root. Each value is the total number of responses for that city. Replace the old total instead of adding another entry. Merge spelling variants first. For example, include “Stl” in “St. Louis, Missouri”. Use positive whole numbers. Remove a row if the count becomes zero. Never put names, street addresses, individual submissions, or contact details in this public repository.
2. Run `python3 tools/update_map.py` from the repository root using Python 3.8 or later. No packages or network connection are needed. The command regenerates the heading, map markers, city table and total directly in **index.html**. Check the printed total against your source. Do not edit the generated counts separately.
3. Run `python3 tools/test_map.py` to check the generated map and text table against the counts file. Then open **index.html** locally. Check labels, counts and the inset on desktop and a narrow phone. Commit both **respondents.json** and **index.html** together to the GitHub Pages publishing branch, currently **main**. Check the [public page](https://murderszn.github.io/Metro/) after it deploys.

## Adding a city

Counts have one source. Display positions are separate from counts. For a new city, add its approximate public city-center latitude and longitude to `PLACES` in **tools/update_map.py** along with label direction (+1 right, −1 left), label vertical offset in SVG units, and the inset flag. Use False outside the inset. Add its count in **respondents.json** and run the command above. Check for collisions at all widths. The layout is hand-tuned for the initial eight cities, not an automatic label placement engine. For a change to the two inset cities or for locations outside the contiguous US, review the locator, inset, and caption before publishing.

## Geography and accessibility

State outlines are projected from the [Vega Datasets us-10m TopoJSON](https://github.com/vega/vega-datasets/blob/main/data/us-10m.json), Git blob ff7a7e679c46f2d1eb85cc92521b990f1a7a5c7a. Only the contiguous states and DC are drawn. The inline SVG uses spherical Albers equal-area coordinates with a −96° central meridian and 29.5° and 45.5° standard parallels. Markers use the same projection. The outlined locator connects to a north-up, 26× detail of the two nearby city centers. It omits generalized state lines to avoid suggesting street-level accuracy. The locator is not an additional response.

The map uses no external tiles, scripts or tracking. The visible city/state table, total, summary and graphic are all rendered into HTML at update time and work with JavaScript disabled. Screen readers can use the table without navigating individual SVG paths.
