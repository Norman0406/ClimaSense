# Length of the remark fields on JLCPCB's order page, read on 25 December 2026, 00:17

Page `https://cart.jlcpcb.com/quote`, script `https://assets.jlcpcb.com/web-resources/shop-cart-static/js/82006f011236bb3a6561.js`, 976,203 bytes, SHA-256
`3a74fc1f8827dc520355ba99afb3977062fec2c7b4f0e57ce5562fc64a95fb63`. Public, fetched without a login. The script itself is not kept here, it is JLCPCB's.

- PCB remark: `attrs:{type:"textarea",rows:"3","show-word-limit":"",maxlength:"200",name:"orderDetailsRemark",...},model:{value:form.remark,...}`
- Assembly remark: `attrs:{type:"textarea",...,placeholder:"Enter Assembly-related notes here. For PCB requirement, please enter in PCB Remark box.",maxlength:"500","show-word-limit":""},model:{value:personalRemark,...}`
- In the same dialog: `UploadFileList,{attrs:{...,"upload-text":"Attach","upload-max-num":3,"upload-max-size":10,"upload-accept-type":["jpg","png","pdf","zip","rar"],...}}`

Not seen: the form itself while filled in, and what JLCPCB's server does with a longer text. A field with `maxlength` cuts a pasted text at that length in the browser.

Revision 1.0's two remarks had 177 and about 90 characters, so that order says nothing about the limits.

## Edge rails and fiducials, read on 25 December 2026, 01:55

Script `https://assets.jlcpcb.com/web-resources/shop-cart-static/js/31ac74f98fa3c93f7aeb.js` (3,348,478 bytes), help text at the field "Edge Rails/Fiducials":
"Edge rails and fiducials are required for Standard PCBA. The minimum width of edge rails is 5mm. [...] If there are no edge rails or fiducials in your design, JLC will help to add them by default."
The page also offers a "Depaneling Service to remove edge rails"; it stays off.
JLCPCB's [mouse-bite guide](https://jlcpcb.com/blog/mouse-bite-panelization-guide), non-standard panels, point 3, leaves tooling holes and fiducials to the customer when a panel is described in words or a drawing.
Smallest tab with mouse bites: 5 mm ([capabilities](https://jlcpcb.com/capabilities/Capabilities), "Mouse bites Panel", point 6).

## Tooling holes, read on 25 December 2026, about 03:00

Same script, help text at the field "Tooling holes" ("Added by JLCPCB" or "Added by Customer"): "Typically, we will add two tooling holes of 1.152mm diameter on opposite corners of PCB, the holes are used to fix the board
when separating the PCB after SMT assembly process." Its panelisation page, point 8, puts fiducials and tooling holes into the edge rails by default when rails are ordered. The production file shows which it is; the order page allows none on the board.
