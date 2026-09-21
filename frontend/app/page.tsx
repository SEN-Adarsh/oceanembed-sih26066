import Link from "next/link";
import CompletionNotice from "@/components/CompletionNotice";
import MetricCard from "@/components/MetricCard";

export default function HomePage() {
  return (
    <div className="page home-page">
      <CompletionNotice />
      <section className="hero-grid">
        <div>
          <div className="eyebrow">SIH26066 / disaster intelligence</div>
          <h1>See beneath the surface.</h1>
          <p className="lede">OceanEmbed reconstructs the North Indian Ocean&apos;s three-dimensional temperature state from daily surface observations, making hidden heat, thermocline structure, and uncertainty inspectable at basin scale.</p>
          <div className="action-row">
            <Link className="button" href="/ocean-state">Explore ocean state</Link>
            <Link className="button secondary" href="/events">Replay an event</Link>
          </div>
        </div>
        <div className="hero-note">
          <span className="hero-note-label">Why this matters</span>
          <p>Surface observations are abundant. Subsurface measurements are sparse. OceanEmbed learns the relationship between them and produces a daily, depth-wise field for the Bay of Bengal and Arabian Sea.</p>
          <Link href="/about" className="text-link">Read the methodology <span aria-hidden="true">↗</span></Link>
        </div>
      </section>

      <section className="section">
        <div className="section-head">
          <div><div className="eyebrow">What the system delivers</div><h2>From satellite signals to an actionable ocean state.</h2></div>
          <p>Every result carries its mode, source status, coverage, model version, and validation context. Reconstruction is never presented as an official warning.</p>
        </div>
        <div className="metric-grid">
          <MetricCard label="Spatial grid" value="0.25°" detail="101 × 241 cells" />
          <MetricCard label="Vertical state" value="15 levels" detail="0 to 1000 m" />
          <MetricCard label="Held-out test" value="0.663°C" detail="2024 mean RMSE vs GLORYS" />
          <MetricCard label="Independent check" value="0.918" detail="Argo correlation · 39.1k matchups" />
        </div>
      </section>

      <section className="section">
        <div className="feature-grid">
          <article className="feature-card"><span className="feature-number">01 / RECONSTRUCT</span><h3>Daily 3D temperature</h3><p>Inspect a depth-specific field or click any ocean location to reveal the full vertical temperature profile.</p></article>
          <article className="feature-card"><span className="feature-number">02 / INTERPRET</span><h3>Subsurface indicators</h3><p>Use the reconstructed state to reason about hidden heat and vertical structure across the North Indian Ocean.</p></article>
          <article className="feature-card"><span className="feature-number">03 / VERIFY</span><h3>Evidence-first design</h3><p>Compare predictions with reference fields and independent Argo matchups without hiding operational limitations.</p></article>
        </div>
      </section>
    </div>
  );
}
