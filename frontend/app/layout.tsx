import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "OceanEmbed | Subsurface Ocean Intelligence",
  description: "Satellite-driven 3D ocean temperature reconstruction for the North Indian Ocean.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>
        <div className="app-shell">
          <header className="topbar">
            <Link className="brand" href="/">
              <span className="brand-mark">OE</span>
              <span><strong>OceanEmbed</strong><small>Subsurface intelligence</small></span>
            </Link>
            <nav className="nav-links" aria-label="Primary navigation">
              <Link href="/ocean-state">Ocean state</Link>
              <Link href="/events">Events</Link>
              <Link href="/validation">Validation</Link>
              <Link href="/operations">Operations</Link>
              <Link href="/future-scope">Roadmap</Link>
            </nav>
            <Link className="status-pill" href="/operations"><span className="status-dot" />70% complete</Link>
          </header>
          <main>{children}</main>
          <footer className="footer"><span>SIH26066 · North Indian Ocean · 5-30N / 45-105E</span><span>Reconstruction, not an official warning</span></footer>
        </div>
      </body>
    </html>
  );
}
