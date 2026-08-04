import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI Performance Engineer",
  description: "AI-assisted code performance analysis",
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
