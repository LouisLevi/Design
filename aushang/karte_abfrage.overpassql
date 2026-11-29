[out:json][timeout:120];
(
  way["highway"~"^(motorway|motorway_link|trunk|trunk_link|primary|primary_link|secondary|secondary_link|tertiary|tertiary_link|residential|unclassified|living_street|pedestrian)$"](51.262,9.395,51.326,9.560);
  way["railway"~"^(tram|rail|light_rail)$"](51.262,9.395,51.326,9.560);
  way["waterway"="river"](51.262,9.395,51.326,9.560);
  way["natural"="water"](51.262,9.395,51.326,9.560);
  relation["natural"="water"](51.262,9.395,51.326,9.560);
  way["landuse"~"^(forest|meadow|grass|recreation_ground|allotments|cemetery)$"](51.262,9.395,51.326,9.560);
  way["leisure"~"^(park|garden)$"](51.262,9.395,51.326,9.560);
  way["natural"="wood"](51.262,9.395,51.326,9.560);
  relation["landuse"="forest"](51.262,9.395,51.326,9.560);
  relation["leisure"="park"](51.262,9.395,51.326,9.560);
  node["railway"="tram_stop"](51.262,9.395,51.326,9.560);
);
out geom;
