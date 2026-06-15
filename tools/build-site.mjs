import { copyFile, mkdir, readFile, rm, stat } from "node:fs/promises";
import path from "node:path";

const root = process.cwd();
const output = path.join(root, "dist");
const entryFiles = ["index.html", "project.html", "site.js", "styles.css"];

async function copy(relativePath) {
  const source = path.join(root, relativePath);
  const destination = path.join(output, relativePath);
  await mkdir(path.dirname(destination), { recursive: true });
  await copyFile(source, destination);
}

await rm(output, { recursive: true, force: true });
await mkdir(output, { recursive: true });

for (const file of entryFiles) {
  await copy(file);
}

await copy("assets/favicon.svg");

const source = await readFile(path.join(root, "site.js"), "utf8");
const assetPattern = /["'](assets\/(?:source|docs)\/[^"']+)["']/g;
const assets = new Set(["assets/source/portrait-new.png"]);

for (const match of source.matchAll(assetPattern)) {
  assets.add(match[1]);
}

for (const asset of assets) {
  await copy(asset);
}

await copyFile(
  path.join(root, "README.md"),
  path.join(output, ".nojekyll"),
);

const files = [...entryFiles, "assets/favicon.svg", ...assets];
let bytes = 0;
for (const file of files) {
  bytes += (await stat(path.join(output, file))).size;
}

console.log(
  `Built ${files.length} files in dist (${(bytes / 1024 / 1024).toFixed(2)} MB).`,
);
