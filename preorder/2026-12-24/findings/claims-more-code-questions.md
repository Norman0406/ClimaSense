| ID | Question |
|---|---|
| C301 | Through which interfaces and under which conditions can the stored settings that decide whether the switched loads are powered be changed, and can a change made by someone not present at the board make it draw more than its USB source offers or power something on J6 that was not intended? |
| C302 | Which checks do the update paths (command over the network, upload in the setup portal) apply to an image's version before installing it on this board, and can any of them install firmware built for a different pin assignment? |
| C303 | When the firmware cuts the switched supplies in an emergency or before a restart, which state do its direct register writes leave each affected ESP32-C6 pad in, and does that state persist through the following reset until start-up code releases it? |
| C304 | Under which conditions does the firmware start the microphone's clocks, can U11 then be without its supply through a single assembly fault, and what current and stress would the clock signals cause in it? |
| C305 | Which SCL frequencies does the sensor bus actually run at in each firmware mode, including address probes and any lower-speed fallback, and does U8 permit each of them? |
| C306 | How does the firmware decide that the USB supply is a computer, how long does it wait before powering loads, and is an awake computer certain to be recognised in that time after power-up and after a software restart? |
| C307 | How often can the e-paper panel be made to do a full refresh through the firmware's commands, and do the panel and the parts of its boost circuit tolerate that rate continuously? |
| C308 | If the panel controller does not confirm the end of a refresh, what does the firmware do, in which electrical state can the panel and boost circuit remain, and for how long can they remain so without damage? |
| C309 | What happens to the panel and the boost circuit if the processor restarts or power is removed while a refresh is in progress, and does the panel maker require a particular shutdown order? |
| C310 | In which operating modes is the panel controller powered but never configured, what levels do its interface pins then have, and is that permitted for the controller and what supply current results? |
| C311 | How often and after which off times can the firmware run the SGP41 conditioning again, and does the sensor's maker permit that? |
| C312 | For Q1, do the land sizes and positions, mask openings and pad-to-net assignment agree with its maker's recommended pattern and pin functions? |
| C313 | For F1, do the lands, mask openings, paste apertures and copper under the body agree with its maker's recommendations and mounting cautions, and what follows for the protection F1 provides if they do not? |
