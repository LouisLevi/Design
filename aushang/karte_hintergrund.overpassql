[out:json][timeout:180];
(
  way["highway"~"^(motorway|motorway_link|trunk|trunk_link|primary|primary_link|secondary|secondary_link|tertiary|tertiary_link|residential|unclassified|living_street|pedestrian)$"](51.215,9.360,51.350,9.590);
  way["railway"~"^(tram|rail|light_rail)$"](51.215,9.360,51.350,9.590);
);
out geom;
