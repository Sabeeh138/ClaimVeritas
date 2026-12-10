import snapshot from "../snapshot.json";

export const dynamic = "force-static";

export function GET() {
  return Response.json(snapshot, {
    headers: { "Cache-Control": "public, max-age=3600" },
  });
}
