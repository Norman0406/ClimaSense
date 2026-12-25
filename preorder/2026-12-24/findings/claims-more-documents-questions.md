# Questions for the additional claims (ClimaSense hardware revision 2.0)

PRIVATE. One neutral question per claim ID of `claims-more-documents.md`.

| ID | Question |
|---|---|
| C201 | When the board is panelled with assembly rails joined by routed tabs, how is the sensor end beyond the milled slot held during solder paste printing and component placement, and at which positions along the board edges are rail connections needed or harmful for it? |
| C202 | With the fiducials and tooling features this design and its panel provide, what print and placement registration can the assembler's process reach at the finest-pitch and leadless parts (U2, U6, U7, U8, U11, U15, J5), and how does it compare with the offset each of those lands tolerates? |
| C203 | Does the land pattern of F1 (pad size, gap, outer length, copper between the pads) agree with the recommended pad layout in the maker's datasheet for the ordered part? |
| C204 | Do the lands, mask openings and pad-to-pin assignment of Q1 agree with the maker's recommended footprint and pinout for the ordered part? |
| C205 | Do the land sizes and positions of D1 agree with the recommended soldering pattern of the ordered LED? |
| C206 | What temperature and time limits does the maker of U12 set for baking the part, on its tape and reel and off it? |
| C207 | When a radar module's pins are soldered by hand into J6 after assembly, which parts and packages lie within reach of the iron or its heat, what temperature limits apply to them and to the module, and can the joints be made within those limits? |
| C208 | Do the placement and copper routing of the display booster and the panel supply capacitors (L2, Q1, D2-D4, R19, C17-C28 relative to J5), including loop areas, ground return paths, the current-sense connection and the capacitor distances, meet the panel and controller makers' layout guidance and what the circuit needs to operate? |
| C209 | What is the highest voltage between any two neighbouring contacts of J5 in operation, including the makers' tolerances of the panel voltages, and does the connector's rating cover it? |
| C210 | When the switched sensor supply +3V3_SENS is removed while the module keeps running (on command or during recovery), what state do the module pins SDA (IO11) and SCL (IO7) take, and can any path through them raise a sensor pin above what the sensor makers permit with their supply off? |
