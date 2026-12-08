// Puppeteer worker: one browser for the whole batch (as on a real server),
// a new page per document. Prints timing JSON to stdout.
import puppeteer from "puppeteer";
import { readFile, mkdir } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const n = Number.parseInt(process.argv[2] ?? "1", 10);
const outDir = path.join(here, "out", "puppeteer");
await mkdir(outDir, { recursive: true });

const renderHtml = (d) => `<!doctype html>
<html><head><meta charset="utf-8"><style>
  body { font-family: Arial, "Liberation Sans", "DejaVu Sans", sans-serif; font-size: 10pt; margin: 0; }
  .top { display: flex; justify-content: space-between; }
  h1 { font-size: 22pt; margin: 0; }
  .right { text-align: right; }
  .muted { color: #646464; }
  table { border-collapse: collapse; width: 100%; }
  th, td { padding: 6pt; }
  thead th { background: #e1e1e1; }
  .items tbody tr:nth-child(even) { background: #f6f6f6; }
  .num { text-align: right; }
  .totals { width: auto; margin-left: auto; margin-top: 0.4cm; }
  .totals tr.total td { border-top: 1px solid #000; font-weight: bold; }
  .note { font-size: 9pt; color: #5a5a5a; margin-top: 2cm; }
</style></head><body>
  <div class="top">
    <div><h1>INVOICE</h1>No. ${d.number}<br>Issued: ${d.issued}<br>Due: ${d.due}</div>
    <div class="right"><strong>${d.seller.name}</strong><br>${d.seller.address}<br>
      VAT ID: ${d.seller.vat_id}<br>IBAN: ${d.seller.iban}</div>
  </div>
  <div style="margin-top:1cm"><span class="muted">BILL TO</span><br>
    <strong>${d.buyer.name}</strong><br>${d.buyer.address}<br>VAT ID: ${d.buyer.vat_id}</div>
  <table class="items" style="margin-top:0.8cm">
    <thead><tr><th class="num">#</th><th style="text-align:left">Description</th>
      <th class="num">Qty</th><th class="num">Unit price</th><th class="num">Amount</th></tr></thead>
    <tbody>${d.items.map((it, i) => `<tr><td class="num">${i + 1}</td><td>${it.description}</td>
      <td class="num">${it.qty}</td><td class="num">${it.unit_price}</td><td class="num">${it.amount}</td></tr>`).join("")}
    </tbody>
  </table>
  <table class="totals">
    <tr><td>Subtotal</td><td class="num">${d.subtotal} ${d.currency}</td></tr>
    <tr><td>VAT (${d.vat_rate}%)</td><td class="num">${d.vat} ${d.currency}</td></tr>
    <tr class="total"><td>Total</td><td class="num">${d.total} ${d.currency}</td></tr>
  </table>
  <div class="note">${d.note}</div>
</body></html>`;

const t0 = performance.now();
const browser = await puppeteer.launch({ headless: true });
const t1 = performance.now();

for (let i = 1; i <= n; i++) {
  const name = `invoice_${String(i).padStart(4, "0")}`;
  const data = JSON.parse(await readFile(path.join(here, "data", `${name}.json`), "utf8"));
  const page = await browser.newPage();
  await page.setContent(renderHtml(data), { waitUntil: "load" });
  await page.pdf({
    path: path.join(outDir, `${name}.pdf`),
    format: "A4",
    printBackground: true,
    margin: { top: "2cm", right: "2cm", bottom: "2cm", left: "2cm" },
  });
  await page.close();
}

const t2 = performance.now();
await browser.close();
console.log(JSON.stringify({ startup_ms: t1 - t0, render_ms: t2 - t1 }));
