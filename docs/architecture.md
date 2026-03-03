# Architecture

## Design goal

Keep **signal generation**, **constraint enforcement**, and **exchange plumbing** separate.

## Data path

1. **Discovery**
   - Fetch active events / markets.
   - Build market groups (binary pairs, multi-outcome simplexes, neg-risk families).

2. **Live observations**
   - Consume orderbook, trade, and lifecycle updates.
   - Convert raw events into a `MicrostructureObservation`.

3. **Fair-value estimation**
   - Predict a latent log-odds state.
   - Update with a regime-aware observation likelihood.
   - Output a posterior mean and uncertainty.

4. **Projection**
   - Project independent fair values back onto a feasible market surface.
   - Enforce basket sums and complementarity before any order is built.

5. **Strategy / execution**
   - Maker quotes around constrained fair value.
   - Optional structural-arb taker actions only when edge clears fees and slippage.
   - Risk layer can veto or shrink quotes.

## Why the boundaries matter

- **Adapters** change when Polymarket changes.
- **Model** changes when research improves.
- **Risk** changes when your operational tolerance changes.
- **Strategy** changes when you discover a better edge.

Tight coupling here is what makes most bot repos brittle.
