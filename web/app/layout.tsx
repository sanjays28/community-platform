import { brand } from "@platform/config";
import type { ReactNode } from "react";

import "./globals.css";
import { buildMetadata } from "./metadata";

export const metadata = buildMetadata(brand);

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
