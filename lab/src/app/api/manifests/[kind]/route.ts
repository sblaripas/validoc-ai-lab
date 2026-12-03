import { NextRequest, NextResponse } from "next/server";
import path from "node:path";
import { existsSync, readFileSync } from "node:fs";
import { canonicalDir } from "@/lib/paths";
import { readCsv } from "@/lib/csv";

export const dynamic = "force-dynamic";

const FILES: Record<string, string> = {
  pilot: "upload_manifest_pilot.csv",
  benchmark: "upload_manifest_benchmark.csv",
  all: "upload_manifest_all.csv",
};

export async function GET(
  req: NextRequest,
  ctx: { params: Promise<{ kind: string }> },
) {
  const { kind } = await ctx.params;
  const file = FILES[kind];
  if (!file) {
    return NextResponse.json({ error: "kind must be pilot|benchmark|all" }, { status: 400 });
  }
  const full = path.join(canonicalDir(), file);
  if (!existsSync(full)) {
    return NextResponse.json(
      { error: `Missing ${file}. Run make_upload_manifest.py first.`, kind, path: full },
      { status: 404 },
    );
  }

  const download = req.nextUrl.searchParams.get("download") === "1";
  if (download) {
    const body = readFileSync(full);
    return new NextResponse(body, {
      headers: {
        "Content-Type": "text/csv; charset=utf-8",
        "Content-Disposition": `attachment; filename="${file}"`,
      },
    });
  }

  const limit = Math.min(2000, Number(req.nextUrl.searchParams.get("limit") || 200));
  const rows = readCsv(full);
  return NextResponse.json({
    kind,
    file,
    total: rows.length,
    rows: rows.slice(0, limit),
  });
}
