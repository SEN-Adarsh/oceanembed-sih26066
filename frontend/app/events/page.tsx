import Link from "next/link";
import StatusBadge from "@/components/StatusBadge";
import { api } from "@/lib/api";

export default async function EventsPage() {
  const response = await api.events().catch(() => ({ events: [] }));
  return <div className="page"><div className="eyebrow">Event replay / historical evidence</div><h1>Follow the ocean through an event.</h1><p className="lede">Explore documented regional cases from the verified product. Replay is retrospective: it explains what the reconstruction shows, it does not claim to have forecast the event.</p><section className="section"><div className="feature-grid">{response.events.map((event) => <article className="feature-card" key={event.id}><StatusBadge value="ready" /><h3>{event.name}</h3><p>Regional reconstruction, depth evolution, profile evidence, and summary metrics for the documented case.</p><Link className="button secondary" href={`/events/${event.id}`}>Open replay</Link></article>)}{response.events.length === 0 && <div className="notice">No event summaries are available from the current artifact store.</div>}</div></section></div>;
}
