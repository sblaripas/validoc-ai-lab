import path from "node:path";
import { existsSync } from "node:fs";

/** Package root = validoc-ai-3.1/ (parent of lab/) */
export function packageRoot(): string {
  // lab/ is cwd when next runs from lab/
  const candidates = [
    path.resolve(process.cwd(), ".."),
    path.resolve(process.cwd(), "../.."),
    path.resolve(process.cwd()),
  ];
  for (const c of candidates) {
    if (existsSync(path.join(c, "VERSION")) || existsSync(path.join(c, "data", "canonical"))) {
      return c;
    }
  }
  return path.resolve(process.cwd(), "..");
}

export function canonicalDir(): string {
  return path.join(packageRoot(), "data", "canonical");
}

export function reportsDir(): string {
  return path.join(packageRoot(), "data", "reports");
}
