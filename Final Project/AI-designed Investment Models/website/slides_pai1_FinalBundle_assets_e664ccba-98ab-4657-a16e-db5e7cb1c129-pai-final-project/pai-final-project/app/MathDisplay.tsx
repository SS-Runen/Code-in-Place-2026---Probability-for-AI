import type {ReactNode} from 'react';

interface FracProps {
  num: ReactNode;
  den: ReactNode;
}

/** Semantic accessible fraction component without external CSS or HTML injection. */
export function Frac({num, den}: FracProps) {
  return (
    <span className="math-frac">
      <span className="math-num">{num}</span>
      <span className="math-den">{den}</span>
    </span>
  );
}

interface MathBlockProps {
  label: string;
  children: ReactNode;
}

/** Centered display equation container with an accessible aria-label. */
export function MathBlock({label, children}: MathBlockProps) {
  return (
    <div className="math-block" role="math" aria-label={label}>
      {children}
    </div>
  );
}
