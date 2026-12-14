"use client";

import {
  animate,
  motion,
  useInView,
  useReducedMotion,
  type Variants,
} from "framer-motion";
import {
  createContext,
  useContext,
  useEffect,
  useRef,
  useState,
  type ElementType,
  type ReactNode,
} from "react";

/**
 * Motion language
 * ---------------
 * One easing curve (expo-out), three durations. Everything enters by rising a
 * short distance while fading — nothing bounces, nothing overshoots.
 */
export const EASE = [0.22, 1, 0.36, 1] as const;
export const DUR = { fast: 0.35, base: 0.7, slow: 1.1 } as const;

interface MotionPrefValue {
  /** True when the user (OS or in-app toggle) wants no motion. */
  reduce: boolean;
}

const MotionPrefContext = createContext<MotionPrefValue>({ reduce: false });

export function MotionPrefProvider({
  forceReduce = false,
  children,
}: {
  forceReduce?: boolean;
  children: ReactNode;
}) {
  const osReduce = useReducedMotion();
  return (
    <MotionPrefContext.Provider value={{ reduce: Boolean(osReduce || forceReduce) }}>
      {children}
    </MotionPrefContext.Provider>
  );
}

export function useMotionPref(): MotionPrefValue {
  return useContext(MotionPrefContext);
}

/* ------------------------------------------------------------------ */
/* Reveal                                                              */
/* ------------------------------------------------------------------ */

export function Reveal({
  children,
  className,
  as = "div",
}: {
  children: ReactNode;
  delay?: number;
  y?: number;
  className?: string;
  as?: "div" | "p" | "span" | "li" | "section";
}) {
  // Design rule: nothing fades in because the page scrolled. Kept as a plain wrapper.
  const Tag = as as ElementType;
  return <Tag className={className}>{children}</Tag>;
}

/* ------------------------------------------------------------------ */
/* SplitWords — staggered headline reveal, masked per word             */
/* ------------------------------------------------------------------ */

const wordVariants: Variants = {
  hidden: { y: "110%" },
  show: (i: number) => ({
    y: "0%",
    transition: { duration: DUR.slow, ease: EASE, delay: i * 0.055 },
  }),
};

const wrapperVariants: Variants = { hidden: {}, show: {} };

export function SplitWords({
  text,
  className,
  delay = 0,
  as: Tag = "h2",
}: {
  text: string;
  className?: string;
  delay?: number;
  as?: "h1" | "h2" | "h3" | "p";
}) {
  const { reduce } = useMotionPref();
  const words = text.split(" ");
  return (
    <Tag className={className} aria-label={text}>
      {words.map((word, i) => (
        // The (static) mask is what the viewport observer watches; the inner
        // word slides up inside it. Observing the moving word would never fire
        // because it starts fully clipped.
        <motion.span
          key={`${word}-${i}`}
          aria-hidden
          className="inline-block overflow-hidden align-bottom pb-[0.08em] -mb-[0.08em]"
          variants={wrapperVariants}
          initial={reduce ? "show" : "hidden"}
          whileInView="show"
          viewport={{ once: true, amount: 0.3 }}
        >
          <motion.span
            className="inline-block will-change-transform"
            custom={i + delay * 18}
            variants={wordVariants}
          >
            {word}
            {i < words.length - 1 ? "\u00A0" : ""}
          </motion.span>
        </motion.span>
      ))}
    </Tag>
  );
}

/* ------------------------------------------------------------------ */
/* Counter — animated number                                           */
/* ------------------------------------------------------------------ */

export function Counter({
  value,
  duration = 1.8,
  decimals = 0,
  suffix = "",
  prefix = "",
  className,
}: {
  value: number;
  duration?: number;
  decimals?: number;
  suffix?: string;
  prefix?: string;
  className?: string;
}) {
  const { reduce } = useMotionPref();
  const ref = useRef<HTMLSpanElement>(null);
  const inView = useInView(ref, { once: true, amount: 0.6 });
  const [shown, setShown] = useState(reduce ? value : 0);

  useEffect(() => {
    if (reduce) {
      setShown(value);
      return;
    }
    if (!inView) return;
    const controls = animate(0, value, {
      duration,
      ease: EASE,
      onUpdate: (v) => setShown(v),
    });
    return () => controls.stop();
  }, [inView, reduce, value, duration]);

  const text = shown.toLocaleString(undefined, {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  });

  return (
    <span ref={ref} className={`tabular-nums ${className ?? ""}`}>
      {/* Reserve final width so digits never shift layout while counting. */}
      <span className="relative inline-block">
        <span aria-hidden className="invisible">
          {prefix}
          {value.toLocaleString(undefined, {
            minimumFractionDigits: decimals,
            maximumFractionDigits: decimals,
          })}
          {suffix}
        </span>
        <span className="absolute inset-0 text-left" aria-label={`${prefix}${value}${suffix}`}>
          {prefix}
          {text}
          {suffix}
        </span>
      </span>
    </span>
  );
}

/* ------------------------------------------------------------------ */
/* Bar — a horizontal fill that draws itself                           */
/* ------------------------------------------------------------------ */

export function DrawBar({
  percent,
  delay = 0,
  className = "bg-ember",
  trackClassName = "bg-white/[0.06]",
  height = "h-[3px]",
}: {
  percent: number;
  delay?: number;
  className?: string;
  trackClassName?: string;
  height?: string;
}) {
  const { reduce } = useMotionPref();
  const clamped = Math.max(0, Math.min(100, percent));
  return (
    <div className={`${height} w-full overflow-hidden ${trackClassName}`}>
      <motion.div
        className={`h-full origin-left ${className}`}
        style={{ width: `${clamped}%` }}
        initial={reduce ? false : { scaleX: 0 }}
        whileInView={{ scaleX: 1 }}
        viewport={{ once: true, amount: 0.8 }}
        transition={{ duration: DUR.slow, ease: EASE, delay }}
      />
    </div>
  );
}
