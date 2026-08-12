'use client';

import React, { useEffect, useState } from 'react';
import { Bot, FileText, MessageSquare, RefreshCw, Trash2, User } from 'lucide-react';

export interface ConversationTurn {
  id: number;
  session_id: string;
  user_id: string;
  role: 'user' | 'assistant';
  message: string;
  created_at: string;
}

export function LiveTranscriptViewer({ isCallEnded = false }: { isCallEnded?: boolean }) {
  const [conversations, setConversations] = useState<ConversationTurn[]>([]);
  const [loading, setLoading] = useState(true);
  const [isCleared, setIsCleared] = useState(false);

  useEffect(() => {
    if (isCallEnded) {
      // Keep isCleared status preserved when call ends
    }
  }, [isCallEnded]);

  const fetchConversations = async () => {
    if (isCleared) return;
    try {
      const res = await fetch('/api/conversations');
      if (res.ok) {
        const data = await res.json();
        setConversations(data.conversations || []);
      }
    } catch (e) {
      console.error('Error fetching conversation logs:', e);
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setConversations([]);
    setIsCleared(true);
  };

  const handleRefresh = () => {
    setIsCleared(false);
    setLoading(true);
    fetchConversations();
  };

  useEffect(() => {
    fetchConversations();
    const interval = setInterval(fetchConversations, 3000);
    return () => clearInterval(interval);
  }, [isCleared]);

  return (
    <div className="mx-auto mt-6 w-full max-w-4xl rounded-2xl border border-slate-800 bg-slate-900/95 p-6 text-slate-100 shadow-xl backdrop-blur-md">
      <div className="flex flex-col gap-4 border-b border-slate-800 pb-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 className="flex items-center gap-2 text-xl font-bold tracking-tight text-white">
            <MessageSquare className="size-5 text-teal-400" />
            Live Conversation Transcript & Script Log
          </h2>
          <p className="mt-1 text-sm text-slate-400">
            Real-time transcript of all spoken turns between user and Health Saathi AI
          </p>
        </div>
        <div className="flex items-center gap-2 self-start sm:self-auto">
          <button
            onClick={handleRefresh}
            className="flex items-center gap-1.5 rounded-lg bg-slate-800 px-3 py-1.5 text-xs font-semibold text-slate-300 transition hover:bg-slate-700"
          >
            <RefreshCw className="size-3.5" />
            Refresh
          </button>
          <button
            onClick={handleClear}
            className="flex items-center gap-1.5 rounded-lg border border-red-800/40 bg-red-950/40 px-3 py-1.5 text-xs font-semibold text-red-400 transition hover:bg-red-900/60"
          >
            <Trash2 className="size-3.5" />
            Clear Screen
          </button>
        </div>
      </div>

      {loading && conversations.length === 0 ? (
        <div className="py-12 text-center text-sm text-slate-500">Loading live transcript...</div>
      ) : conversations.length === 0 ? (
        <div className="py-12 text-center text-slate-400">
          <FileText className="mx-auto mb-2 size-8 text-slate-600" />
          <p className="text-base font-semibold">No conversation transcript recorded yet</p>
          <p className="mt-1 text-xs text-slate-500">
            Start a voice call with Health Saathi AI to see live spoken transcripts appear here in
            real-time.
          </p>
        </div>
      ) : (
        <div className="mt-4 max-h-[420px] space-y-3 overflow-y-auto pr-2">
          {conversations.map((turn) => {
            const isUser = turn.role === 'user';

            return (
              <div
                key={`${turn.session_id}-${turn.id}`}
                className={`flex gap-3 rounded-xl border p-3.5 transition-all ${
                  isUser
                    ? 'ml-4 border-slate-700/60 bg-slate-800/60 text-slate-100 md:ml-12'
                    : 'mr-4 border-teal-800/50 bg-teal-950/30 text-teal-50 md:mr-12'
                }`}
              >
                <div
                  className={`flex size-8 shrink-0 items-center justify-center rounded-full ${
                    isUser ? 'bg-slate-700 text-slate-200' : 'bg-teal-600 text-white'
                  }`}
                >
                  {isUser ? <User className="size-4" /> : <Bot className="size-4" />}
                </div>

                <div className="flex-1 space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-bold tracking-wide">
                      {isUser ? 'You (Caller)' : 'Health Saathi AI'}
                    </span>
                    <span className="text-[10px] text-slate-400">
                      {new Date(turn.created_at).toLocaleTimeString([], {
                        hour: '2-digit',
                        minute: '2-digit',
                        second: '2-digit',
                      })}
                    </span>
                  </div>
                  <p className="text-sm leading-relaxed text-slate-200">{turn.message}</p>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
