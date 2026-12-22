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

interface SymbolProps {
  children: ReactNode;
}

/** 1D vector rendered with an arrow above the symbol, distinct from bold matrices/arrays. */
export function Vec({children}: SymbolProps) {
  return (
    <span className="math-vec">
      <svg aria-hidden="true" className="math-vec-arrow" viewBox="0 0 14 6" width="13" height="6">
        <path d="M1 3H12.2M9.5 0.9L12.5 3L9.5 5.1" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
      <em>{children}</em>
    </span>
  );
}

/** 2D matrix/array rendered in bold upright type, distinct from arrow vectors and plain scalars. */
export function Mat({children}: SymbolProps) {
  return <strong className="math-mat">{children}</strong>;
}
