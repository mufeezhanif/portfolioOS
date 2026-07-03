import { zodResolver } from "@hookform/resolvers/zod";
import { motion, AnimatePresence, useReducedMotion } from "framer-motion";
import { Calendar, CheckCircle2, Mail } from "lucide-react";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { submitLead } from "@/api/public";
import { Section } from "@/features/public/components/Section";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { getStoredPersona } from "@/lib/persona";
import { motionDuration, motionEase } from "@/lib/motion";
import { ApiError } from "@/api/client";
import { trackClick } from "@/lib/analytics";

const schema = z.object({
  name: z.string().min(1, "Name is required"),
  email: z.string().email("Valid email required"),
  message: z.string().min(10, "Please share a bit more detail"),
  company: z.string().optional(),
  budget: z.string().optional(),
  inquiry_type: z.string().optional(),
  website: z.string().optional(),
});

type FormValues = z.infer<typeof schema>;

interface ContactSectionProps {
  settings: Record<string, unknown>;
}

export function ContactSection({ settings }: ContactSectionProps) {
  const calendlyUrl = String(settings.calendly_url ?? "");
  const reduceMotion = useReducedMotion();
  const [submitted, setSubmitted] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    setValue,
    watch,
    formState: { errors, isSubmitting },
  } = useForm<FormValues>({ resolver: zodResolver(schema) });

  const onSubmit = async (values: FormValues) => {
    setError(null);
    try {
      await submitLead({
        ...values,
        persona: getStoredPersona(),
        website: values.website ?? "",
      });
      setSubmitted(true);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Something went wrong. Try again.");
    }
  };

  const calendlyEmbedUrl = calendlyUrl
    ? `${calendlyUrl.replace(/\/$/, "")}?hide_gdpr_banner=1&background_color=1a1a24&text_color=fafafa&primary_color=087f8c`
    : "";

  return (
    <Section
      id="contact"
      title="Get in Touch"
      subtitle="Projects, roles, or collaboration — I read every message."
    >
      <div className="grid gap-8 lg:grid-cols-2 lg:gap-10">
        <AnimatePresence mode="wait">
          {submitted ? (
            <motion.div
              key="success"
              initial={reduceMotion ? false : { opacity: 0, scale: 0.96 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: motionDuration.normal, ease: motionEase }}
              className="flex flex-col gap-5 rounded-xl border border-[var(--brand)]/30 bg-[var(--brand)]/5 p-8 lg:col-span-2"
            >
              <div className="flex items-center gap-3">
                <CheckCircle2 className="size-8 text-[var(--brand)]" aria-hidden />
                <h3 className="text-xl font-semibold">Message received</h3>
              </div>
              <p className="max-w-xl text-muted-foreground">
                Thanks for reaching out. I personally read every inquiry and reply within{" "}
                <strong className="font-medium text-foreground">24 hours</strong> on business days.
              </p>
              <ul className="flex flex-col gap-2 text-sm text-muted-foreground">
                <li>1. You&apos;ll get a confirmation at the email you provided.</li>
                <li>2. I&apos;ll review your note and reply with next steps or questions.</li>
                <li>3. If it&apos;s a fit, we&apos;ll schedule a call — or you can book one now.</li>
              </ul>
              {calendlyUrl ? (
                <Button asChild className="w-fit bg-[var(--brand)] hover:bg-[var(--brand)]/90">
                  <a
                    href={calendlyUrl}
                    target="_blank"
                    rel="noreferrer"
                    onClick={() => trackClick("calendly", "contact-success")}
                  >
                    <Calendar className="size-4" />
                    Book a call now
                  </a>
                </Button>
              ) : null}
            </motion.div>
          ) : (
            <motion.div
              key="form"
              initial={false}
              exit={reduceMotion ? undefined : { opacity: 0 }}
              className="flex flex-col gap-4 rounded-xl border border-border/60 bg-card/30 p-6"
            >
              <div className="mb-1 flex items-center gap-2">
                <Mail className="size-5 text-[var(--brand)]" aria-hidden />
                <h3 className="font-medium">Send a message</h3>
              </div>

              <form className="flex flex-col gap-4" onSubmit={(e) => void handleSubmit(onSubmit)(e)}>
                <input
                  type="text"
                  className="hidden"
                  tabIndex={-1}
                  autoComplete="off"
                  {...register("website")}
                />

                <div className="flex flex-col gap-2">
                  <Label htmlFor="name">Name</Label>
                  <Input id="name" {...register("name")} />
                  {errors.name ? (
                    <p className="text-xs text-destructive">{errors.name.message}</p>
                  ) : null}
                </div>

                <div className="flex flex-col gap-2">
                  <Label htmlFor="email">Email</Label>
                  <Input id="email" type="email" {...register("email")} />
                  {errors.email ? (
                    <p className="text-xs text-destructive">{errors.email.message}</p>
                  ) : null}
                </div>

                <div className="flex flex-col gap-2">
                  <Label htmlFor="company">Company (optional)</Label>
                  <Input id="company" {...register("company")} />
                </div>

                <div className="grid gap-4 sm:grid-cols-2">
                  <div className="flex flex-col gap-2">
                    <Label>Inquiry type</Label>
                    <Select
                      value={watch("inquiry_type") ?? ""}
                      onValueChange={(v) => setValue("inquiry_type", v)}
                    >
                      <SelectTrigger>
                        <SelectValue placeholder="Select" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="hire">Hiring</SelectItem>
                        <SelectItem value="project">Project</SelectItem>
                        <SelectItem value="collab">Collaboration</SelectItem>
                        <SelectItem value="other">Other</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="flex flex-col gap-2">
                    <Label>Budget (optional)</Label>
                    <Select value={watch("budget") ?? ""} onValueChange={(v) => setValue("budget", v)}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="under-5k">Under $5k</SelectItem>
                        <SelectItem value="5k-15k">$5k – $15k</SelectItem>
                        <SelectItem value="15k-plus">$15k+</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>

                <div className="flex flex-col gap-2">
                  <Label htmlFor="message">Message</Label>
                  <Textarea id="message" rows={5} {...register("message")} />
                  {errors.message ? (
                    <p className="text-xs text-destructive">{errors.message.message}</p>
                  ) : null}
                </div>

                {error ? <p className="text-sm text-destructive">{error}</p> : null}

                <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                  <p className="text-xs text-muted-foreground">
                    I reply within <strong className="text-foreground">24 hours</strong> on business
                    days.
                  </p>
                  <Button
                    type="submit"
                    disabled={isSubmitting}
                    className="w-full bg-[var(--brand)] hover:bg-[var(--brand)]/90 sm:w-auto"
                  >
                    {isSubmitting ? "Sending…" : "Send message"}
                  </Button>
                </div>
              </form>
            </motion.div>
          )}
        </AnimatePresence>

        {!submitted && calendlyEmbedUrl ? (
          <motion.div
            initial={reduceMotion ? false : { opacity: 0, y: 12 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: motionDuration.normal, ease: motionEase }}
            className="flex flex-col gap-4 rounded-xl border border-border/60 bg-card/30 p-6"
          >
            <div className="flex items-center gap-2">
              <Calendar className="size-5 text-[var(--brand)]" aria-hidden />
              <h3 className="font-medium">Book a call directly</h3>
            </div>
            <p className="text-sm text-muted-foreground">
              Skip the back-and-forth — pick a 30-minute slot that works for you.
            </p>
            <div className="min-h-[480px] flex-1 overflow-hidden rounded-lg border border-border/40">
              <iframe
                title="Schedule a call"
                src={calendlyEmbedUrl}
                className="h-full min-h-[480px] w-full"
                loading="lazy"
              />
            </div>
            <Button variant="outline" asChild className="w-full">
              <a
                href={calendlyUrl}
                target="_blank"
                rel="noreferrer"
                onClick={() => trackClick("calendly", "contact")}
              >
                Open in Calendly
              </a>
            </Button>
          </motion.div>
        ) : null}
      </div>
    </Section>
  );
}
