import Link from "next/link";

const goals = [
  {
    number: "01",
    title: "Move from replay to live operations",
    copy: "Connect authenticated near-real-time satellite and reanalysis feeds, harmonize them to the training grid, and publish a daily model artifact only when every required channel passes the freshness gate.",
    status: "Next milestone",
  },
  {
    number: "02",
    title: "Add deeper ocean indicators",
    copy: "Introduce anomaly, upper-ocean heat-pool, thermocline-depth, stratification, confidence, and coverage layers so users can interpret the reconstructed state beyond a single temperature slice.",
    status: "Planned",
  },
  {
    number: "03",
    title: "Strengthen disaster-intelligence workflows",
    copy: "Turn event replay into a structured before/during/after workflow with richer map snapshots, downloadable reports, and clearer evidence trails for marine heat, cyclones, and coastal risk analysis.",
    status: "Planned",
  },
  {
    number: "04",
    title: "Expand validation and reliability",
    copy: "Run source-overlap tests, monitor drift, extend independent Argo checks, and formalize uncertainty calibration before presenting the system as an operational decision-support service.",
    status: "Research track",
  },
  {
    number: "05",
    title: "Harden the deployment path",
    copy: "Add scheduled workers, versioned provenance manifests, alerting, access controls, observability, and scalable artifact storage for a reliable public-facing release.",
    status: "Production track",
  },
];

export default function FutureScopePage() {
  return (
    <div className="page roadmap-page">
      <div className="roadmap-hero">
        <div>
          <div className="eyebrow">Future scope / the roadmap</div>
          <h1>The next 30% is where the demonstrator becomes operational.</h1>
          <p className="lede">
            OceanEmbed is currently a validated research demonstrator with a polished
            historical product. This page makes the remaining work visible instead of
            implying that unfinished capabilities are already live.
          </p>
        </div>
        <div className="progress-card">
          <div className="progress-card-top"><span>Overall completion</span><strong>70%</strong></div>
          <div className="progress-track"><span style={{ width: "70%" }} /></div>
          <p>Core model, evidence, replay views, and deployment shell are in place.</p>
        </div>
      </div>

      <section className="section">
        <div className="section-head">
          <div>
            <div className="eyebrow">What comes next</div>
            <h2>A transparent path from evidence to action.</h2>
          </div>
          <p>Each goal is intentionally scoped so the product can grow without compromising scientific honesty.</p>
        </div>
        <div className="roadmap-list">
          {goals.map((goal) => (
            <article className="roadmap-item" key={goal.number}>
              <span className="roadmap-number">{goal.number}</span>
              <div className="roadmap-content">
                <div className="roadmap-item-head">
                  <h3>{goal.title}</h3>
                  <span className="tag roadmap-status">{goal.status}</span>
                </div>
                <p>{goal.copy}</p>
              </div>
            </article>
          ))}
        </div>
      </section>

      <section className="section roadmap-note">
        <div className="notice success">
          <strong>What is already available:</strong> historical 3D temperature
          reconstruction, event replay, model/reference comparison, independent
          validation, readiness transparency, and a Vercel-ready frontend.
        </div>
        <Link className="button secondary" href="/">Return to OceanEmbed</Link>
      </section>
    </div>
  );
}
