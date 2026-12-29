import { NextRequest, NextResponse } from "next/server";

export async function middleware(request: NextRequest) {
  const origin = request.nextUrl.origin;
  const url = `${origin}/api/auth/get-session`;

  const response = await fetch(url, {
    headers: {
      cookie: request.headers.get("cookie") || "",
    },
  });

  if (!response.ok) {
    return NextResponse.redirect(new URL("/auth", request.url));
  }

  const session = await response.json();

  if (!session) {
    return NextResponse.redirect(new URL("/auth", request.url));
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/plan"],
};
