import fs from "node:fs/promises";
import { FileBlob, SpreadsheetFile } from "@oai/artifact-tool";

const inputPath =
  "C:\\Users\\Administrator\\Desktop\\2026\\作品\\2025年度汇总-项文浩.xlsx";
const outputPath = "content/workbook-summary.json";

console.log("Loading workbook...");
const input = await FileBlob.load(inputPath);
const workbook = await SpreadsheetFile.importXlsx(input);

const sheetSummary = await workbook.inspect({
  kind: "sheet",
  include: "id,name",
  maxChars: 20000,
});

const overview = await workbook.inspect({
  kind: "workbook,table",
  maxChars: 12000,
  tableMaxRows: 8,
  tableMaxCols: 12,
  tableMaxCellChars: 120,
});

const sheets = workbook.worksheets.items;
const samples = [];
const timeline = workbook.worksheets
  .getItem("Sheet1")
  .getRange("B26:AL83").values;

for (const sheet of sheets) {
  const usedRange = sheet.getUsedRange(true);
  const address = usedRange?.address ?? null;
  let sample = null;

  try {
    const region = await workbook.inspect({
      kind: "region",
      sheetId: sheet.name,
      range: "A1:Z40",
      maxChars: 5000,
      tableMaxRows: 40,
      tableMaxCols: 26,
      tableMaxCellChars: 160,
    });
    sample = region.ndjson;
  } catch (error) {
    sample = `Inspection failed: ${error.message}`;
  }

  samples.push({
    name: sheet.name,
    usedRange: address,
    sample,
  });
}

await fs.mkdir("content", { recursive: true });
await fs.writeFile(
  outputPath,
  JSON.stringify(
    {
      sheets: sheetSummary.ndjson,
      overview: overview.ndjson,
      samples,
      timeline,
    },
    null,
    2,
  ),
  "utf8",
);

console.log(`Wrote ${outputPath}`);
