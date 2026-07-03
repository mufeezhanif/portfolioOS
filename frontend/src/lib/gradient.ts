const PALETTES = [
  ["#0f2027", "#2c5364"],
  ["#3a1c71", "#d76d77"],
  ["#1e3c72", "#2a5298"],
  ["#11998e", "#38ef7d"],
  ["#ff512f", "#dd2476"],
  ["#0f0c29", "#302b63"],
];

export function gradientFor(seed: string): string {
  let hash = 0;
  for (let i = 0; i < seed.length; i++) {
    hash = (hash << 5) - hash + seed.charCodeAt(i);
    hash |= 0;
  }
  const [from, to] = PALETTES[Math.abs(hash) % PALETTES.length];
  return `linear-gradient(135deg, ${from}, ${to})`;
}
