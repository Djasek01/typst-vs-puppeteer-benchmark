// Invoice template. The JSON path arrives as --input data=... (CLI)
// or sys_inputs={"data": ...} (Python package).
#let data = json(sys.inputs.at("data", default: "data/invoice_0001.json"))

#set page(paper: "a4", margin: 2cm)
#set text(font: ("Arial", "Liberation Sans", "DejaVu Sans"), size: 10pt)

#grid(
  columns: (1fr, auto),
  [
    #text(size: 22pt, weight: "bold")[INVOICE] \
    No. #data.number \
    Issued: #data.issued \
    Due: #data.due
  ],
  align(right)[
    #strong(data.seller.name) \
    #data.seller.address \
    VAT ID: #data.seller.vat_id \
    IBAN: #data.seller.iban
  ],
)

#v(1cm)
#text(fill: luma(100))[BILL TO] \
#strong(data.buyer.name) \
#data.buyer.address \
VAT ID: #data.buyer.vat_id

#v(0.8cm)
#table(
  columns: (auto, 1fr, auto, auto, auto),
  align: (right, left, right, right, right),
  stroke: none,
  inset: 6pt,
  fill: (_, y) => if y == 0 { luma(225) } else if calc.even(y) { luma(246) },
  table.header([*\#*], [*Description*], [*Qty*], [*Unit price*], [*Amount*]),
  ..data.items.enumerate().map(((i, it)) => (
    str(i + 1), it.description, it.qty, it.unit_price, it.amount,
  )).flatten(),
)

#v(0.4cm)
#align(right, table(
  columns: (auto, auto),
  align: (left, right),
  stroke: none,
  inset: 6pt,
  [Subtotal], [#data.subtotal #data.currency],
  [VAT (#data.vat_rate%)], [#data.vat #data.currency],
  table.hline(),
  [*Total*], [*#data.total #data.currency*],
))

#v(1fr)
#text(size: 9pt, fill: luma(90))[#data.note]
