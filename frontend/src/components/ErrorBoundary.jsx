import React from "react";

export default class ErrorBoundary extends React.Component {
  state = {error: null};
  static getDerivedStateFromError(error) {
    return {error};
  }
  render() {
    if (!this.state.error) return this.props.children;
    return (
      <main className="mx-auto max-w-3xl px-4 py-10">
        <section className="panel border-red-900 p-6">
          <h1 className="font-display text-3xl text-red-300">Something went wrong</h1>
          <p className="mt-3 text-sm text-[var(--text-secondary)]">{this.state.error.message}</p>
          <button className="btn-gold mt-5" onClick={() => location.reload()}>Reload app</button>
        </section>
      </main>
    );
  }
}
