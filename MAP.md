# Updating the reunion response map

The map is a manually maintained snapshot of people who replied to the reunion form. It never requests form data. It does not represent the whole graduating class.

This snapshot has 28 responses across 11 locations. The St. Louis area has 15. Atlanta, Chicago and the New York area each have two. Cleveland, Houston, Las Vegas, Lilongwe, Los Angeles, Oakland and Seattle each have one.

## Change the counts

1. Edit **respondents.json** in the repository root. Each value is the total number of responses for that location. Replace the old total instead of adding another entry. Merge spelling variants first. Count St. Louis, Missouri (including “Stl”) and Columbia, Illinois together under **St. Louis area**. Combine New York City and Lake Grove on Long Island under **New York area**. Count each response once. Do not add separate keys for the four grouped cities. The updater rejects them to prevent double counting. Use positive whole numbers. Remove a row if the count becomes zero. Never put names, street addresses, individual submissions, or contact details in this public repository.
2. Run `python3 tools/update_map.py` from the repository root using Python 3.8 or later. No packages or network connection are needed. The command regenerates the heading, map markers, city table and total directly in **index.html**. Check the printed total against your source. Do not edit the generated counts separately.
3. Run `python3 tools/test_map.py` to check the generated map and text table against the counts file. Then open **index.html** locally. Check labels, counts and both regional captions on desktop and a narrow phone. Commit both **respondents.json** and **index.html** together to the GitHub Pages publishing branch, currently **main**. Check the [public page](https://murderszn.github.io/Metro/) after it deploys.

## Adding a city

Counts have one source. Display positions are separate from counts. For a new city, add its approximate public city-center latitude and longitude to `PLACES` in **tools/update_map.py** along with label direction (+1 right, −1 left), and vertical offset in SVG units. Add its count in **respondents.json** and run the command above. Check for collisions at all widths. The layout is hand-tuned for the 11 locations, not an automatic label placement engine. Review the map coverage and caption if the grouping changes or a location falls outside the contiguous US.

## Geography and accessibility

State outlines are projected from the [Vega Datasets us-10m TopoJSON](https://github.com/vega/vega-datasets/blob/main/data/us-10m.json), Git blob ff7a7e679c46f2d1eb85cc92521b990f1a7a5c7a. Only the contiguous states and DC are drawn. The inline SVG uses spherical Albers equal-area coordinates with a −96° central meridian and 29.5° and 45.5° standard parallels. Markers use the same projection. The single St. Louis area marker uses the approximate St. Louis city center for both sides of the state line. The New York area marker uses New York City as its reference point and includes Lake Grove on Long Island. Its label is shifted right for clearance on narrow screens.

Lilongwe appears in a separate Malawi panel at its own scale. The outline uses [Malawi GeoJSON](https://github.com/johan/world.geo.json/blob/master/countries/MWI.geo.json) and the city point uses [UNGEGN coordinates](https://ungegn.un.org/dashboard/cities/details?id=32). The panel and its accessible description appear only when the count is present. For other countries, add suitable map coverage before listing them in PLACES. The default projection is for the contiguous US.

The map uses no external tiles, scripts or tracking. The visible location table, total, summary and graphic are all rendered into HTML at update time and work with JavaScript disabled. Screen readers can use the table without navigating individual SVG paths.
