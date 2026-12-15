import React, { useState, useRef, useEffect } from 'react';
import { Bot, Send, X, MessageSquare, Sparkles, Copy, Check, RotateCcw } from 'lucide-react';
import { getToken } from '../api/client';

const QUICK_PROMPTS = [
  'How should I approach today’s topic?',
  'Give me a STAR HR answer template',
  'How do I write ATS resume bullets?',
  'Explain binary search with Python code',
];

function resolveChatUrl() {
  const raw = (import.meta.env.VITE_API_URL || 'http://localhost:8000').trim().replace(/\/$/, '');
  const base = raw === '/api' || raw.endsWith('/api') ? raw : `${raw}/api`;
  return `${base}/chat/careerbuddy`;
}

function renderInlineFormatting(text) {
  const parts = String(text).split(/(`[^`]+`|\*\*[^*]+\*\*)/g);
  return parts.map((part, idx) => {
    if (part.startsWith('`') && part.endsWith('`') && part.length >= 2) {
      return (
        <code
          key={idx}
          className="rounded border border-[#C5CCD3] bg-[#E6E9ED] px-1.5 py-0.5 font-mono text-[11px] text-[#0A0A0A]"
        >
          {part.slice(1, -1)}
        </code>
      );
    }
    if (part.startsWith('**') && part.endsWith('**') && part.length >= 4) {
      return (
        <strong key={idx} className="font-semibold text-[#0A0A0A]">
          {part.slice(2, -2)}
        </strong>
      );
    }
    return <React.Fragment key={idx}>{part}</React.Fragment>;
  });
}

function CodeBlock({ lang, code }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    if (navigator.clipboard) {
      navigator.clipboard.writeText(code).catch(() => {});
    }
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  return (
    <div className="my-2 overflow-hidden rounded-xl border border-[#C5CCD3] bg-[#E6E9ED]">
      <div className="flex items-center justify-between border-b border-[#C5CCD3] bg-[#DCE6F2] px-3 py-1.5 text-[10px] text-[#0A0A0A]">
        <span className="font-mono font-semibold uppercase">{lang || 'code'}</span>
        <button
          type="button"
          onClick={handleCopy}
          className="inline-flex items-center gap-1 rounded px-1.5 py-0.5 text-[10px] font-medium text-[#0A0A0A] hover:bg-[#DDE1E6]"
        >
          {copied ? <Check className="h-3 w-3" /> : <Copy className="h-3 w-3" />}
          {copied ? 'Copied' : 'Copy'}
        </button>
      </div>
      <pre className="overflow-x-auto p-3 font-mono text-[11px] leading-relaxed text-[#0A0A0A]">
        <code>{code}</code>
      </pre>
    </div>
  );
}

function FormattedMessage({ content }) {
  const segments = String(content || '').split(/(```[\s\S]*?```)/g);

  return (
    <div className="space-y-2 break-words">
      {segments.map((seg, segIdx) => {
        if (seg.startsWith('```') && seg.endsWith('```')) {
          const inner = seg.slice(3, -3);
          const firstNewline = inner.indexOf('\n');
          const lang = firstNewline >= 0 ? inner.slice(0, firstNewline).trim() : '';
          const code = (firstNewline >= 0 ? inner.slice(firstNewline + 1) : inner).replace(/\n$/, '');
          return <CodeBlock key={segIdx} lang={lang} code={code} />;
        }

        const lines = seg.split('\n');
        const blocks = [];
        let listItems = [];
        let listType = null;

        const flushList = () => {
          if (listItems.length === 0) return;
          const Tag = listType === 'ol' ? 'ol' : 'ul';
          blocks.push(
            <Tag
              key={`list-${blocks.length}`}
              className={`space-y-1 pl-4 ${listType === 'ol' ? 'list-decimal' : 'list-disc'}`}
            >
              {listItems.map((item, i) => (
                <li key={i} className="leading-relaxed">
                  {renderInlineFormatting(item)}
                </li>
              ))}
            </Tag>
          );
          listItems = [];
          listType = null;
        };

        lines.forEach((line, lineIdx) => {
          const trimmed = line.trim();
          const bulletMatch = trimmed.match(/^[-*•]\s+(.+)$/);
          const numMatch = trimmed.match(/^\d+\.\s+(.+)$/);

          if (bulletMatch) {
            if (listType === 'ol') flushList();
            listType = 'ul';
            listItems.push(bulletMatch[1]);
          } else if (numMatch) {
            if (listType === 'ul') flushList();
            listType = 'ol';
            listItems.push(numMatch[1]);
          } else {
            flushList();
            if (trimmed) {
              blocks.push(
                <p key={`p-${segIdx}-${lineIdx}`} className="leading-relaxed">
                  {renderInlineFormatting(line)}
                </p>
              );
            }
          }
        });
        flushList();

        return <React.Fragment key={segIdx}>{blocks}</React.Fragment>;
      })}
    </div>
  );
}

export default function CareerBuddyWidget({ roadmap }) {
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const [lastFailedText, setLastFailedText] = useState('');
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content:
        'Hi! I am PHOENIX.AI, your AI assistant for IDESTIN 360. Ask me anything—coding, concepts, careers, interviews, resumes, math, or general questions.',
    },
  ]);

  const scrollRef = useRef(null);

  useEffect(() => {
    if (open && scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, sending, open]);

  const currentDay = roadmap?.days?.find((d) => !d.is_completed) || roadmap?.days?.[0];

  const sendMessage = async (textToSend, isRetry = false) => {
    const text = (textToSend ?? input).trim();
    if (!text || sending) return;

    setLastFailedText('');
    const userMsg = { role: 'user', content: text };
    const baseMessages = isRetry ? messages.filter((m) => !m.isError) : [...messages, userMsg];
    setMessages(baseMessages);
    if (textToSend === undefined && !isRetry) setInput('');
    setSending(true);

    const historyPayload = baseMessages
      .filter((m) => !m.isError)
      .slice(-20)
      .map((m) => ({ role: m.role, content: m.content }));

    const requestBody = {
      message: text,
      domain: roadmap?.domain || null,
      duration_days: roadmap?.duration_days || null,
      skill_level: roadmap?.skill_level || null,
      degree: roadmap?.degree || null,
      current_day: currentDay?.day_number || null,
      current_topic: currentDay?.topic || null,
      history: historyPayload,
      stream: true,
    };

    try {
      const token = getToken();
      const res = await fetch(resolveChatUrl(), {
        method: 'POST',
        credentials: 'include',
        headers: {
          'Content-Type': 'application/json',
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify(requestBody),
      });

      if (!res.ok) {
        let detail = 'PHOENIX.AI is busy, please try again.';
        try {
          const errJson = await res.json();
          if (errJson?.detail) detail = errJson.detail;
        } catch {
          // keep default friendly message
        }
        throw new Error(detail);
      }

      const contentType = res.headers.get('content-type') || '';
      if (contentType.includes('text/event-stream') && res.body) {
        const reader = res.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';
        let accumulated = '';
        let assistantAdded = false;

        while (true) {
          const { value, done } = await reader.read();
          if (done) break;
          buffer += decoder.decode(value, { stream: true });

          const lines = buffer.split('\n');
          buffer = lines.pop() || '';

          for (const rawLine of lines) {
            const line = rawLine.trim();
            if (!line.startsWith('data:')) continue;
            const dataStr = line.slice(5).trim();
            if (dataStr === '[DONE]') continue;
            try {
              const evt = JSON.parse(dataStr);
              if (evt.delta) {
                accumulated += evt.delta;
                if (!assistantAdded) {
                  assistantAdded = true;
                  setSending(false);
                  setMessages((prev) => [
                    ...prev,
                    { role: 'assistant', content: accumulated, isError: Boolean(evt.error) },
                  ]);
                } else {
                  setMessages((prev) => {
                    const copy = [...prev];
                    copy[copy.length - 1] = {
                      role: 'assistant',
                      content: accumulated,
                      isError: Boolean(evt.error),
                    };
                    return copy;
                  });
                }
                if (evt.error) {
                  setLastFailedText(text);
                }
              }
            } catch {
              // ignore malformed SSE chunk
            }
          }
        }

        if (!assistantAdded) {
          if (!accumulated) {
            setLastFailedText(text);
          }
          setMessages((prev) => [
            ...prev,
            { role: 'assistant', content: accumulated || 'PHOENIX.AI is busy, please try again.', isError: !accumulated },
          ]);
        }
      } else {
        const data = await res.json();
        setMessages((prev) => [
          ...prev,
          { role: 'assistant', content: data.reply || 'PHOENIX.AI is busy, please try again.', isError: Boolean(data.error) },
        ]);
        if (data.error) setLastFailedText(text);
      }
    } catch (err) {
      setLastFailedText(text);
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: err?.message || 'PHOENIX.AI is busy, please try again.',
          isError: true,
        },
      ]);
    } finally {
      setSending(false);
    }
  };

  return (
    <>
      {/* Floating Launcher */}
      {!open && (
        <button
          type="button"
          onClick={() => setOpen(true)}
          aria-label="Open PHOENIX.AI chatbot"
          title="Ask PHOENIX.AI"
          className="fixed bottom-5 right-5 z-40 inline-flex items-center gap-2.5 rounded-full border border-[#0A0A0A] bg-[#0A0A0A] px-4 py-3 text-xs font-bold text-white shadow-2xl transition-transform hover:scale-105 hover:bg-neutral-800"
        >
          <Bot className="h-4 w-4" />
          <span>PHOENIX.AI</span>
        </button>
      )}

      {/* Chat Drawer */}
      {open && (
        <div
          className="fixed bottom-5 right-5 z-50 flex h-[480px] w-[360px] max-w-[calc(100vw-2rem)] flex-col overflow-hidden rounded-3xl border border-[#C5CCD3] bg-[#F1F3F5] shadow-2xl"
          role="dialog"
          aria-label="PHOENIX.AI Chatbot"
        >
          {/* Header */}
          <div className="flex items-center justify-between border-b border-[#C5CCD3] bg-[#DCE6F2] px-4 py-3.5">
            <div className="flex items-center gap-2.5">
              <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-[#0A0A0A] text-white">
                <Bot className="h-4 w-4" />
              </div>
              <div>
                <div className="text-xs font-bold text-[#0A0A0A] flex items-center gap-1.5">
                  PHOENIX.AI
                  <span className="rounded bg-[#E6E9ED] border border-[#C5CCD3] px-1.5 py-0.5 text-[9px] font-medium text-[#0A0A0A]">
                    Mentor
                  </span>
                </div>
                <div className="text-[10px] text-slate-700">
                  {roadmap?.domain
                    ? `${roadmap.domain}${roadmap.degree ? ` · ${roadmap.degree}` : ''} Track`
                    : 'Placement Assistant'}
                </div>
              </div>
            </div>
            <button
              type="button"
              onClick={() => setOpen(false)}
              className="rounded-lg p-1.5 text-slate-700 hover:bg-[#DDE1E6] hover:text-[#0A0A0A]"
              aria-label="Close PHOENIX.AI"
              title="Close PHOENIX.AI"
            >
              <X className="h-4 w-4" />
            </button>
          </div>

          {/* Messages */}
          <div ref={scrollRef} className="flex-1 space-y-3 overflow-y-auto p-4 bg-[#E6E9ED]">
            {messages.map((m, idx) => (
              <div
                key={idx}
                className={`flex flex-col ${m.role === 'user' ? 'items-end' : 'items-start'}`}
              >
                <div
                  className={`max-w-[88%] rounded-2xl px-3.5 py-2.5 text-xs ${
                    m.role === 'user'
                      ? 'bg-[#0A0A0A] text-white font-medium whitespace-pre-wrap break-words'
                      : 'border border-[#C5CCD3] bg-[#F1F3F5] text-[#0A0A0A]'
                  }`}
                >
                  {m.role === 'user' ? m.content : <FormattedMessage content={m.content} />}
                </div>
                {m.isError && idx === messages.length - 1 && lastFailedText && (
                  <button
                    type="button"
                    onClick={() => sendMessage(lastFailedText, true)}
                    className="mt-1.5 inline-flex items-center gap-1 rounded-lg border border-[#C5CCD3] bg-[#F1F3F5] px-2.5 py-1 text-[10px] font-semibold text-[#0A0A0A] hover:border-[#0A0A0A] hover:bg-[#DDE1E6]"
                  >
                    <RotateCcw className="h-3 w-3" />
                    Retry
                  </button>
                )}
              </div>
            ))}
            {sending && (
              <div className="flex justify-start">
                <div className="flex items-center gap-1.5 rounded-2xl border border-[#C5CCD3] bg-[#F1F3F5] px-3.5 py-2.5 text-xs text-slate-700">
                  <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-[#0A0A0A]" />
                  <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-[#0A0A0A] [animation-delay:0.15s]" />
                  <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-[#0A0A0A] [animation-delay:0.3s]" />
                  <span className="ml-1">PHOENIX.AI is typing...</span>
                </div>
              </div>
            )}
          </div>

          {/* Quick prompts */}
          <div className="flex gap-1.5 overflow-x-auto border-t border-[#C5CCD3] bg-[#DCE6F2] px-3 py-2">
            {QUICK_PROMPTS.map((q) => (
              <button
                key={q}
                type="button"
                onClick={() => sendMessage(q)}
                className="shrink-0 rounded-full border border-[#C5CCD3] bg-[#E6E9ED] px-2.5 py-1 text-[10px] text-[#0A0A0A] hover:border-[#0A0A0A] hover:bg-[#DDE1E6]"
              >
                <Sparkles className="mr-1 inline h-2.5 w-2.5" />
                {q}
              </button>
            ))}
          </div>

          {/* Input */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage();
            }}
            className="flex items-center gap-2 border-t border-[#C5CCD3] bg-[#EEF0F3] p-3"
          >
            <MessageSquare className="h-4 w-4 shrink-0 text-[#5B6670]" />
            <input
              type="text"
              maxLength={2000}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask PHOENIX.AI anything..."
              className="flex-1 bg-transparent text-xs text-[#0A0A0A] placeholder-[#5B6670] outline-none"
            />
            <button
              type="submit"
              disabled={!input.trim() || sending}
              className="rounded-xl bg-[#0A0A0A] p-2 text-white hover:bg-neutral-800 disabled:opacity-40"
              aria-label="Send message"
            >
              <Send className="h-3.5 w-3.5" />
            </button>
          </form>
        </div>
      )}
    </>
  );
}
