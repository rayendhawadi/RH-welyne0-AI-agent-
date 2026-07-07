import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Welyne One — Agent IA RH",
  description: "Dashboard de recrutement multi-agents",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="fr">
      <body>{children}</body>
    </html>
  );
}
