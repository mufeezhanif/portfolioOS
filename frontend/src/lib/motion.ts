/** Shared motion tokens — align with prompt 08/10 design system. */
export const motionDuration = {
  fast: 0.2,
  normal: 0.35,
  slow: 0.5,
} as const;

export const motionEase = [0.22, 1, 0.36, 1] as const;

export const fadeUp = {
  hidden: { opacity: 0, y: 16 },
  visible: { opacity: 1, y: 0 },
};

export const staggerContainer = {
  hidden: {},
  visible: { transition: { staggerChildren: 0.08 } },
};
