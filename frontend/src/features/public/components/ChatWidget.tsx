import { motion, useReducedMotion } from "framer-motion";
import { MessageCircle, Send } from "lucide-react";
import { useCallback, useMemo, useRef, useState } from "react";
import { useLocation, useParams } from "react-router";
import { useQuery } from "@tanstack/react-query";

import { streamChat, submitChatHandoff } from "@/api/chat";
import { fetchProject } from "@/api/public";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { motionDuration, motionEase } from "@/lib/motion";
import { detectPersona, getStoredPersona, type Persona } from "@/lib/persona";
import { cn } from "@/lib/utils";

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

function getChatGreeting(persona: Persona): string {
  switch (persona) {
    case "client":
      return "Looking to hire? Ask me about availability and how I approach new projects.";
    case "recruiter":
      return "Hiring? Ask about my experience, stack depth, or availability.";
    case "developer":
      return "Curious about the engineering? Ask about architecture, trade-offs, or implementation.";
    default:
      return "Ask me anything about my work, projects, or how I can help.";
  }
}

export function ChatWidget() {
  const reduceMotion = useReducedMotion();
  const location = useLocation();
  const { slug } = useParams();
  const isProjectPage = location.pathname.startsWith("/projects/") && Boolean(slug);

  const { data: projectData } = useQuery({
    queryKey: ["public", "project", slug],
    queryFn: () => fetchProject(slug!),
    enabled: isProjectPage,
    staleTime: 60_000,
  });

  const persona = useMemo(() => detectPersona(), []);
  const greeting = useMemo(() => getChatGreeting(persona), [persona]);
  const projectId = projectData?.project.id;
  const scope = isProjectPage && projectId ? "project" : "global";

  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [streaming, setStreaming] = useState(false);
  const [conversationId, setConversationId] = useState<string | undefined>();
  const [offerHandoff, setOfferHandoff] = useState(false);
  const [handoffEmail, setHandoffEmail] = useState("");
  const [handoffDone, setHandoffDone] = useState(false);
  const listRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = useCallback(() => {
    requestAnimationFrame(() => {
      listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: "smooth" });
    });
  }, []);

  const sendMessage = async () => {
    const text = input.trim();
    if (!text || streaming) return;

    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: text }]);
    setStreaming(true);
    setOfferHandoff(false);
    scrollToBottom();

    let assistantText = "";
    setMessages((prev) => [...prev, { role: "assistant", content: "" }]);

    await streamChat(
      {
        conversation_id: conversationId,
        scope,
        project_id: scope === "project" ? projectId : undefined,
        message: text,
        persona: getStoredPersona(),
      },
      {
        onToken: (token) => {
          assistantText += token;
          setMessages((prev) => {
            const next = [...prev];
            next[next.length - 1] = { role: "assistant", content: assistantText };
            return next;
          });
          scrollToBottom();
        },
        onMeta: (meta) => {
          setConversationId(meta.conversation_id);
          setOfferHandoff(meta.offer_handoff);
        },
        onError: (message) => {
          setMessages((prev) => {
            const next = [...prev];
            next[next.length - 1] = { role: "assistant", content: message };
            return next;
          });
        },
      },
    );

    setStreaming(false);
  };

  const handleHandoff = async () => {
    if (!conversationId || !handoffEmail.trim()) return;
    await submitChatHandoff({
      conversation_id: conversationId,
      email: handoffEmail.trim(),
      persona: getStoredPersona(),
    });
    setHandoffDone(true);
  };

  return (
    <>
      <motion.button
        type="button"
        aria-label="Open chat"
        onClick={() => setOpen(true)}
        className={cn(
          "fixed bottom-6 right-6 z-50 flex size-14 items-center justify-center rounded-full",
          "bg-[var(--brand)] text-white shadow-lg shadow-[var(--brand)]/25",
          "transition-shadow hover:shadow-xl hover:shadow-[var(--brand)]/30",
          "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2",
        )}
        initial={reduceMotion ? false : { scale: 0, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ duration: motionDuration.slow, ease: motionEase }}
        whileHover={reduceMotion ? undefined : { scale: 1.05 }}
        whileTap={reduceMotion ? undefined : { scale: 0.95 }}
      >
        <MessageCircle className="size-6" />
      </motion.button>

      <Dialog open={open} onOpenChange={setOpen}>
        <DialogContent className="flex h-[min(560px,85vh)] max-w-md flex-col gap-0 p-0">
          <DialogHeader className="border-b border-border px-5 py-4">
            <DialogTitle className="text-base">
              {isProjectPage ? `Ask about ${projectData?.project.name ?? "this project"}` : "Portfolio assistant"}
            </DialogTitle>
            <DialogDescription>{greeting}</DialogDescription>
          </DialogHeader>

          <div ref={listRef} className="flex flex-1 flex-col gap-3 overflow-y-auto px-5 py-4">
            {messages.length === 0 ? (
              <p className="text-sm text-muted-foreground">{greeting}</p>
            ) : (
              messages.map((msg, i) => (
                <div
                  key={`${msg.role}-${i}`}
                  className={cn(
                    "max-w-[85%] rounded-lg px-3 py-2 text-sm leading-relaxed",
                    msg.role === "user"
                      ? "ml-auto bg-[var(--brand)] text-white"
                      : "bg-muted text-foreground",
                  )}
                >
                  {msg.content || (streaming && i === messages.length - 1 ? "…" : "")}
                </div>
              ))
            )}

            {offerHandoff && !handoffDone ? (
              <div className="mt-2 rounded-lg border border-border/60 bg-card/50 p-3">
                <p className="mb-2 text-xs text-muted-foreground">
                  Want a personal follow-up? Leave your email and I&apos;ll reach out.
                </p>
                <div className="flex gap-2">
                  <Input
                    type="email"
                    placeholder="you@company.com"
                    value={handoffEmail}
                    onChange={(e) => setHandoffEmail(e.target.value)}
                  />
                  <Button
                    type="button"
                    size="sm"
                    className="shrink-0 bg-[var(--brand)] hover:bg-[var(--brand)]/90"
                    onClick={() => void handleHandoff()}
                  >
                    Send
                  </Button>
                </div>
              </div>
            ) : null}
            {handoffDone ? (
              <p className="text-xs text-[var(--brand)]">Thanks — I&apos;ll follow up within 24 hours.</p>
            ) : null}
          </div>

          <form
            className="flex gap-2 border-t border-border px-5 py-4"
            onSubmit={(e) => {
              e.preventDefault();
              void sendMessage();
            }}
          >
            <Input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask a question…"
              disabled={streaming}
              maxLength={1000}
            />
            <Button
              type="submit"
              size="icon"
              disabled={streaming || !input.trim()}
              className="shrink-0 bg-[var(--brand)] hover:bg-[var(--brand)]/90"
              aria-label="Send message"
            >
              <Send className="size-4" />
            </Button>
          </form>
        </DialogContent>
      </Dialog>
    </>
  );
}
