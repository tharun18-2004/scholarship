import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Scholarship AI Assistant",
  description: "Modern chat UI for scholarship matching and student guidance.",
  colorScheme: "dark",
  themeColor: "#0a0e27",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" style={{ colorScheme: "dark" }}>
      <head>
        <meta name="theme-color" content="#0a0e27" />
        <meta name="color-scheme" content="dark" />
      </head>
      <body style={{ backgroundColor: "#0a0e27" }}>{children}</body>
    </html>
  );
}
