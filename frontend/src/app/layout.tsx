import type { Metadata } from "next";
import "@fontsource-variable/source-sans-3";
import "./globals.css";
export const metadata: Metadata = {
  title: "Grid Accord | Simulation",
  description: "Inspect synthetic building energy and EV charging experiments.",
};
export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
