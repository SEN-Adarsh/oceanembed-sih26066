"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

const DISMISS_KEY = "oceanembed-completion-notice-dismissed";

export default function CompletionNotice() {
  const [visible, setVisible] = useState(true);

  useEffect(() => {
    setVisible(window.localStorage.getItem(DISMISS_KEY) !== "true");
  }, []);

  if (!visible) return null;

  function dismiss() {
    window.localStorage.setItem(DISMISS_KEY, "true");
    setVisible(false);
  }

  return (
    <aside className="completion-notice" aria-label="Project completion status">
      <div className="completion-ring" aria-hidden="true">
        <span>70%</span>
      </div>
      <div className="completion-copy">
        <span className="completion-kicker">Project status</span>
        <h2>OceanEmbed is 70% complete</h2>
        <p>
          The research demonstrator is ready to explore. See what is working today
          and what we plan to build next.
        </p>
        <Link className="completion-link" href="/future-scope">
          View future scope <span aria-hidden="true">→</span>
        </Link>
      </div>
      <button className="completion-close" type="button" onClick={dismiss} aria-label="Dismiss project status">
        <span aria-hidden="true">×</span>
      </button>
    </aside>
  );
}
