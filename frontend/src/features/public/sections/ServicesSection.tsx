import { useEffect, useRef } from "react";
import { motion } from "framer-motion";

import { Section } from "@/features/public/components/Section";
import type { components } from "@/api/types";
import { recordPersonaSignal } from "@/lib/persona";

type Service = components["schemas"]["ServiceOut"];

interface ServicesSectionProps {
  services: Service[];
}

export function ServicesSection({ services }: ServicesSectionProps) {
  const dwellTracked = useRef(false);

  useEffect(() => {
    const el = document.getElementById("services");
    if (!el) return;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting) && !dwellTracked.current) {
          timer = setTimeout(() => {
            dwellTracked.current = true;
            recordPersonaSignal("services_dwell");
          }, 3000);
        } else if (timer) {
          clearTimeout(timer);
        }
      },
      { threshold: 0.4 },
    );
    observer.observe(el);
    return () => {
      observer.disconnect();
      if (timer) clearTimeout(timer);
    };
  }, []);

  if (services.length === 0) return null;

  return (
    <Section
      id="services"
      title="Services"
      subtitle="How I partner with teams — from API design to production hardening."
    >
      <div className="flex flex-col border-t border-border">
        {services.map((service, i) => (
          <motion.div
            key={service.id}
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 0.4, delay: i * 0.05 }}
            className="group flex flex-col gap-2 border-b border-border py-6 transition-colors hover:bg-secondary/40 md:flex-row md:items-baseline md:justify-between md:gap-8"
          >
            <h3 className="text-lg font-medium tracking-tight transition-transform duration-300 group-hover:translate-x-1 md:text-xl">
              {service.title}
            </h3>
            <p className="max-w-md text-sm text-muted-foreground md:text-right">
              {service.description_md}
            </p>
          </motion.div>
        ))}
      </div>
    </Section>
  );
}
